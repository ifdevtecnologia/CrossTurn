"""Acceptance tests of the branching model (issue #235, decision record 0017): the Git commands that the `delivery` and
`change-review` skills document are read from their text and run against disposable local repositories, so a command that
stops doing what the criteria ask fails here (AC2, AC3, AC4 and AC10). The text itself is checked by test_branch_model.py.
Pull request merges, which a human makes on the server, are played by a second clone.
"""

from __future__ import annotations

import os
import re
import shlex
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DELIVERY = (REPO_ROOT / "core/skills/delivery/SKILL.md").read_text(encoding="utf-8")
CHANGE_REVIEW = (REPO_ROOT / "core/skills/change-review/SKILL.md").read_text(encoding="utf-8")
MERGE_BACK = "chore/merge-back"
NAMES = {
    "<remote>": "origin",
    "<integration>": "develop",
    "<production>": "main",
    "<release branch>": "release/1.2.0",
    "<version>": "1.2.0",
    "<task-branch>": MERGE_BACK,
}
UNRELEASED = "# Changelog\n\n## Unreleased\n\n- One.\n"
RELEASED = "# Changelog\n\n## 1.2.0\n\n- One, released.\n"
NEXT = "# Changelog\n\n## Unreleased\n\n- One.\n- Two.\n"


def documented(text: str, start: str, **names: str) -> list[str]:
    """The one documented command that starts with <start>, with every placeholder replaced."""
    commands = {command for command in re.findall(r"`(git [^`]+)`", text) if command.startswith(start)}
    if len(commands) != 1:
        raise AssertionError(f"{len(commands)} documented commands start with {start!r}, not one: {commands}")

    command = commands.pop()
    for placeholder, value in {**NAMES, **{f"<{name}>": value for name, value in names.items()}}.items():
        command = command.replace(placeholder, value)
    if re.search(r"<[a-z -]+>", command):
        raise AssertionError(f"unknown placeholder in {command!r}")

    return shlex.split(command)


class GitFlowTestCase(unittest.TestCase):
    """A bare remote with `main` and `develop`, the agent's clone and the clone that plays the server's merges."""

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.remote, self.agent, self.server = (self.root / name for name in ("remote.git", "agent", "server"))
        self.env = {
            "PATH": os.environ["PATH"], "HOME": str(self.root), "LC_ALL": "C",
            "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", "GIT_TERMINAL_PROMPT": "0",
            "GIT_AUTHOR_NAME": "Test", "GIT_AUTHOR_EMAIL": "test@example.com",
            "GIT_COMMITTER_NAME": "Test", "GIT_COMMITTER_EMAIL": "test@example.com",
        }
        self.git(self.root, "init", "-q", "--bare", "--initial-branch=develop", str(self.remote))
        self.git(self.root, "clone", "-q", str(self.remote), str(self.server))
        self.git(self.server, "checkout", "-q", "-B", "main")
        self.commit(self.server, "CHANGELOG.md", UNRELEASED)
        self.git(self.server, "push", "-q", "origin", "main", "main:develop")
        self.git(self.root, "clone", "-q", str(self.remote), str(self.agent))

    def run_git(self, directory: Path, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(["git", *args], cwd=directory, env=self.env, stdin=subprocess.DEVNULL,
                              capture_output=True, text=True, timeout=60, check=False)

    def git(self, directory: Path, *args: str) -> str:
        result = self.run_git(directory, *args)
        self.assertEqual(result.returncode, 0, f"git {' '.join(args)}: {result.stderr}")

        return result.stdout.strip()

    def run_documented(self, text: str, start: str, **names: str) -> subprocess.CompletedProcess:
        return self.run_git(self.agent, *documented(text, start, **names)[1:])

    def deliver(self, start: str, **names: str) -> None:
        result = self.run_documented(DELIVERY, start, **names)
        self.assertEqual(result.returncode, 0, result.stderr)

    def commit(self, directory: Path, name: str, content: str) -> str:
        (directory / name).write_text(content, encoding="utf-8")
        self.git(directory, "add", "--", name)
        self.git(directory, "commit", "-q", "-m", f"change {name}")

        return self.git(directory, "rev-parse", "HEAD")

    def refs(self) -> dict[str, str]:
        """The commit, or the tag object, of each branch and tag on the remote."""
        lines = self.git(self.remote, "for-each-ref", "--format=%(refname) %(objectname)").splitlines()

        return dict(line.split(" ") for line in lines)

    def pull_request(self, base: str, name: str, content: str, head: str = "feat/task") -> str:
        """A pull request with one commit, from a branch cut from <base>, merged on the server."""
        self.git(self.server, "fetch", "-q")
        self.git(self.server, "checkout", "-q", "-B", head, f"origin/{base}")
        self.commit(self.server, name, content)
        self.git(self.server, "push", "-q", "origin", head)
        merge = self.merge_on_server(head, base)
        self.git(self.server, "push", "-q", "origin", "--delete", head)

        return merge

    def merge_on_server(self, head: str, base: str, *mode: str) -> str:
        """Merge the pushed branch <head> into <base>, with a merge commit unless <mode> says otherwise."""
        self.git(self.server, "fetch", "-q")
        self.git(self.server, "checkout", "-q", "-B", base, f"origin/{base}")
        self.git(self.server, "merge", "-q", *(mode or ("--no-ff", "-m", f"Merge {head}")), f"origin/{head}")
        if "--squash" in mode:
            self.git(self.server, "commit", "-q", "-m", f"Squash {head}")
        self.git(self.server, "push", "-q", "origin", base)

        return self.git(self.server, "rev-parse", "HEAD")

    def cut_release(self) -> None:
        self.git(self.agent, "fetch", "-q")
        self.deliver("git push <remote> <remote>/<integration>:")

    def start_merge_back(self, base: str = "develop") -> subprocess.CompletedProcess:
        self.git(self.agent, "fetch", "-q")
        self.git(self.agent, "checkout", "-q", "--no-track", "-B", MERGE_BACK, f"origin/{base}")

        return self.run_documented(DELIVERY, "git merge --no-ff")

    def merge_back(self, base: str = "develop", *mode: str) -> None:
        """A merge-back without conflict: the documented merge and push, then the pull request's merge."""
        result = self.start_merge_back(base)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.deliver("git push <remote> <task-branch>")
        self.merge_on_server(MERGE_BACK, base, *mode)
        self.git(self.server, "push", "-q", "origin", "--delete", MERGE_BACK)

    def contains(self, branch: str, commit: str) -> bool:
        return self.run_git(self.remote, "merge-base", "--is-ancestor", commit, branch).returncode == 0

    def files(self, branch: str) -> set[str]:
        return set(self.git(self.remote, "ls-tree", "--name-only", branch).splitlines())


class ReleaseRefTests(GitFlowTestCase):
    """AC2, AC3 and AC10: the one ref that an authorized delivery invocation creates."""

    def test_ac2_the_release_branch_starts_at_the_remote_tip_of_the_integration_branch(self) -> None:
        self.git(self.agent, "checkout", "-q", "develop")
        self.commit(self.agent, "unpushed.txt", "local work\n")
        tip = self.pull_request("develop", "feature.txt", "reviewed\n")
        before = self.refs()

        self.cut_release()

        self.assertEqual(self.refs(), {**before, "refs/heads/release/1.2.0": tip})
        self.assertEqual(self.git(self.agent, "branch", "--show-current"), "develop", "nothing is checked out")

    def assert_only_the_tag_is_pushed(self, *options: str) -> None:
        """Tag the release's merge commit with `git tag <options>` and push the tag beside other unpushed work."""
        self.cut_release()
        self.pull_request("release/1.2.0", "CHANGELOG.md", RELEASED)
        merge = self.merge_on_server("release/1.2.0", "main")
        self.commit(self.agent, "unpushed.txt", "local work\n")
        self.git(self.agent, "tag", "v9.9.9")
        before = self.refs()

        self.git(self.agent, "fetch", "-q")
        self.git(self.agent, "tag", *options, "v1.2.0", merge)
        self.deliver("git push <remote> refs/tags/")

        after = self.refs()
        self.assertEqual({ref: after.pop(ref) for ref in set(after) - set(before)}.keys(), {"refs/tags/v1.2.0"})
        self.assertEqual(after, before)
        self.assertEqual(self.git(self.remote, "rev-parse", "v1.2.0^{commit}"), merge)

    def test_ac3_a_lightweight_tag_is_pushed_alone_on_the_merge_commit_in_main(self) -> None:
        self.assert_only_the_tag_is_pushed()

    def test_ac3_an_annotated_tag_is_pushed_alone_on_the_merge_commit_in_main(self) -> None:
        self.assert_only_the_tag_is_pushed("-a", "-m", "1.2.0")

    def test_ac10_an_existing_tag_is_refused_and_does_not_move(self) -> None:
        self.git(self.server, "push", "-q", "origin", "main:refs/tags/v1.2.0")
        before = self.refs()
        self.commit(self.agent, "later.txt", "later\n")
        self.git(self.agent, "tag", "v1.2.0")

        result = self.run_documented(DELIVERY, "git push <remote> refs/tags/")

        self.assertNotEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.refs(), before)

    def test_ac10_the_check_for_an_existing_release_branch_comes_before_the_push_that_would_move_it(self) -> None:
        self.cut_release()
        first = self.refs()["refs/heads/release/1.2.0"]
        self.pull_request("develop", "later.txt", "not in the release\n")
        self.assertTrue(self.git(self.agent, "ls-remote", "origin", "refs/heads/release/1.2.0"), "the check sees it")

        self.cut_release()

        # Git fast-forwards a branch that has no commit of its own, so the documented check is the only protection.
        self.assertNotEqual(self.refs()["refs/heads/release/1.2.0"], first)
        self.assertLess(DELIVERY.index("check on the remote that the ref does not exist; when it does, report `blocked`"),
                        DELIVERY.index("git push <remote> <remote>/<integration>:"))

    def test_ac10_a_release_branch_with_fixes_is_never_overwritten(self) -> None:
        self.cut_release()
        self.pull_request("release/1.2.0", "fix.txt", "fix\n")
        self.pull_request("develop", "later.txt", "not in the release\n")
        before = self.refs()
        self.git(self.agent, "fetch", "-q")

        result = self.run_documented(DELIVERY, "git push <remote> <remote>/<integration>:")

        self.assertNotEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.refs(), before)


class MergeBackTests(GitFlowTestCase):
    """AC3 and AC4: `main` returns to `develop` and to an open release branch."""

    def release(self) -> str:
        """A release with one fix, merged into `main` while `develop` moved on."""
        self.cut_release()
        self.pull_request("release/1.2.0", "fix.txt", "fix\n")
        self.pull_request("develop", "next.txt", "next\n")

        return self.merge_on_server("release/1.2.0", "main")

    def test_ac3_the_merge_back_brings_the_release_into_develop_and_the_next_release_contains_main(self) -> None:
        merge = self.release()

        self.merge_back()

        self.assertTrue(self.contains("develop", merge))
        self.assertLessEqual({"fix.txt", "next.txt"}, self.files("develop"))
        self.assertEqual(self.git(self.agent, "log", "-1", "--format=%s"),
                         f"Merge remote-tracking branch 'origin/main' into {MERGE_BACK}")
        self.git(self.server, "push", "-q", "origin", "--delete", "release/1.2.0")
        self.cut_release()
        self.assertTrue(self.contains("release/1.2.0", merge), "its pull request into main is up to date")

    def test_ac3_a_squashed_merge_back_would_leave_the_next_release_behind_main(self) -> None:
        merge = self.release()

        self.merge_back("develop", "--squash")

        self.assertIn("fix.txt", self.files("develop"))
        self.assertFalse(self.contains("develop", merge), "why the guide allows merge commits only")

    def test_ac4_a_hotfix_from_main_reaches_develop_and_the_open_release_without_unreleased_work(self) -> None:
        self.pull_request("develop", "unreleased.txt", "unreleased\n")
        self.cut_release()
        self.pull_request("develop", "next.txt", "next\n")
        merge = self.pull_request("main", "hotfix.txt", "urgent\n", head="hotfix/1.1.1")
        self.assertEqual(self.files("main"), {"CHANGELOG.md", "hotfix.txt"})

        for base in ("develop", "release/1.2.0"):
            self.merge_back(base)

        self.assertTrue(self.contains("develop", merge))
        self.assertTrue(self.contains("release/1.2.0", merge))
        self.assertEqual(self.files("develop"), {"CHANGELOG.md", "hotfix.txt", "next.txt", "unreleased.txt"})
        self.assertEqual(self.files("release/1.2.0"), {"CHANGELOG.md", "hotfix.txt", "unreleased.txt"})


class ConflictTests(GitFlowTestCase):
    """AC3: a merge-back that conflicts stops, and the review sees the Dev's resolution."""

    def setUp(self) -> None:
        super().setUp()
        self.cut_release()
        self.pull_request("release/1.2.0", "CHANGELOG.md", RELEASED)
        self.pull_request("develop", "CHANGELOG.md", NEXT)
        self.merge_on_server("release/1.2.0", "main")

    def test_ac3_a_conflict_names_its_paths_and_the_aborted_merge_leaves_nothing_behind(self) -> None:
        before = self.refs()

        self.assertNotEqual(self.start_merge_back().returncode, 0)

        self.assertEqual(self.git(self.agent, "diff", "--name-only", "--diff-filter=U"), "CHANGELOG.md")
        self.git(self.agent, "merge", "--abort")
        self.assertEqual(self.git(self.agent, "status", "--porcelain"), "")
        self.assertEqual(self.git(self.agent, "rev-parse", "HEAD"), before["refs/heads/develop"])
        self.assertEqual(self.refs(), before)

    def one_sided_resolution(self) -> str:
        """The Dev's merge commit, whose resolution lost the released section."""
        self.assertNotEqual(self.start_merge_back().returncode, 0)
        self.git(self.agent, "checkout", "--ours", "--", "CHANGELOG.md")
        self.git(self.agent, "add", "--", "CHANGELOG.md")
        self.git(self.agent, "commit", "-q", "--no-edit")

        return self.git(self.agent, "rev-parse", "HEAD")

    def test_ac3_the_documented_diffs_show_a_resolution_that_took_one_side(self) -> None:
        merge = self.one_sided_resolution()
        lost = "-- One, released."

        self.assertNotIn("One, released.", self.git(self.agent, "show", merge), "a plain show hides it")
        shown = [self.run_documented(CHANGE_REVIEW, f"git diff <merge>^{parent} ", merge=merge, paths="CHANGELOG.md")
                 for parent in (1, 2)]
        self.assertEqual([result.returncode for result in shown], [0, 0], [result.stderr for result in shown])
        self.assertEqual(shown[0].stdout, "", "nothing changed from the integration side")
        self.assertIn(lost, shown[1].stdout)

    def test_ac3_the_documented_remerge_diff_shows_a_resolution_that_took_one_side(self) -> None:
        version = tuple(int(part) for part in re.findall(r"\d+", self.git(self.root, "--version"))[:2])
        if version < (2, 36):
            self.skipTest("git show --remerge-diff needs Git 2.36")
        merge = self.one_sided_resolution()

        result = self.run_documented(CHANGE_REVIEW, "git show --remerge-diff", merge=merge)

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("-- One, released.", result.stdout)


class LoadedInstructionsTests(unittest.TestCase):
    """AC5: any other line with the key stops the work, so no other loaded or copied file may hold one."""

    def test_ac5_no_other_project_instruction_or_template_holds_the_key(self) -> None:
        templates = [path for path in (REPO_ROOT / "docs/templates").rglob("*") if path.is_file()]
        self.assertTrue(templates)
        for path in (REPO_ROOT / "CLAUDE.md", *templates):
            with self.subTest(file=path.relative_to(REPO_ROOT).as_posix()):
                self.assertNotIn("branch-model:", path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
