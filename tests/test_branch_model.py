"""The branching model a project declares in one line (issue #235, decision record 0017): the `git-workflow` rule
defines the base branch, the protected branches and the release flow once; the `delivery`, `change-review` and
`second-ai` skills and the `dev` agent follow it; this repository and the project template declare it in the exact form;
and the contribution guide and its diagram describe it. Only the text is checked in this module:
test_branch_model_acceptance.py runs the documented Git commands on local repositories, and the first real release
exercises the server side.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
RULE = "core/rules/git-workflow.md"
DIAGRAM = "docs/diagrams/activity-release.md"
# The exact form of the line; it is not installed text, so only the real lines are checked against it.
DECLARATION = re.compile(r"branch-model: integration=(\S+) release=(\S+)/x\.y\.z(?: production=(\S+))?")


def read(rel: str) -> str:
    return (REPO_ROOT / rel).read_text(encoding="utf-8")


def flat(text: str) -> str:
    return " ".join(text.split())


def section(text: str, heading: str) -> str:
    """The body of a `## <heading>` section, which must exist."""
    _, found, rest = text.partition(f"\n## {heading}\n")
    if not found:
        raise AssertionError(f"no section {heading!r}")

    return rest.split("\n## ", 1)[0]


def only_line(text: str, start: str) -> str:
    """The one line that starts with `start`."""
    lines = [line for line in text.split("\n") if line.startswith(start)]
    if len(lines) != 1:
        raise AssertionError(f"{len(lines)} lines start with {start!r}, not one")

    return lines[0]


class TextTestCase(unittest.TestCase):
    def assert_all_in(self, parts: tuple[str, ...], text: str) -> None:
        for part in parts:
            with self.subTest(part=part):
                self.assertIn(part, text)


class RuleTests(TextTestCase):
    """AC1 to AC6 and AC10: the `git-workflow` rule and its generated copy."""

    def setUp(self) -> None:
        self.rule = read(RULE)
        self.model = flat(section(self.rule, "Branching model"))

    def test_the_delivery_flow_uses_the_base_branch(self) -> None:
        flow = section(self.rule, "Delivery flow")

        self.assert_all_in(("from the verified base branch, named", "Do not implement on a protected branch.",
                            "**Pull request** targeting the base branch,"), flow)
        self.assertNotIn("default", flow)

    def test_no_protected_branch_is_pushed_to_or_created_beyond_the_two_exceptions(self) -> None:
        self.assertIn("- Never push to a protected branch of an established repository, nor create one; the only exceptions "
                      "are the bootstrap below and the push that creates a release branch the user authorized, as the "
                      "branching model below says.\n", section(self.rule, "Authority"))

    def test_without_the_line_the_base_branch_is_the_default_branch(self) -> None:
        self.assertIn("the repository's default branch, unless the project's instructions declare a model with this exact "
                      "line, alone on its line: `branch-model: integration=<branch> release=<prefix>/x.y.z`", self.model)

    def test_the_line_is_read_by_the_main_agent_and_never_guessed(self) -> None:
        self.assert_all_in((
            "` production=<branch>` may follow; without it the production branch is `main`.",
            "`x.y.z` is typed literally and stands for the version; hotfix branches are `hotfix/x.y.z` and tags are `vx.y.z`.",
            "The main agent alone reads the line, in the project's instructions that load every session.",
            "Guessing nothing, it stops before a branch is created or a delivery starts, and reports it, when",
        ), self.model)

    def test_every_malformed_or_conflicting_declaration_stops_the_work(self) -> None:
        self.assert_all_in((
            "when any line of those instructions contains `branch-model:` and is not exactly this form (a list item or "
            "backticks included)",
            "when two such lines differ",
            "when the integration and production branches are the same or one is missing from the remote",
            "or when the release prefix is `hotfix`",
        ), self.model)

    def test_each_hand_off_names_the_branches_and_a_deliverys_inputs(self) -> None:
        self.assertIn("It names the base branch and the model's branches in each hand-off, and gives a delivery what the "
                      "`delivery` skill lists under Inputs.", self.model)

    def test_the_protected_branches_are_defined_once(self) -> None:
        self.assertIn("The **protected branches** are the default branch and, with a model, the integration, production and "
                      "release branches.", self.model)

    def test_task_release_and_hotfix_name_their_base_branch(self) -> None:
        self.assert_all_in((
            "**Task:** the base branch is the integration branch.",
            "**Release:** `<prefix>/x.y.z` is cut from the tip of the integration branch. Only fixes, the changelog and the "
            "version enter it, through task branches whose base branch is the release branch.",
            "The release pull request, from the release branch to the production branch, is opened by a delivery invocation "
            "that commits and pushes nothing.",
            "**Hotfix:** `hotfix/x.y.z` is a task branch whose base branch is the production branch",
        ), self.model)

    def test_production_is_merged_back_into_the_integration_and_the_open_release_branches(self) -> None:
        self.assert_all_in((
            "after each merge into the production branch, the tag `vx.y.z` goes on that merge commit",
            "is merged into the integration branch and into each open release branch",
            "a task branch cut from it merges the production branch, and its pull request is merged with a merge commit",
        ), self.model)

    def test_a_release_branch_or_a_tag_needs_the_users_message_for_that_version(self) -> None:
        self.assert_all_in((
            "the user creates them, or authorizes each one: the user's own message names the operation and the exact "
            "version, the main agent quotes it on the release's issue first, and one delivery invocation, whose hand-off "
            "carries that quote, creates only that ref.",
            "One authorization covers one ref, and the delivery authorization covers none.",
            "Never move, delete or recreate a ref: when it already exists, stop and report `blocked`.",
        ), self.model)

    def test_the_roles_that_do_not_run_are_reported_and_a_conflict_is_reviewed(self) -> None:
        self.assert_all_in((
            "one delivery invocation each, without Reviewer or QA, since their content was reviewed in its own pull requests; "
            "the report says those roles did not run, under this rule.",
            "On a conflict, the delivery invocation aborts the merge and reports `blocked` with the paths.",
            "commits it locally with Git's default message, its only commit outside a delivery and outside the message "
            "convention.",
            "The Reviewer reviews the conflicting paths, which its hand-off names, as the `change-review` skill says; QA "
            "verifies and a delivery invocation delivers it.",
        ), self.model)

    def test_the_board_tells_delivered_from_released_and_closing_is_explicit(self) -> None:
        self.assert_all_in((
            "To Deploy means merged into the integration branch and waiting for the release (delivered); Done means its "
            "release is merged into the production branch (released).",
            "A hotfix item goes to Done when its pull request is merged into the production branch.",
            "Pull requests and commit messages use `Refs #<number>`, never a closing keyword; after the release is merged, the "
            "main agent closes its issues as completed and moves them to Done.",
        ), self.model)

    def test_the_generated_codex_instructions_carry_the_section(self) -> None:
        self.assertIn(section(self.rule, "Branching model").strip(), read("dist/codex/AGENTS.md"))


class DeliverySkillTests(TextTestCase):
    """AC6 and AC10: the `delivery` skill and the `dev` agent follow the rule."""

    def setUp(self) -> None:
        self.skill = read("core/skills/delivery/SKILL.md")
        self.commits = section(self.skill, "Commits and pull request")

    def test_no_delivery_commits_on_a_protected_branch(self) -> None:
        self.assertIn("is the hand-off's task branch and is not a protected branch, as the `git-workflow` rule defines them; "
                      "otherwise stop and report `blocked`.", self.commits)
        self.assertNotIn("default branch", self.skill)

    def test_the_inputs_name_the_models_branches_and_the_kind_of_delivery(self) -> None:
        self.assert_all_in((
            "- when the project declares a branching model, its integration and production branches and the form of its release "
            "branches;",
            "- the kind of delivery, a task when the hand-off names no other: a release pull request (with the release branch "
            "and its commit), a merge-back "
            "(saying whether the Dev already committed the merge) or the creation of one ref (with its name, the user's quoted "
            "authorization and, for a tag, the merge commit to tag);",
            "When an input that the kind of delivery uses is missing,",
        ), section(self.skill, "Inputs"))

    def test_a_release_pull_request_is_continued_without_the_task_branch(self) -> None:
        self.assertIn("For a release pull request, skip that branch check and the comparison with your local HEAD: confirm "
                      "instead that its head branch is the release branch, its head commit equals the hand-off's commit and "
                      "its base is the production branch; otherwise stop and report `blocked`.",
                      section(self.skill, "Continuing a delivery"))

    def test_a_release_pull_request_commits_and_pushes_nothing(self) -> None:
        self.assert_all_in((
            "step 1 does not apply. Commit nothing, push nothing and do not check the release branch out.",
            "with the release branch as head and the production branch as base, then follow the checks.",
            "Fix nothing here: report every failure.",
            "The report says that Reviewer and QA did not run, as the `git-workflow` rule allows.",
        ), only_line(self.commits, "**A release pull request**"))

    def test_a_merge_back_stops_on_a_conflict_and_delivers_the_devs_merge(self) -> None:
        self.assert_all_in((
            "Fetch, then create the task branch from its base branch on the remote, merge the production branch into it (`git merge "
            "--no-ff <remote>/<production>`, with the default message) and continue from step 4",
            "the report says that Reviewer and QA did not run, as the `git-workflow` rule allows",
            "On a conflict, abort the merge and report `blocked` with the conflicting paths.",
            "check that the merge commit is on the task branch, then continue from step 2 for any task paths",
        ), only_line(self.commits, "**A merge-back**"))

    def test_one_authorized_ref_is_created_from_its_exact_commit(self) -> None:
        self.assert_all_in((
            "carries the user's quoted authorization for that operation and version; without the quote, report `blocked`.",
            "check on the remote that the ref does not exist; when it does, report `blocked`.",
            "from the tip of the integration branch on the remote (`git push <remote> "
            "<remote>/<integration>:refs/heads/<release branch>`)",
            "on the release or hotfix merge commit that the hand-off names, after checking that it is in the production "
            "branch on the remote",
            "annotated or lightweight, as the project's earlier tags are",
            "pushed alone (`git push <remote> refs/tags/v<version>`)",
            "Create no other ref, never move, delete or recreate one, and publish no release.",
            "the result is `no checks`",
        ), only_line(self.commits, "**Creating a release branch or a tag**"))

    def test_the_dev_commits_outside_a_delivery_only_the_conflicted_merge_back(self) -> None:
        for rel in ("core/agents/dev.md", "dist/claude/agents/dev.md", "dist/codex/agents/dev.toml"):
            with self.subTest(file=rel):
                self.assertIn("as the `git-workflow` rule authorizes and the `delivery` skill describes, except the merge "
                              "commit of a conflicted merge-back, which that rule allows. Never deploy", read(rel))


class ReviewTests(TextTestCase):
    """The review of a conflicted merge-back, and the base that a second AI compares with."""

    def test_change_review_names_commands_that_show_a_one_sided_resolution(self) -> None:
        self.assert_all_in((
            "A conflicted merge-back: review the resolution in the conflicting paths the hand-off names",
            "`git show --remerge-diff <merge>` (Git 2.36 or later)",
            "`git diff <merge>^1 <merge> -- <paths>` and `git diff <merge>^2 <merge> -- <paths>`",
            "a plain `git show` hides a resolution that took one side",
        ), section(read("core/skills/change-review/SKILL.md"), "What to evaluate"))

    def test_the_second_ai_runs_compare_with_the_base_branch(self) -> None:
        skill = read("core/skills/second-ai/SKILL.md")

        self.assertEqual(skill.count("--base <base branch>"), 2)
        self.assertIn("with the task's base branch, as the `git-workflow` rule defines it", skill)
        self.assertIn("--base <base branch>", read("core/skills/second-ai/references/phase-runs.md"))
        self.assertIn("the task's base branch as `--base`", read("docs/second-ai.md"))

    def test_no_installed_text_compares_with_the_default_branch(self) -> None:
        for directory in ("core", "targets", "dist"):
            for path in sorted((REPO_ROOT / directory).rglob("*")):
                if path.is_file():
                    with self.subTest(file=path.relative_to(REPO_ROOT).as_posix()):
                        self.assertNotIn("--base <default branch>", path.read_text(encoding="utf-8"))


class DeclarationTests(TextTestCase):
    """AC1 and AC5: the two real lines have the form the rule defines."""

    def test_this_repository_declares_its_model_once_alone_on_its_line(self) -> None:
        # Any other line with the key would be malformed.
        (line,) = [line for line in read("AGENTS.md").split("\n") if "branch-model:" in line]
        match = DECLARATION.fullmatch(line)

        self.assertIsNotNone(match, line)
        self.assertEqual(match.groups(), ("develop", "release", None))

    def test_an_unedited_project_template_declares_nothing_and_points_to_the_line(self) -> None:
        template = read("docs/templates/project/AGENTS.md")
        item = only_line(section(template, "Overrides of global defaults"), "- Branching model:")

        self.assertNotIn("branch-model:", template, "an unedited copy would be a malformed declaration")
        self.assert_all_in(("replace this line with the exact line", "\"Adopting the branching model\"", "or delete it",
                            "without it, pull requests target the default branch"), item)

    def test_the_customization_guide_quotes_the_rule(self) -> None:
        row = only_line(read("docs/customization.md"), "| Branching model |")
        (line,) = re.findall(r"`(branch-model:[^`]*)`", row)

        self.assertIsNotNone(DECLARATION.fullmatch(line), line)
        self.assert_all_in(("(../core/rules/git-workflow.md#branching-model)",
                            "*unless the project's instructions declare a model with this exact line*",
                            "(#adopting-the-branching-model)"), row)

    def test_the_customization_guide_says_what_the_line_commits_a_project_to(self) -> None:
        guide = read("docs/customization.md")
        _, _, rest = guide.partition("\n### Adopting the branching model\n")
        adopting = rest.split("\n## ", 1)[0]
        (line,) = re.findall(r"(?m)^branch-model:.*$", adopting)

        self.assertIsNotNone(DECLARATION.fullmatch(line), line)
        self.assert_all_in((
            "up to 0.3.0 do not read the line", "make the integration branch the repository's default branch until everyone",
            "Replace prose that describes an integration branch with the line",
            "`x.y.z` is typed literally", "`hotfix/x.y.z`", "`vx.y.z`", "never a closing keyword",
            "Done means merged into the production branch",
        ), adopting)

    def test_the_upgrade_note_warns_about_the_versions_that_ignore_the_line(self) -> None:
        self.assert_all_in(("up to 0.3.0 do not read the `branch-model` line",
                            "make the integration branch the repository's default branch until everyone",
                            "replace prose that describes an integration branch with the line"), flat(read("CHANGELOG.md")))


class GuideTests(TextTestCase):
    """AC2 to AC4, AC7, AC9 and AC10: the contribution guide, its diagram and the installation commands."""

    def setUp(self) -> None:
        self.guide = section(read("CONTRIBUTING.md"), "Branching and releases")

    def test_the_guide_states_the_schedule_and_who_revises_it(self) -> None:
        self.assertIn("every two weeks at first, to be revised by the owner", self.guide)

    def test_the_guide_links_the_rule_and_the_diagram(self) -> None:
        self.assert_all_in(("(core/rules/git-workflow.md#branching-model)", f"({DIAGRAM})"), self.guide)

    def test_the_guide_covers_every_flow_and_its_authority(self) -> None:
        self.assert_all_in(("`develop`", "`release/x.y.z`", "`hotfix/x.y.z`", "`vx.y.z`", "Merge-back",
                            "Merge, with a merge commit", "authorizes an agent", "GitHub Release",
                            "Only with its own explicit authorization"), self.guide)

    def test_the_guide_lists_the_rulesets(self) -> None:
        self.assert_all_in(("| `main` |", "| `develop` |", "| `release/*` |", "`checks` and `full`",
                            "`do_not_enforce_on_create: true`", "the behavior with it off was not tested"), self.guide)

    def test_the_guide_describes_the_tag_ruleset_and_why_creation_stays_open(self) -> None:
        self.assert_all_in(("the ruleset `version`", "without bypass, blocks updates, deletions and force pushes",
                            "It must not restrict creation", "stop everyone, the owner included, from creating a release tag"),
                           self.guide)
        self.assertNotIn("not applied", self.guide)

    def test_the_guide_covers_a_pull_request_retargeted_to_main(self) -> None:
        self.assert_all_in(("retargeted to `main`", "until a push or a close and reopen", "only when `full` shows as run"),
                           self.guide)

    def test_the_interim_hotfix_has_a_local_alternative_to_the_unproven_manual_run(self) -> None:
        self.assert_all_in(("`gh workflow run validate.yml --ref hotfix/x.y.z`", "checks that the run started",
                            "If it does not start", "the full suite runs locally on the hotfix branch"), self.guide)

    def test_the_diagram_has_its_header_and_an_allowed_type(self) -> None:
        text = read(DIAGRAM)

        self.assertRegex(text, r"\A# [^\n]+\n\n[^\n]+\n\nSources: [^\n]+\n\n```mermaid\nflowchart LR\n")
        self.assertEqual(text.count("```"), 2)
        for source in re.findall(r"`([^`]+)`", re.search(r"(?m)^Sources: (.+)$", text)[1]):
            with self.subTest(source=source):
                self.assertTrue((REPO_ROOT / source).is_file())
        self.assert_all_in(("develop -->|cut| task", "release -->|\"release pull request: checks and full suite\"| main",
                            "main -->|cut| hotfix", "back -->|\"pull request: merge commit\"| develop",
                            "backrel -->|\"pull request: merge commit\"| release"), text)

    def test_a_new_installation_clones_the_released_branch(self) -> None:
        for rel in ("README.md", "docs/installation.md"):
            with self.subTest(file=rel):
                clones = re.findall(r"(?m)^git clone .*$", read(rel))

                self.assertTrue(clones)
                self.assertEqual([line for line in clones if not line.startswith("git clone --branch main ")], [])


if __name__ == "__main__":
    unittest.main()
