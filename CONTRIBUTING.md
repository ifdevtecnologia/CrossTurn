# Contributing

## Scope

This repository holds only **global** defaults that make sense for any project: engineering principles, testing and Git rules, general-purpose skills and agents. Product names, business domains, stack-specific business rules, project-specific reviewers and machine-specific paths belong in each project's own instructions (its `AGENTS.md` plus the tool's project files; see [docs/customization.md](docs/customization.md)), not here.

Keep instructions concise and non-contradictory. Rules live in one place (`core/rules/`); skills, agents and `core/instructions.md` reference them instead of copying them. Always-loaded files stay short; phase-specific skill procedures go in the skill's `references/` directory. See [Context efficiency](docs/development.md#context-efficiency). Do not claim token or runtime savings that were not measured.

## Editing content

Edit the tool-neutral sources in `core/` and the tool-specific files in `targets/<tool>/`, then run `python3 scripts/build_targets.py` to regenerate `dist/<tool>/` and commit the result with the source change. Never edit `dist/` by hand: the validator (`build_targets.py --check`) rejects stale, missing or extra generated files. Agents in `core/agents/` declare `read_only: true` or `false` instead of tool lists; each target maps it to its own permissions.

## Changing scripts

- `scripts/install.sh` and `scripts/uninstall.sh` must stay safe and idempotent: validate everything before mutating, never replace whole parent directories, never delete unknown content, move (not delete) anything they replace, and refuse symlinked parent directories.
- Every behavior change in a script needs automated tests in `tests/`. Tests run scripts in subprocesses with a temporary `HOME`; never run them against, or monkeypatch, your real home directory.
- Keep scripts portable to Bash 3.2 and Python 3.9+. `scripts/install.sh` and `scripts/uninstall.sh` require only the standard-library `python3` itself (no pinned dependency, no PyYAML): `scripts/lib/claude_hooks.py` uses it for the safe, structured JSON removal of the notification hooks that earlier versions merged into `~/.claude/settings.json`, a file the installer cannot link or copy like the managed items because it is user-owned and mutable, and `scripts/lib/seed_settings.py` to create the settings file. The validator and tests separately depend on the pinned PyYAML in `requirements-dev.txt` (for real, safe YAML frontmatter parsing), next to the pinned lint and coverage tools. Do not add dependencies without a concrete need; if one becomes necessary, pin it there and document it in [docs/development.md](docs/development.md#prerequisites) and CI.
- Keep the executable bit on `scripts/install.sh`, `scripts/uninstall.sh` and `scripts/validate.sh`; the validator rejects them otherwise.
- When changing the validator, add both a failing fixture and a passing counterpart (for example a forbidden instruction and the same words used as a prohibition). Never weaken a security check to make the repository pass; fix the content instead.

## Security

- Never commit credentials, tokens, keys, auth files or real personal data. Test fixtures are synthetic and generated at runtime in temporary repositories; do not add real-looking secrets or sensitive filenames to the tree.
- The validator must never open files classified as sensitive by name.

## Before opening a pull request

```bash
python3 -m pip install -r requirements-dev.txt   # once
git ls-files -z '*.sh' | xargs -0 shellcheck
ruff check scripts tests benchmark process-metrics second-ai settings
for script in scripts/*.sh scripts/lib/*.sh; do bash -n "$script"; done
python3 scripts/build_targets.py --check
./scripts/validate.sh
python3 -m unittest discover -s tests -v
```

Add an entry under **Unreleased** in `CHANGELOG.md` for every user-visible change; a change that adds, moves or retires a managed item also adds an **Upgrade** note telling installed machines to rerun `./scripts/install.sh`.

All must pass locally, the full test suite included: on pull requests CI runs the lint, the validator and only the fast test tier, and the full suite with coverage runs on pull requests into `main` and weekly (see [Test tiers](docs/development.md#test-tiers)). Classify a new test module in `tests/tiers.txt`. Fix ShellCheck and Ruff findings instead of disabling them; an intentional exception is an inline disable comment with its reason.

## Branching and releases

This repository declares, in [AGENTS.md](AGENTS.md#git), the branching model that the [`git-workflow` rule](core/rules/git-workflow.md#branching-model) defines: task work merges into `develop`, the default branch, and reaches `main` only through a release, so `main` holds only released versions. The [diagram](docs/diagrams/activity-release.md) shows every path, and [decision record 0017](docs/decisions/0017-branching-model.md) the reasons.

**Schedule:** a release every two weeks at first, to be revised by the owner. A hotfix does not wait for it.

**Release:**

1. `release/x.y.z` is cut from the tip of `develop`.
2. Only fixes, the changelog and the version (the dated `CHANGELOG.md` section) enter it, through task branches cut from it and pull requests into it.
3. The release pull request, from `release/x.y.z` into `main`, lists `Refs #<number>` for each issue it ships. CI runs the full suite on it, once per push.
4. After the merge, the tag `vx.y.z` goes on the merge commit in `main`, and the issues of the release are closed.

**Hotfix:** an urgent fix uses `hotfix/x.y.z`, a task branch cut from `main`, with the fix, the changelog and the version. Its pull request targets `main` and it is tagged like a release.

**Merge-back:** after each merge into `main`, a task branch cut from `develop` merges `main`, and its pull request into `develop` is merged with a merge commit. The same is done for each release branch still open.

**A pull request retargeted to `main`:** a change of base starts no CI run, so `full` stays missing and the merge blocked until a push or a close and reopen. Merge into `main` only when `full` shows as run, not as skipped.

**A hotfix before the first release under this model reaches `main`:** its branch still has the earlier `validate.yml`, which skips `full` on the pull request, and a skipped check does not block the merge. Before merging, the owner starts it with `gh workflow run validate.yml --ref hotfix/x.y.z`, checks that the run started and reads its result. If it does not start, which is possible because the `validate.yml` of the default branch has no manual trigger any more, the full suite runs locally on the hotfix branch, in a clean clone, before the merge.

### Who does what

| Operation | Agent | The owner |
| --- | --- | --- |
| Task branch and pull request into `develop` | Under the delivery authorization | Merge |
| Cut `release/x.y.z` | Only in a delivery invocation whose hand-off quotes the owner's message for that version; the delivery authorization does not cover it | Cuts it, or authorizes an agent |
| Fix, changelog or version pull request into the release branch | Under the delivery authorization | Merge |
| Release pull request, into `main` | Opens it under the delivery authorization; no commit, no push | Merge, with a merge commit |
| `hotfix/x.y.z` and its pull request into `main` | Under the delivery authorization; it is a task branch | Merge, with a merge commit |
| Tag `vx.y.z` | As for the release branch, for that version, on the release or hotfix merge commit | Creates it, or authorizes an agent |
| GitHub Release | Only with its own explicit authorization, which the tag's does not cover | Publishes it, or authorizes an agent |
| Merge-back branches and pull requests | Under the delivery authorization | Merge, with a merge commit |
| Rulesets, default branch, board automations | Never; only proposes | Always |

### Rulesets

The owner applies them. The three for branches require a pull request (no approvals, since the owner's account opens them), allow merge commits only, block force pushes and have no bypass:

| Branches | Required checks, strict | Also |
| --- | --- | --- |
| `main` | `checks` and `full` | No deletion |
| `develop` | `checks` | No deletion |
| `release/*` | `checks`, with `do_not_enforce_on_create: true` | Creation and deletion allowed |

- A squash or a rebase of a release or a merge-back would leave `main` and `develop` with different histories, and the next release pull request out of date.
- `do_not_enforce_on_create: true` lets a release branch be cut before any check ran on it; the behavior with it off was not tested.
- `hotfix/*` has no ruleset: it is the task branch of a pull request into `main`.
- Renaming a CI job changes the required check names in the same step; otherwise pull requests wait for a check that never reports.
- The job `full` has its own workflow, without an `if`, because a skipped job satisfies a required check (see [Test tiers](docs/development.md#test-tiers)).

For the tags `v*`, the ruleset `version`, without bypass, blocks updates, deletions and force pushes, so that a release tag is never moved or deleted. It must not restrict creation: without bypass, that would stop everyone, the owner included, from creating a release tag.

## Commits and pull requests

Follow [core/rules/git-workflow.md](core/rules/git-workflow.md): a dedicated branch per task, cut from `develop`, one commit per logical change with the emoji Conventional Commits format, and a pull request into `develop` that a human reviews and merges. Pull requests and commit messages reference the issue with `Refs #<number>`, never a closing keyword. Describe in the pull request what was validated and any risk to existing installations (renamed or removed managed paths affect every machine that installed the toolkit).
