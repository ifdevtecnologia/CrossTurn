# 0017. Branching model declared in one line

- **Status:** Accepted (2026-12-26)
- **Date:** 2026-12-26
- **Issue:** #235 (story of epic #232).
- **Approval:** proposed by the architect and reviewed by the architect-reviewer (cycle 1, approved with
  reservations, findings F1 to F15, all incorporated). The owner confirmed it on 2026-12-26 with the
  recommended answers, except one: an agent may create a release branch or a tag with the owner's recorded
  authorization (decision 4). Checked on 2026-12-26: `develop` is the default branch, the tag `v0.3.0` is at
  7ccad76, and the active branch rulesets are those of decision 9. A throwaway `release/*` branch could be
  created from `develop` under them, with `do_not_enforce_on_create: true`; the behavior with it off was not
  tested.
  The review of the implementation then made items 1, 8 and 9 stricter: which lines count as malformed, a
  workflow of its own for `full`, and a tag ruleset, which the owner has since applied.

## Context

Every task pull request targets the default branch, and the `git-workflow` rule says so in three places.
With 1.0 published, each merge to `main` should be a release. The owner asked (2026-12-25) that any project
may adopt an integration branch and release branches by one line of its instructions, that projects
declaring nothing keep the current flow, and that no agent pushes to a protected branch, merges or tags
without the owner's recorded authorization. The installed rule is read from checkouts that track `main`.
`core/instructions.md` has 53 free bytes. GitHub ignores closing keywords in a pull request that does not
target the default branch, and applies those of a commit message when the commit reaches it.

## Decision

1. **Declaration.** The exact line `branch-model: integration=<branch> release=<prefix>/x.y.z`, alone on
   its line in the project's instructions that load every session; ` production=<branch>` may follow
   (default `main`, never the integration branch). Hotfix branches are `hotfix/x.y.z` and tags `vx.y.z`.
   The main agent alone reads it and names the model's branches in each hand-off. Any other line of those
   instructions that contains the key with its colon is malformed. That, lines that differ, equal
   integration and production branches, the release prefix `hotfix`, or a missing integration or production
   branch stops branch creation and delivery; nothing is guessed or created. Rejected: positional tokens
   (implicit roles), several lines (not one line), a parser in code (no code consumer).
2. **Base branch, defined once.** The `git-workflow` rule defines the base branch (the default branch, or
   the integration branch of a declared model; the release branch for release fixes; the production branch
   for a hotfix) and the protected branches. The `delivery` and `second-ai` skills name it instead of the
   default branch. `core/instructions.md` does not change.
3. **Release and hotfix.** A release branch is cut from the tip of the integration branch and receives only
   fixes, the changelog and the version, by pull requests; its release pull request, to the production
   branch, is opened by a delivery invocation that commits and pushes nothing. A hotfix is a task branch
   from the production branch.
4. **Release branch and tag.** The user creates them or authorizes each one. The user's own message names
   the operation and the exact version; the main agent quotes it on the release's issue first; one
   delivery invocation, whose hand-off carries the quote, creates only that ref: the release branch from
   the integration tip, or the tag on the release or hotfix merge commit in the production branch. One
   authorization covers one ref, the delivery authorization covers none, and an existing ref is never
   moved, deleted or recreated. No other push to a protected branch is allowed, and publishing a release
   keeps its own authorization. Rejected: the owner alone (the owner chose otherwise) and a standing
   authorization.
5. **Merge-back.** After each merge into production, it is merged into the integration branch and into each
   open release branch, through a task branch cut from the target and a pull request merged with a merge
   commit. Rejected: a pull request with the production branch as head (unusable under strict status
   checks) and a direct push.
6. **Roles.** The release pull request and a merge-back without conflict are one delivery invocation each,
   without Reviewer or QA, because their content was reviewed in its own pull requests; the report says
   those roles did not run. On a conflict the delivery stops and reports the paths; the Dev commits the
   resolved merge locally with Git's default message, its only commit outside a delivery and outside the
   message convention; the Reviewer reviews the conflicting paths against both parents, as the
   `change-review` skill says; QA verifies; a delivery invocation commits any later fix and delivers.
   Rejected: an uncommitted merge held across Review and QA, and a review by `git show` alone, which hides
   a resolution that took one side.
7. **Board.** The release is the item's deployment: To Deploy is delivered, at the merge into the
   integration branch; Done is released, at the merge into production; a hotfix goes straight to Done.
   Pull requests and commit messages use `Refs`; the main agent closes the issues after the release.
   No status is added.
8. **CI of this repository.** The full suite also runs on pull requests whose base is `main`; pull request
   checks already run for every base; the Sonar job never runs on a pull request event. The jobs `full` and
   `sonar` have their own workflow, filtered by base branch in its trigger. GitHub documents that a skipped
   job satisfies a required check, and a change of base starts no run: with a condition on the job, a pull
   request opened into `develop` and retargeted to `main` could merge with `full` skipped. Now the check is
   missing and the merge waits for a push or a reopening. Rejected: a condition on the job (it fails open)
   and also running on `edited` (every edit of a title or description would start the suite). The weekly
   schedule stays until the CI budget story replaces it with a run on each merge into `develop`.
9. **This repository.** It declares `branch-model: integration=develop release=release/x.y.z`, releases
   every two weeks at first, and documents the rulesets: merge commits only and the `checks` job required
   on `develop`, `release/*` and `main`; the `full` job also on `main`; required checks not enforced when a
   release branch is created. A ruleset for `v*` tags, without bypass, blocks updates, deletions and force
   pushes, so that a release tag is never moved or deleted. It must not restrict creation: without bypass,
   that would stop everyone, the owner included, from creating a release tag.

## Consequences

- Projects without the line see no change.
- The rule grows by about 3.8 KB of always-loaded text; the `dev` agent gains one clause, the `delivery`
  skill three paragraphs, two inputs and a continuation case, and the `change-review` skill one paragraph.
- Issues stay open until their release; closing is explicit.
- Each release branch and each tag needs the owner's act or the owner's message for that version; an
  agent never creates one under the general delivery authorization.
- Release pull requests and conflict-free merge-backs are delivered without Reviewer and QA, and say so.
- Until the first release reaches `main`, installed machines run the previous rule, and a hotfix pull request
  carries the previous workflow, which skips `full`: the owner starts it by hand or, since that manual run is
  unproven after the split, the full suite runs locally on the hotfix branch before the merge.
- A machine whose toolkit is not updated ignores the line silently and targets the default branch, so a
  project keeps its integration branch as the default until everyone has updated.
- Between a release and its merge-back, the second AI's ask-before-run rule, which compares the toolkit
  checkout with its default branch, may ask more often. A follow-up issue is proposed to the owner.
- The tag ruleset, not only the `git-workflow` rule, keeps release tags from being moved or deleted, by the
  owner too: a tag on the wrong commit stays unless the owner first changes the ruleset.
- With `develop` as the default branch, the scheduled full run tests `develop`, and the Sonar analysis
  runs only on a manual run for `main`.
- New clones must name `main` to install a released version; the installation docs say so.
- Revisit if a project needs several integration branches, another version pattern, or configurable hotfix
  or tag names; if agents misread the line more than once (then parse it in code); or if merge-back
  conflicts are frequent.
