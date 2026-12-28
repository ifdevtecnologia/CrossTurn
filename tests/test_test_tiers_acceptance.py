"""Acceptance tests of the lean CI (issue #173) and of the full suite on pull requests into main (issue #235, AC8),
from their acceptance criteria: which jobs and steps of the workflows in .github/workflows run for each event, by
evaluating their triggers, `if` conditions, `needs` and concurrency with a synthetic GitHub context (AC1 to AC3); the
real tests/tiers.txt through the real runner (AC4); and the developer documentation of the two tiers (AC5). AC6 (the
measured time of a pull request run) is checked on GitHub after the merge and has no local test."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
# Every workflow, so a new one that brings back a job of another is seen.
WORKFLOWS = {path.stem: yaml.safe_load(path.read_text(encoding="utf-8"))
             for path in sorted((REPO_ROOT / ".github/workflows").glob("*.y*ml"))}
JOBS = {job: definition for workflow in WORKFLOWS.values() for job, definition in workflow["jobs"].items()}
# The activity types that start a `pull_request` workflow without `types`; a new base branch is `edited`.
DEFAULT_ACTIVITY = ("opened", "synchronize", "reopened")
TIERS = REPO_ROOT / "tests/tiers.txt"
SETUP_STEPS = ("actions/checkout", "actions/setup-python", "Install dev dependencies")
SECRET = "synthetic-sonar-token"

TOKEN = re.compile(r"\s*(?:('[^']*')|(==|!=|&&|\|\||!)|([A-Za-z_][\w.-]*))")
TEMPLATE = re.compile(r"\$\{\{([^}]*)\}\}")


def tokenize(expression: str) -> list[tuple[str, str]]:
    tokens, position = [], 0
    expression = expression.strip()

    while position < len(expression):
        match = TOKEN.match(expression, position)
        if not match:
            raise ValueError(f"unsupported expression syntax: {expression!r}")

        literal, operator, name = match.groups()
        if literal is not None:
            tokens.append(("str", literal[1:-1]))
        elif operator is not None:
            tokens.append(("op", operator))
        elif name is not None:
            tokens.append(("name", name))
        position = match.end()

    return tokens


def as_text(value: object) -> str:
    """A value interpolated into a string, as GitHub renders it (booleans as `true` and `false`)."""
    if isinstance(value, bool):
        return "true" if value else "false"

    return str(value)


def evaluate(expression, context: dict[str, object]) -> object:
    """The subset of GitHub expressions the workflow uses: context paths, string literals, ==, !=, !, && and ||
    with JavaScript-like operands (`a && b || c` yields b or c). Anything else fails, so a new construct in the
    workflow needs this evaluator to learn it rather than being silently misread."""
    if isinstance(expression, bool):
        return expression

    expression = str(expression).strip()
    whole = TEMPLATE.fullmatch(expression)
    if whole:
        return evaluate(whole.group(1), context)
    if TEMPLATE.search(expression):
        return TEMPLATE.sub(lambda match: as_text(evaluate(match.group(1), context)), expression)

    tokens = tokenize(expression)

    def value(index: int) -> tuple[object, int]:
        kind, text = tokens[index]
        if kind == "op" and text == "!":
            operand, index = value(index + 1)
            return not operand, index
        if kind == "str":
            return text, index + 1
        if kind == "name":
            if text not in context:
                raise ValueError(f"unknown context {text!r} in {expression!r}")
            return context[text], index + 1
        raise ValueError(f"unexpected {text!r} in {expression!r}")

    def comparison(index: int) -> tuple[object, int]:
        left, index = value(index)
        if index < len(tokens) and tokens[index] in (("op", "=="), ("op", "!=")):
            operator = tokens[index][1]
            right, index = value(index + 1)
            # GitHub compares strings ignoring case.
            if isinstance(left, str) and isinstance(right, str):
                left, right = left.casefold(), right.casefold()
            return (left == right) if operator == "==" else (left != right), index
        return left, index

    def conjunction(index: int) -> tuple[object, int]:
        left, index = comparison(index)
        while index < len(tokens) and tokens[index] == ("op", "&&"):
            right, index = comparison(index + 1)
            left = right if left else left
        return left, index

    def disjunction(index: int) -> tuple[object, int]:
        left, index = conjunction(index)
        while index < len(tokens) and tokens[index] == ("op", "||"):
            right, index = conjunction(index + 1)
            left = left if left else right
        return left, index

    result, end = disjunction(0)
    if end != len(tokens):
        raise ValueError(f"trailing tokens in {expression!r}")

    return result


def github(event: str, ref: str, run_id: int = 101, secret: str = SECRET, base: str = "") -> dict[str, object]:
    """The context of an event; `base` is the pull request's base branch, empty for any other event as on GitHub."""
    return {"github.event_name": event, "github.ref": ref, "github.base_ref": base, "github.run_id": str(run_id),
            "secrets.SONAR_TOKEN": secret}


def pull_request(number: int, base: str, run_id: int = 101, action: str = "opened") -> dict[str, object]:
    return {**github("pull_request", f"refs/pull/{number}/merge", run_id=run_id, base=base),
            "github.event.action": action}


def starts(workflow: dict, context: dict[str, object]) -> bool:
    """Whether the workflow's triggers start a run for a context. Only a `branches` filter of literal names is read;
    another filter or a pattern fails, as in evaluate()."""
    triggers = workflow[True]  # PyYAML reads the bare key `on` as the boolean true.
    event = context["github.event_name"]
    if event not in triggers:
        return False

    if event not in ("pull_request", "push"):
        return True

    filters = triggers[event] or {}
    branches = filters.get("branches", [])
    if set(filters) - {"branches"} or any(re.search(r"[*?+!\[]", branch) for branch in branches):
        raise ValueError(f"unsupported filter of {event}: {filters!r}")

    if event == "pull_request" and context.get("github.event.action", "opened") not in DEFAULT_ACTIVITY:
        return False

    branch = context["github.base_ref"] if event == "pull_request" else context["github.ref"].split("/", 2)[2]

    return not branches or branch in branches


def check_runs(context: dict[str, object]) -> dict[str, dict]:
    """The jobs of the workflows that start for a context. Each one creates a check run, a skipped job included."""
    return {job: definition for workflow in WORKFLOWS.values() if starts(workflow, context)
            for job, definition in workflow["jobs"].items()}


def run_plan(context: dict[str, object], jobs: dict[str, dict] | None = None) -> dict[str, list[dict]]:
    """The jobs that run for a context, each with the steps whose condition holds. A job runs when its `if` holds
    and every job it needs ran (the implicit success() of a condition without a status function). A `needs` on a
    missing job or on one defined later fails, since this reading evaluates the jobs in file order."""
    ran: dict[str, list[dict]] = {}
    evaluated: set[str] = set()

    for name, job in (check_runs(context) if jobs is None else jobs).items():
        needs = job.get("needs", [])
        needs = [needs] if isinstance(needs, str) else needs
        unknown = [need for need in needs if need not in evaluated]
        if unknown:
            raise ValueError(f"job {name!r} needs {unknown!r}, which is missing or not evaluated yet")

        evaluated.add(name)
        if any(need not in ran for need in needs) or not evaluate(job.get("if", True), context):
            continue

        job_context = dict(context)
        for key, expression in job.get("env", {}).items():
            job_context[f"env.{key}"] = str(evaluate(expression, context)).lower()
        ran[name] = [step for step in job["steps"] if evaluate(step.get("if", True), job_context)]

    return ran


def step_name(step: dict) -> str:
    return step.get("name", step.get("uses", "").split("@")[0])


def commands(plan: dict[str, list[dict]]) -> str:
    return "\n".join(step.get("run", "") for steps in plan.values() for step in steps)


def concurrency(name: str, context: dict[str, object]) -> tuple[object, object]:
    settings = WORKFLOWS[name]["concurrency"]
    context = {**context, "github.workflow": WORKFLOWS[name]["name"]}

    return evaluate(settings["group"], context), evaluate(settings["cancel-in-progress"], context)


class EvaluatorTests(unittest.TestCase):
    """The evaluator itself, so the workflow scenarios below rest on a checked reading of the expressions."""

    def test_operators_follow_github_semantics(self) -> None:
        context = {"a": "x", "empty": ""}

        self.assertIs(evaluate("a == 'x'", context), True)
        self.assertIs(evaluate("a != 'x'", context), False)
        self.assertEqual(evaluate("${{ a == 'x' && 'yes' || 'no' }}", context), "yes")
        self.assertEqual(evaluate("${{ a == 'y' && 'yes' || 'no' }}", context), "no")
        self.assertEqual(evaluate("${{ a }}-${{ empty || 'z' }}", context), "x-z")
        self.assertEqual(evaluate("empty || a", context), "x")
        self.assertIs(evaluate("!empty", context), True)

    def test_unknown_constructs_fail_instead_of_being_misread(self) -> None:
        for expression in ("contains(github.ref, 'main')", "missing == 'x'", "a == 'x' 'y'"):
            with self.subTest(expression=expression), self.assertRaises(ValueError):
                evaluate(expression, {"a": "x"})

    def test_string_comparisons_ignore_case(self) -> None:
        self.assertIs(evaluate("a == 'REFS/heads/Main'", {"a": "refs/heads/main"}), True)
        self.assertIs(evaluate("a != 'X'", {"a": "x"}), False)

    def test_booleans_interpolate_as_true_and_false(self) -> None:
        self.assertEqual(evaluate("on-${{ a == 'x' }}", {"a": "x"}), "on-true")
        self.assertEqual(evaluate("on-${{ a == 'y' }}", {"a": "x"}), "on-false")

    def test_triggers_follow_the_event_the_branch_filter_and_the_activity(self) -> None:
        workflow = {True: {"pull_request": {"branches": ["main"]}, "push": None, "schedule": [{"cron": "0 0 * * 1"}]}}

        for context, expected in ((pull_request(7, "main"), True), (pull_request(7, "develop"), False),
                                  (pull_request(7, "main", action="edited"), False),
                                  (github("push", "refs/heads/feat/synthetic"), True),
                                  (github("schedule", "refs/heads/develop"), True),
                                  (github("workflow_dispatch", "refs/heads/main"), False)):
            with self.subTest(context=context):
                self.assertIs(starts(workflow, context), expected)

    def test_an_unknown_trigger_filter_fails_instead_of_being_misread(self) -> None:
        for filters in ({"types": ["edited"]}, {"branches": ["release/**"]}):
            with self.subTest(filters=filters), self.assertRaises(ValueError):
                starts({True: {"pull_request": filters}}, pull_request(7, "main"))

    def test_a_need_on_a_missing_or_later_job_fails(self) -> None:
        for jobs in ({"b": {"needs": "missing", "steps": []}},
                     {"b": {"needs": ["a"], "steps": []}, "a": {"steps": []}}):
            with self.subTest(jobs=list(jobs)), self.assertRaises(ValueError):
                run_plan({}, jobs)


class PullRequestTests(unittest.TestCase):
    """AC1: a pull request into the integration or a release branch runs the lint, `bash -n`, the validator and the
    fast tier, without coverage, and a new run of the same pull request cancels the previous one."""

    def setUp(self) -> None:
        self.plan = run_plan(pull_request(7, "develop"))

    def test_ac1_only_the_checks_job_runs(self) -> None:
        for base in ("develop", "release/1.2.3", "maintenance"):
            with self.subTest(base=base):
                self.assertEqual(run_plan(pull_request(7, base)), {"checks": self.plan["checks"]})
                self.assertEqual(list(check_runs(pull_request(7, base))), ["checks"], "no skipped job either")

    def test_ac1_lint_syntax_validator_and_fast_tests_run(self) -> None:
        run = commands(self.plan)

        for command in ("xargs -0 shellcheck", "ruff check scripts tests", 'bash -n "$script"',
                        "bash scripts/validate.sh", "bash scripts/fast_tests.sh"):
            self.assertIn(command, run)

    def test_ac1_nothing_runs_under_coverage_or_the_full_suite(self) -> None:
        run = commands(self.plan)

        self.assertNotIn("coverage", run)
        self.assertNotIn("unittest discover", run)

    def test_ac1_a_new_push_to_the_same_pull_request_cancels_the_previous_run(self) -> None:
        for name in ("validate", "full"):
            with self.subTest(workflow=name):
                first = concurrency(name, pull_request(7, "main", run_id=101))
                second = concurrency(name, pull_request(7, "main", run_id=102))
                other = concurrency(name, pull_request(8, "main", run_id=103))

                self.assertEqual(first[0], second[0])
                self.assertIs(second[1], True)
                self.assertNotEqual(first[0], other[0], "another pull request is not cancelled")


class ReleasePullRequestTests(unittest.TestCase):
    """Issue #235, AC8: a pull request into main, of a release or a hotfix, also runs the full suite, never Sonar."""

    def setUp(self) -> None:
        self.plan = run_plan(pull_request(7, "main"))

    def test_ac8_the_checks_and_the_full_suite_run_without_sonar(self) -> None:
        self.assertEqual(sorted(self.plan), ["checks", "full"])
        self.assertIn("coverage run -m unittest discover -s tests", commands({"full": self.plan["full"]}))
        self.assertEqual(self.plan["checks"], run_plan(pull_request(7, "develop"))["checks"])

    def test_ac8_no_step_of_the_run_mentions_the_sonar_token(self) -> None:
        self.assertNotIn("SONAR", yaml.safe_dump([JOBS[job] for job in self.plan]))

    def test_ac8_the_event_alone_keeps_sonar_out_of_a_pull_request(self) -> None:
        # Even with the ref of main, which GitHub never gives a pull request event.
        self.assertNotIn("sonar", run_plan(github("pull_request", "refs/heads/main", base="main")))

    def test_f1_a_retargeted_pull_request_has_no_full_check_until_a_push_or_a_reopening(self) -> None:
        # A skipped job satisfies a required check, so `full` must be missing, not skipped, before and after the change
        # of base, which is the activity `edited`.
        self.assertNotIn("full", check_runs(pull_request(7, "develop")))
        self.assertEqual(check_runs(pull_request(7, "main", action="edited")), {})

        for action in ("synchronize", "reopened"):
            with self.subTest(action=action):
                self.assertIn("full", run_plan(pull_request(7, "main", action=action)))

    def test_f1_the_two_workflows_of_a_pull_request_never_cancel_each_other(self) -> None:
        context = pull_request(7, "main")

        self.assertNotEqual(concurrency("validate", context)[0], concurrency("full", context)[0])


class PushToMainTests(unittest.TestCase):
    """AC2: a push to main runs only the lint."""

    def test_ac2_only_shellcheck_and_ruff_run_after_the_setup(self) -> None:
        plan = run_plan(github("push", "refs/heads/main"))

        self.assertEqual(list(plan), ["checks"])
        self.assertNotIn("full", check_runs(github("push", "refs/heads/main")))
        self.assertEqual([step_name(step) for step in plan["checks"] if step_name(step) not in SETUP_STEPS],
                         ["ShellCheck", "Ruff"])

    def test_ac2_a_push_never_cancels_or_joins_another_run(self) -> None:
        push = concurrency("validate", github("push", "refs/heads/main", run_id=201))
        scheduled = concurrency("full", github("schedule", "refs/heads/main", run_id=202))

        self.assertIs(push[1], False)
        self.assertNotEqual(push[0], scheduled[0])
        self.assertNotEqual(push[0], concurrency("validate", github("push", "refs/heads/main", run_id=203))[0])


class FullSuiteTests(unittest.TestCase):
    """AC3: the weekly schedule and manual runs run the full suite with coverage, and Sonar consumes that report;
    Sonar never runs on pull requests or pushes to main."""

    MAIN_EVENTS = ("schedule", "workflow_dispatch")

    def test_ac3_schedule_and_manual_runs_on_main_run_the_full_suite_with_coverage_then_sonar(self) -> None:
        for event in self.MAIN_EVENTS:
            with self.subTest(event=event):
                plan = run_plan(github(event, "refs/heads/main"))
                run = commands({"full": plan["full"]})

                self.assertEqual(list(plan), ["full", "sonar"])
                self.assertIn("coverage run -m unittest discover -s tests", run)
                self.assertIn("coverage xml -o coverage.xml", run)
                self.assertIn("SonarQube Cloud analysis", [step_name(step) for step in plan["sonar"]])
                self.assertIs(concurrency("full", github(event, "refs/heads/main"))[1], False,
                              "a full run is never cancelled")

    def test_ac3_the_schedule_of_a_default_branch_other_than_main_runs_the_suite_without_sonar(self) -> None:
        self.assertEqual(list(run_plan(github("schedule", "refs/heads/develop"))), ["full"])

    def test_ac3_the_full_job_has_a_sufficient_timeout(self) -> None:
        self.assertGreaterEqual(JOBS["full"]["timeout-minutes"], 60)

    def test_ac3_sonar_downloads_the_report_the_full_job_uploads_and_reads_its_path(self) -> None:
        plan = run_plan(github("schedule", "refs/heads/main"))
        upload = next(step for step in plan["full"] if step.get("uses", "").startswith("actions/upload-artifact@"))
        download = next(step for step in plan["sonar"] if step.get("uses", "").startswith("actions/download-artifact@"))
        properties = (REPO_ROOT / "sonar-project.properties").read_text(encoding="utf-8")

        self.assertEqual(upload["with"]["path"], "coverage.xml")
        self.assertEqual(download["with"]["name"], upload["with"]["name"])
        self.assertIn("sonar.python.coverage.reportPaths=coverage.xml", properties.splitlines())

    def test_ac3_sonar_never_runs_on_pull_requests_or_pushes_to_main(self) -> None:
        for context in (pull_request(7, "develop"), github("push", "refs/heads/main")):
            with self.subTest(event=context["github.event_name"]):
                plan = run_plan(context)

                self.assertNotIn("sonar", plan)
                self.assertNotIn("full", plan)

    def test_ac3_a_manual_run_on_another_branch_runs_the_suite_without_sonar(self) -> None:
        plan = run_plan(github("workflow_dispatch", "refs/heads/feat/synthetic"))

        self.assertEqual(list(plan), ["full"])

    def test_ac3_without_the_secret_sonar_skips_its_steps_and_stays_green(self) -> None:
        plan = run_plan(github("schedule", "refs/heads/main", secret=""))

        self.assertEqual(plan["sonar"], [])


class RealTierListTests(unittest.TestCase):
    """AC4: the real tests/tiers.txt, read by the real runner, selects exactly its fast modules. Each module is a
    stub in a fixture (the fast tier holds this module, so running the real tier here would recurse)."""

    def test_ac4_the_runner_runs_exactly_the_fast_modules_of_the_real_list(self) -> None:
        entries = [line.split() for line in TIERS.read_text(encoding="utf-8").splitlines()
                   if line.strip() and not line.lstrip().startswith("#")]
        fast = sorted(module for tier, module in entries if tier == "fast")
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        (root / "scripts").mkdir()
        (root / "tests").mkdir()
        shutil.copy2(REPO_ROOT / "scripts/fast_tests.sh", root / "scripts/fast_tests.sh")
        shutil.copy2(TIERS, root / "tests/tiers.txt")
        for tier, module in entries:
            body = "pass" if tier == "fast" else "self.fail('full-only module ran')"
            (root / "tests" / f"{module}.py").write_text(
                f"import unittest\n\n\nclass Stub(unittest.TestCase):\n    def test_stub(self):\n        {body}\n",
                encoding="utf-8")
        env = {key: value for key, value in os.environ.items() if key != "PYTHONPATH"}

        result = subprocess.run(["bash", str(root / "scripts/fast_tests.sh"), "-v"], cwd=root, env=env,
                                capture_output=True, text=True, timeout=120, check=False)

        self.assertEqual(result.returncode, 0, result.stderr[-2000:])
        # `(module.Stub.test_stub)` from Python 3.11, `test_stub (module.Stub)` on 3.9 and 3.10.
        self.assertEqual(sorted(re.findall(r"\((\w+)\.Stub(?:\.test_stub)?\) \.\.\. ok", result.stderr)), fast)
        self.assertIn(f"Ran {len(fast)} tests", result.stderr)


class DocumentationTests(unittest.TestCase):
    """AC5: docs/development.md explains the two tiers, that the local full suite is each task's gate and how to
    start the full suite by hand; AGENTS.md and CONTRIBUTING.md, which cite CI, point to that section."""

    @classmethod
    def setUpClass(cls) -> None:
        guide = (REPO_ROOT / "docs/development.md").read_text(encoding="utf-8")
        cls.guide = guide
        cls.section = guide.split("### Test tiers\n", 1)[1].split("\n### ", 1)[0]

    def test_f1_no_document_starts_the_full_suite_through_the_workflow_that_lost_it(self) -> None:
        # Only a hotfix branch cut before the first release still has the earlier validate.yml.
        for path in (REPO_ROOT / "docs/development.md", REPO_ROOT / "sonar-project.properties",
                     *(REPO_ROOT / ".github/workflows").iterdir()):
            with self.subTest(file=path.name):
                self.assertNotRegex(path.read_text(encoding="utf-8"), r"gh workflow run\s+(?:#\s+)?validate\.yml")

    def test_ac5_the_section_explains_both_tiers_the_gate_and_the_manual_run(self) -> None:
        for text in ("**fast:**", "**full:**", "tests/tiers.txt", "bash scripts/fast_tests.sh",
                     "python3 -m unittest discover -s tests -v", "gate", "gh workflow run full.yml",
                     "workflow_dispatch", "schedule", "pull_request"):
            self.assertIn(text, self.section)

    def test_ac5_the_instructions_point_to_the_section(self) -> None:
        for name in ("AGENTS.md", "CONTRIBUTING.md"):
            with self.subTest(file=name):
                text = (REPO_ROOT / name).read_text(encoding="utf-8")

                self.assertIn("(docs/development.md#test-tiers)", text)
                self.assertIn("tests/tiers.txt", text)

    def test_ac5_the_layout_lists_the_runner(self) -> None:
        self.assertRegex(self.guide, r"\n  fast_tests\.sh +runs the fast test tier")


if __name__ == "__main__":
    unittest.main()
