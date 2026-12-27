# Study: OpenSpec

- **Issue:** [#243](https://github.com/ifdevtecnologia/CrossTurn/issues/243), epic [#242](https://github.com/ifdevtecnologia/CrossTurn/issues/242)
- **Version studied:** 2.4.2, repository commit `4f1cfc7` (2026-12-25)
- **Sources read on:** 2026-12-27, for every link in this report
- **Method:** official documentation, source code and GitHub data. OpenSpec was not installed or run, so behavior described here is what the sources say, not what we observed.

**In short.** OpenSpec keeps a lasting specification of what a system does, and plans each change as a small difference against it. CrossTurn has no such specification: its acceptance criteria belong to one task. That is the main idea worth adapting. OpenSpec has no independent review and does not require tests, so it does not replace the CrossTurn cycle. The main decision for the owner is proposal 3 in [section 4](#4-adopt-adapt-discard): a lasting specification that each task edits directly in its branch. OpenSpec's maintainers have chosen direct editing as their own future default, but have not released it.

## 1. What it is

OpenSpec describes itself as "a lightweight and configurable framework for creating and managing software specifications" ([site][site]). It is a command-line tool plus a set of skills that an AI coding tool follows.

| Fact | Value | Source | Read |
| --- | --- | --- | --- |
| Owner | Fission AI, Inc. | [Terms of Use][terms] | 2026-12-27 |
| Maintainers | Two core maintainers, one automation maintainer, one advisor | [MAINTAINERS.md][maintainers] | 2026-12-27 |
| License | MIT, for the command-line tool | [LICENSE][license] | 2026-12-27 |
| Created | 2025-08-05 | [GitHub API][api-repo] | 2026-12-27 |
| Popularity | 77,912 stars, 5,318 forks | [GitHub API][api-repo] | 2026-12-27 |
| Downloads | 7,929,380 on npm from 2026-11-27 to 2026-12-26 (downloads, not users) | [npm API][api-npm] | 2026-12-27 |
| Releases | 2.0.0 on 2026-11-11, then seven more up to 2.4.2 on 2026-12-21 | [Releases][releases] | 2026-12-27 |
| Commits | 199 from 2026-09-28 to 2026-12-26, counted over all result pages | [GitHub API][api-commits] | 2026-12-27 |
| Contributors | 151, anonymous ones included; the two core maintainers have the most commits (548 and 232) | [GitHub API][api-contributors] | 2026-12-27 |
| Open work | 188 issues, 94 pull requests | [Issues][issues], [pull requests][pulls] | 2026-12-27 |

Pull requests are accepted only from maintainers and invited contributors; everyone else starts with an issue ([CONTRIBUTING.md][contributing]). The company also has two products that are not covered here: Desktop, in beta ([announcement][desktop]), and Cloud ([privacy policy][privacy]).

## 2. How it works

**Which documentation is current.** The site is built from the `docs-lab/` folder. The `docs/` folder is marked as legacy by [its own README][legacy-readme] and still shows the `/opsx:*` commands that version 2.0 removed. This report uses `docs-lab/`, the skills and the source, and says so when a fact comes only from the legacy folder.

**Concepts** ([glossary][glossary])

- **Spec:** how one area of the system (a *capability*) behaves today.
- **Change:** one unit of work, kept in one folder with its planning files.
- **Delta spec:** the part of a change that lists only the requirements it adds, modifies, removes or renames.
- **Archive:** the step that merges the deltas into the specs and stores the finished change.
- **Schema:** the definition of which planning files a change has and in what order. The default is `spec-driven`.

**Files it creates in a project** ([setup][setup], [spec-driven schema][spec-driven])

```text
openspec/
├── config.yaml                  project settings
├── specs/<capability>/spec.md   current behavior
└── changes/
    ├── <change>/
    │   ├── .openspec.yaml       metadata
    │   ├── proposal.md          why, and what changes
    │   ├── specs/…/spec.md      delta specs
    │   ├── design.md            how; only when the change needs it
    │   └── tasks.md             checklist
    └── archive/<date>-<change>/ finished changes
```

**Flow.** Explore (optional), propose, review by the user, apply, archive ([quickstart][quickstart]).

**Skills.** Six workflows are installed by default: `explore`, `propose`, `apply`, `update`, `sync` and `archive`. Six are optional: `new`, `continue`, `ff`, `verify`, `bulk-archive` and `onboard`. A router skill, `openspec`, comes with every profile ([profiles][profiles]). A skill is called as `/openspec-propose` in most tools and `$openspec-propose` in Codex.

**Commands.** The skills call the `openspec` command, which people can also use. The main ones are `init`, `update`, `list`, `show`, `status`, `instructions`, `validate` and `archive` ([CLI reference][cli]).

**Supported AI tools.** The documentation lists 45 tools by name, Claude Code, Codex and Antigravity among them, plus a universal option for any tool that reads `.agents/skills/` ([supported tools][tools]).

**Beta.** *Stores* keep the specs and changes in a separate repository shared by several code repositories ([stores][stores]).

**Where it is going: decided, not released.** On 2026-12-03 the lead maintainer recorded the decision to make direct editing of the specs the default, without mandatory delta specs or a separate merge at the end ([issue 2348][issue-2348]). How to represent the edits and how to migrate existing projects still have to be proven, and the issue says it is not a deprecation announcement. A [draft pull request][pr-2427] would apply it to new projects; it was not merged when read. The lead maintainer also asked to start work on changes that do not need `tasks.md`, as an option ([issue 2335][issue-2335-start]). Version 2.4.2, which this report describes, still uses delta specs and a task list.

## 3. Answers to the questions

### 3.1 How does it represent a specification and a change, and where do the files live?

A specification is a Markdown file per capability, in `openspec/specs/`. It holds requirements written with SHALL or MUST, each with at least one scenario in WHEN/THEN form. It describes behavior that can be observed, not classes, libraries or steps ([schema][schema-specs]).

A change is a folder in `openspec/changes/`. Its delta specs use four headings: ADDED, MODIFIED, REMOVED and RENAMED. A modified requirement carries its full new text, and a removed one carries a reason and a migration note ([schema][schema-delta]). A change that alters no behavior, such as a refactor, must say so with `skip_specs: true`; otherwise validation fails ([change metadata][metadata]).

The files live in the code repository by default and are meant to be committed. With the beta stores, they live in a separate repository.

### 3.2 Which steps does a change go through, and who approves each one?

| Step | What happens | Who approves |
| --- | --- | --- |
| Explore | The agent investigates and discusses. It writes no code. | Nobody; it is a conversation |
| Propose | The agent writes the proposal, delta specs, design and tasks, then stops | The user, by [asking for the next step in a new request][propose-boundary] |
| Apply | The agent works through `tasks.md` and checks off each task | Nobody; it pauses on doubts, errors or [added scope][apply-scope] |
| Verify (optional) | The agent compares the code with the plan and reports | Nobody; [the report is advisory][verify-advisory] |
| Archive | The agent merges the deltas into the specs and moves the folder | The user [chooses whether to sync][archive-prompt] when there are deltas, and confirms if work is incomplete |

- **The user is the only approver.** No default step has a separate reviewer.
- **Approval is not recorded or enforced.** The command blocks apply only when the required planning files are missing or hold no usable task ([source][apply-source]). Incomplete tasks do not block archiving once the user confirms.
- **Team review is a convention.** The legacy guide suggests one branch and one pull request per change, with the plan read before the code ([legacy team guide][legacy-team]). The [current team guide][teams-skeleton] has only headings so far.

### 3.3 How is it installed and updated, and which AI tools does one installation support?

**Install.** A script installs a standalone program that does not need Node.js. npm (Node.js 22.20.0 or newer), Homebrew, Nix and others are alternatives ([installation][installation]). Then `openspec init` prepares each project.

**One installation, many tools.** `openspec init --tools claude,codex` sets up several tools at once, and `--tools all` sets up all of them ([CLI reference][cli-init]). Skills are written once and tools that read only their own folder get a link to that copy, or a second copy in Windows projects ([where skills go][tools]):

| Scope | Where the skills go |
| --- | --- |
| Machine (default since 2.1) | `~/.agents/skills/`, linked from folders such as `~/.claude/skills/` |
| Project (`--scope project`) | `.agents/skills/`, linked from folders such as `.claude/skills/` |

**Update.** `openspec update` refreshes the skills and offers a newer version of the program. Standalone installs are replaced with `openspec install`, and Homebrew ones with `brew upgrade` ([updating][installation]). `--dry-run` shows what would change. An edit made inside a built-in skill in a project is replaced without a copy being kept ([upgrade guide][upgrade-2]); for global skills the tool asks first ([CLI reference][cli-update]).

**Sources disagree on the number of tools.** The README says "30+", the documentation table names 45, and the [source][tools-source] defines 48 by name, then adds those known to the `skills` package it depends on.

### 3.4 How does a user configure it per project?

Most settings are in `openspec/config.yaml`, which is committed ([project configuration][project-config], [field reference][config-yaml]):

| Setting | What it does |
| --- | --- |
| `context` | Facts and limits given to the agent when it writes any planning file, applies or archives |
| `rules` | Extra rules for one planning file only |
| `operations` | Advice for the apply and archive steps only |
| `lifecycle` | Named actions the agent performs at checkpoints, such as before apply; each one runs automatically or is offered first ([lifecycle actions][lifecycle]) |
| `schema` | Which planning files exist; a project can copy the default and edit it ([schemas][schemas]) |
| `presets` | A setup shared by many projects, fixed to one commit of a Git repository ([presets][presets]) |

The set of installed skills is a choice per machine, not per project ([profiles][profiles]). All these settings are instructions to the agent. The documentation itself recommends CI for checks that must always run ([lifecycle actions][lifecycle-enforcement]).

### 3.5 What would its flow replace, complement or duplicate in the CrossTurn cycle?

| CrossTurn role | Closest part of OpenSpec | Effect |
| --- | --- | --- |
| [`po`](../../core/agents/po.md) | `explore`, `proposal.md` | **Duplicates** the reason and scope of a change. Has no epics, priorities or release cut. |
| [`analyst`](../../core/agents/analyst.md) | Delta specs | **Duplicates** the acceptance criteria. **Complements** them with a specification that outlives the task. |
| [`architect`](../../core/agents/architect.md) and its reviewer | `design.md` | **Duplicates** the options and risks. Has no independent review of the decision. |
| [`dev`](../../core/agents/dev.md) | `apply`, `tasks.md` | **Duplicates** the implementation. The skill does not ask for tests first. **Complements** it with progress kept in a file. |
| Reviewers | Part of `verify` | **Duplicates** a small part: conformance to the plan and to code patterns. Has no security, privacy, database or performance review. |
| [`qa`](../../core/agents/qa.md) | Part of `verify` | **Duplicates** the mapping of scenarios to tests. It [checks whether tests exist][verify-tests]; it is not told to write or run them. |
| Delivery | `archive` | **Complements** it by updating the specification. Commits and pull requests stay outside OpenSpec. |

**It replaces no CrossTurn role.** Running both complete flows on one task would mean two plans and two sources of acceptance criteria. A project that already uses OpenSpec can keep its specs: the `analyst` reads the documentation that the project's instructions point to.

## 4. Adopt, adapt, discard

These are proposals for the owner to accept, change or reject. *Adopt* means take the idea as it is, *adapt* means take it in a different form, and *discard* means leave it out of 1.0. The phases are those listed in [#256](https://github.com/ifdevtecnologia/CrossTurn/issues/256). A story in parentheses is an existing one where the idea could fit.

| # | Phase | Proposal | Idea | Reason | Epic |
| --- | --- | --- | --- | --- | --- |
| 1 | Product | Adapt | Each story says which existing behavior it adds, changes or removes, or states that behavior does not change | Shows the impact early, and makes "no behavior change" a statement instead of a silence | #255 (#259) |
| 2 | Product | Discard | A separate explore mode | The `po` already explores a broad goal and the `analyst` an ambiguous request, both before any code. What we would not have is its open conversation with the user | #255 (#257) |
| 3 | Requirements | Adapt | A lasting specification per area of the product, optional per project. The task branch edits it directly, so the Git diff is the delta | Today the criteria of a finished task are not gathered anywhere as current behavior. Editing in the branch needs no delta file and no merge by headings, and it is the [direction OpenSpec chose][issue-2348] for itself. It has costs, listed below the table | #255 (#256, as a gap); also input for #236 |
| 4 | Requirements | Adapt | Criteria for a changed rule are marked as added, modified or removed; a removal has a reason and a migration note | Makes removals explicit, and they are easy to miss in a plain list. These are labels for the reader, not a format to merge, so OpenSpec's move away from delta specs does not affect them | #255 (#257) |
| 5 | Requirements | Discard | Fixed heading syntax and automatic merge of deltas | Matching by heading is fragile ([issue 2033][issue-2033]), and OpenSpec [intends to leave both out][issue-2348] of its future default | #255 (#257) |
| 6 | Architecture | Discard | A design file per change as the record of a decision | Decision records stay valid after the change and are reviewed independently | #255 (#257) |
| 7 | Architecture | Adopt | Every implementation step [names how to check it][schema-tasks] and includes its own tests and documentation | Prevents a late "tests and docs" step. Our slicing asks for verifiable steps, but not for the check itself | #255 (#257) |
| 8 | Implementation | Adopt | [Stop and ask][apply-scope] when the work outgrows the plan, or when tempted to deliver less than specified | Our `dev` is told to report gaps before writing code, but not during the work | #255 (#257) |
| 9 | Implementation | Adapt | A checklist in a file, so a new session continues at the first open step | `work-session` already writes a plan and a result; checkable steps would complete it. OpenSpec plans to make its own list optional, but [keeps it for people][issue-2335-people] who review the steps or follow progress; a checked list does not prove the behavior works | #255 (#257) |
| 10 | Review | Adopt | For removed behavior, [check that it is really gone][verify-removed], starting from its old description | Our review and QA texts do not mention this case | #255 (#257) |
| 11 | Review | Discard | An optional, advisory check in place of review | Independent review is the core of CrossTurn | #255 (#257) |
| 12 | Tests | Adapt | Test evidence names the commit tested, and is [repeated when criteria, code or environment change][evidence] | #260 asks for a result per criterion, but not for the commit tested | #255 (#260) |
| 13 | Delivery | Discard | A separate archive step after the work is done | With proposal 3 the specification changes in the same pull request; Git and the issue keep the history | #255 (#257) |
| 14 | Setup | Adapt | One copy of the skills per project in `.agents/skills/`, with links for tools that need their own folder | Fewer duplicated files in a team's repository | #276 (#281); also input for #236 |
| 15 | Setup | Adapt | Project settings separated by reach: facts for everyone, rules for one output, advice for one step | Each role would receive only what concerns it | #276 (#283) |
| 16 | Setup | Adopt | Published checksums, and one command that [verifies where a file was built][installation-verify] | Confirms #268, which already asks for checksums, provenance and the commands to verify a release. The only addition is that OpenSpec's install command checks the checksums by itself; it matters only if CrossTurn has its own download script | #266 (#268) |
| 17 | Setup | Adapt | A [guided first task][onboard] in the user's own repository | Complements the synthetic example of #304 | #296 (#304) |
| 18 | Setup | Adapt | Named checkpoints where a project adds its own action | A possible connection point for other tools without changing `core/` | #317 (#318) |
| 19 | Setup | Discard | Custom workflows and shared presets | Projects could remove the review steps, and it adds a configuration language to maintain | #232 (#236) |
| 20 | Setup | Discard | Usage data collected by default | #288 already says that nothing is sent anywhere; this case confirms that choice | #276 (#288) |

*Setup* is not a phase of the cycle; it groups installation, configuration and learning.

**What proposal 3 costs**

- **Conflicts remain.** Two branches that change the same rule can still conflict in Git, and two edits that Git merges cleanly can still contradict each other ([issue 2340][issue-2340]). One OpenSpec user reports that updating the specs in each change's own pull request [did not scale][issue-2033-user], because parallel changes conflicted.
- **It is one more file to keep right.** Each change of behavior also needs a specification edit and its review. A tool can check the structure of the file, but that [does not prove that the code follows it][issue-2340].

**Questions it leaves for #256, whose answers feed #236**

1. Who writes the specification: the `analyst`, who is read-only today, or the `dev`, from the confirmed criteria?
2. Who checks that it still matches the code, and when: the reviewer, the `qa` or both?
3. How does a project with existing code start? OpenSpec's [legacy guide][legacy-existing] says to specify only what the next change touches; the [current guide][existing-skeleton] has only headings.

**Phases OpenSpec does not touch:** design (screens and visual identity), operation, post-production monitoring, and metrics. We found no planning file or skill for them in the default schema or in the 13 skills.

**Epics that receive no idea:** #270 (Harnesses), #290 (CI and quality), #305 (Identity and site) and #312 (Promotion). Section 5 has a note for #305 and #312, and the open questions have a lead for #271, in #270.

## 5. Risks

**License**

- MIT allows reuse, but copied text or code must keep the copyright and license notice ([LICENSE][license]). Rewriting an idea in our own words is simpler than copying its text.
- The [Terms of Use][terms] are separate from MIT and say they do not limit the rights given by it. They forbid users to "access the Services in order to build a similar or competing product or service". "Services" means "our websites, software and services that link to these Terms".
- This study opened these pages of the site: home, the blog index and two posts (Desktop and the contribution policy), FAQ, jobs, the legal index, the terms, the privacy policy and six documentation pages. Outside the documentation, these pages link to the legal index, which links to the terms; we found no legal link in the downloaded documentation pages. The other OpenSpec sources were its GitHub repository and the npm download count.
- Whether this clause applies to CrossTurn or to this study is a legal question that we do not answer. We suggest that further work use only the MIT repository.

**Name and trademark**

- The terms forbid using the marks shown on the site without written consent. The site and the launch material (#305 and #312) should not use the OpenSpec logo, and any comparison should be checked first.
- CrossTurn should not create names that collide in a project that has both: the `openspec/` folder, the `openspec` command, and skills that start with `openspec-` or `opsx`.

**Lock-in, if a project or CrossTurn depended on it**

- **Files: low.** Specs and changes are plain Markdown and stay readable without the tool.
- **Skills: high.** They [require the `openspec` command][propose-boundary], and the command also relies on the third-party [`skills` package][package].
- **Pace of change: high.** Version 2.0 removed the old commands on 2026-11-11. Version 2.1 changed the default install location on 2026-11-17 ([changelog][changelog]).
- **Merge of specs: going to change.** There are two merges today:
  - *By the command.* `openspec archive` applies fixed rules. It is in maintenance mode: bugs are fixed, no features are added, and the maintainers intend to replace it, with a migration path first ([CLI reference][cli-archive]). The late failures and lost scenarios in [issue 2033][issue-2033] are reported for this one.
  - *By the agent.* The [archive skill][archive-merge] has the agent edit the specs. The documentation recommends it when working with an AI tool.

  The future default described in [section 2](#2-how-it-works) needs neither. Our inference is that a project that starts today should be prepared for a migration, which the [draft][pr-2427] makes opt-in.

**Security and privacy**

- Usage data is on by default outside CI: command names, version and an installation ID, kept for 7 years by default ([privacy policy][privacy], [source][telemetry]). The README mentions only command names and version. It can be turned off.
- A shared preset can carry actions that the agent runs without asking, so the documentation tells users to read a preset before linking it ([presets][presets]).

## Open questions

| Question | What was tried | Status |
| --- | --- | --- |
| Is "OpenSpec" a registered trademark? | Searched the repository and the legal pages: they claim marks in general and name none. The [US register][uspto] needs an interactive search, which was not done. | Open; matters only if CrossTurn uses the name in public material |
| How do the maintainers recommend that a team approves a plan today? | The current team and plan review guides are unfinished and not on the site. Only the legacy guide answers. | Partly answered in 3.2 |
| When will direct editing replace delta specs, and how will existing projects migrate? | Read issues 2033, 2339, 2340 and 2348 with their comments, and draft pull request 2427. The direction is decided; we found no date, and the migration is still to be proven. The [draft][pr-2427], not merged, proposes an opt-in switch through interactive `openspec update`, with open changes keeping their current workflow. | Partly answered in section 2. Proposal 3 is the same idea, so its results are worth checking before #236 is decided |
| Does Antigravity read `.agents/skills/` in a project and `~/.gemini/config/skills/` globally, as OpenSpec [documents][tools-antigravity]? | Not checked against Antigravity's own documentation. | Unverified; a lead for #271 |
| Does it behave as documented? | Running it is out of scope for this study. | Unverified |

[site]: https://openspec.dev/
[terms]: https://openspec.dev/legal/terms/
[privacy]: https://openspec.dev/legal/privacy/
[desktop]: https://openspec.dev/blog/openspec-desktop/
[uspto]: https://tmsearch.uspto.gov/
[api-repo]: https://api.github.com/repos/Fission-AI/OpenSpec
[api-commits]: https://api.github.com/repos/Fission-AI/OpenSpec/commits?since=2026-09-28T00:00:00Z&until=2026-12-27T00:00:00Z
[api-contributors]: https://api.github.com/repos/Fission-AI/OpenSpec/contributors?anon=1
[api-npm]: https://api.npmjs.org/downloads/point/2026-11-27:2026-12-26/@fission-ai/openspec
[releases]: https://github.com/Fission-AI/OpenSpec/releases
[issues]: https://github.com/Fission-AI/OpenSpec/issues
[pulls]: https://github.com/Fission-AI/OpenSpec/pulls
[issue-2033]: https://github.com/Fission-AI/OpenSpec/issues/2033
[issue-2033-user]: https://github.com/Fission-AI/OpenSpec/issues/2033#issuecomment-5982722378
[issue-2335-start]: https://github.com/Fission-AI/OpenSpec/issues/2335#issuecomment-7532268427
[issue-2335-people]: https://github.com/Fission-AI/OpenSpec/issues/2335#issuecomment-7532462177
[issue-2340]: https://github.com/Fission-AI/OpenSpec/issues/2340
[issue-2348]: https://github.com/Fission-AI/OpenSpec/issues/2348
[pr-2427]: https://github.com/Fission-AI/OpenSpec/pull/2427
[maintainers]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/MAINTAINERS.md
[license]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/LICENSE
[contributing]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/CONTRIBUTING.md
[changelog]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/CHANGELOG.md
[package]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/package.json#L85
[legacy-readme]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/docs/README.md
[legacy-team]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/docs/team-workflow.md
[legacy-existing]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/docs/existing-projects.md
[existing-skeleton]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/docs-lab/guides/existing-codebases.md
[teams-skeleton]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/docs-lab/guides/teams.md
[evidence]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/docs-lab/guides/review-the-plan.md#keep-a-record-when-checks-are-hard-to-track
[glossary]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/docs-lab/reference/glossary.md
[setup]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/docs-lab/start/setup.md
[quickstart]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/docs-lab/start/quickstart.md
[installation]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/docs-lab/start/installation.md
[installation-verify]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/docs-lab/start/installation.md#verify-a-download
[upgrade-2]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/docs-lab/help/upgrade-to-2.md
[profiles]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/docs-lab/customize/profiles.md
[project-config]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/docs-lab/customize/project-config.md
[lifecycle]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/docs-lab/customize/lifecycle-actions.md
[lifecycle-enforcement]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/docs-lab/customize/lifecycle-actions.md#good-to-know
[schemas]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/docs-lab/customize/schemas.md
[presets]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/docs-lab/customize/presets.md
[stores]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/docs-lab/multi-repo/stores.md
[cli]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/docs-lab/reference/cli.md
[cli-init]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/docs-lab/reference/cli.md#openspec-init
[cli-update]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/docs-lab/reference/cli.md#openspec-update
[cli-archive]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/docs-lab/reference/cli.md#openspec-archive
[onboard]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/docs-lab/reference/skills.md#openspec-onboard
[tools]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/docs-lab/reference/supported-tools.md
[tools-antigravity]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/docs-lab/reference/supported-tools.md#antigravity
[config-yaml]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/docs-lab/reference/configuration/config-yaml.md
[metadata]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/docs-lab/reference/configuration/change-metadata.md#skip_specs
[spec-driven]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/docs-lab/reference/schemas/spec-driven/index.md
[schema-specs]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/schemas/spec-driven/schema.yaml#L50-L162
[schema-delta]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/schemas/spec-driven/schema.yaml#L96-L100
[schema-tasks]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/schemas/spec-driven/schema.yaml#L226-L237
[propose-boundary]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/skills/openspec-propose/SKILL.md?plain=1#L6-L15
[apply-scope]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/skills/openspec-apply-change/SKILL.md?plain=1#L129
[apply-source]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/src/commands/workflow/instructions.ts#L577-L692
[verify-advisory]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/skills/openspec-verify-change/SKILL.md?plain=1#L76
[verify-removed]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/skills/openspec-verify-change/SKILL.md?plain=1#L107
[verify-tests]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/skills/openspec-verify-change/SKILL.md?plain=1#L142
[archive-prompt]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/skills/openspec-archive-change/SKILL.md?plain=1#L112-L146
[archive-merge]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/skills/openspec-archive-change/SKILL.md?plain=1#L168
[tools-source]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/src/core/config.ts#L80-L174
[telemetry]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/src/telemetry/index.ts
