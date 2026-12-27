# GitHub Spec Kit

- **Issue:** #244, epic #242
- **Sources read on:** 2026-12-27, for every link in this report
- **Versions read:** Spec Kit at commit [`571736d`][sk-commit], 19 commits after release v1.5.1; OpenSpec at commit [`4f1cfc7`][os-commit], after release v2.4.2
- **Method:** reading only. Neither tool was installed or run, so nothing here measures the quality of what they produce. The answers to questions 1 to 3 were checked in the code and the templates. Statements about CrossTurn today come from this repository, which supports Claude Code and Codex. Statements about 1.0, which is not built yet, come from the plan in the GitHub issues, read on the same date and cited where they are used. The recommendations are this study's own.

**In short:** Spec Kit turns a feature request into a chain of Markdown files that one coding agent writes and then implements. It is strong where CrossTurn is still being built: installing files into a project safely and serving many tools from one source. None of its core commands performs or requires an independent review, which is CrossTurn's core. The recommendation is to take its installation practices, adapt some of its requirements techniques and not depend on it.

## 1. What it is

| Topic | Finding | Source |
| --- | --- | --- |
| Purpose | A toolkit that gives coding agents structured processes and templates. Spec-Driven Development (SDD) is the core process; bug fixing and idea assessment are optional extensions | [README][sk-readme] |
| Maintainer | "Maintained by GitHub staff and the community". Den Delimarsky and John Lam conceived it; Manfred Riem has led it since January 2026 | [Support][sk-support], [history][sk-history] |
| License | MIT, copyright GitHub, Inc. | [LICENSE][sk-license] |
| Age | First commit on 2025-08-21; 1.0.0 on 2026-08-21 | [History][sk-history] |
| Latest release | v1.5.1, on 2026-12-15; ten releases since 2026-11-17 | [Releases][sk-releases] |
| Activity | 135 commits from 2026-11-27 to 2026-12-27; about 157,000 stars and 14,000 forks | [Commit search][sk-api-commits], [repository data][sk-api] |

## 2. How it works

**Concepts.** The user installs a command-line tool, `specify`, and runs `specify init` once per project. From then on the work happens in the coding agent's chat, through commands such as `/speckit-specify`. Each command reads the files of the previous step and writes the next one. The project's principles live in one file, the *constitution*, which the later steps consult.

**Commands of the core process**, in the [documented order][sk-sdd]:

| Command | Writes | Required |
| --- | --- | --- |
| `constitution` | The project's principles | Once per project |
| `specify` | The specification and a checklist of its quality | Yes |
| `clarify` | Answers to at most five questions, inside the specification | Optional |
| `plan` | The technical plan and its design files | Yes |
| `checklist` | A checklist that tests the requirements, not the code | Optional |
| `tasks` | The ordered task list | Yes |
| `analyze` | Nothing: a read-only report of contradictions and gaps between the files | Optional |
| `implement` | The code, marking each task as done | Yes |
| `converge` | New tasks for whatever the code still lacks, or nothing | Closes the loop |

**Files in the project** ([core commands][sk-core], [`init` code][sk-init], [plan template][sk-plan-template]):

```text
.specify/
├── memory/constitution.md      principles
├── templates/                  templates of the specification, plan, tasks and checklist
├── scripts/<bash|powershell|python>/
├── workflows/speckit/          the automated version of the process
├── integrations/               one manifest per tool, with file checksums
├── integration.json            installed tools and the default one
└── init-options.json
specs/001-feature-name/         one directory per feature
├── spec.md   plan.md   tasks.md
├── research.md   data-model.md   quickstart.md
└── checklists/   contracts/
<tool directory>/               the commands, for example .claude/skills/speckit-plan/SKILL.md
```

**Customization.** [Extensions, presets, workflows and bundles][sk-custom] add commands, replace templates, automate steps and package a setup. Community catalogs list them, and a listing is not an audit.

**Supported AI tools.** 41 named tools, among them Claude Code, Codex and Antigravity, plus a generic option and one with no tool ([list][sk-integrations], [registry][sk-registry]).

## 3. Answers to the questions

### Q1. Which artifacts does it create, and in which order?

| Order | Artifact | Content |
| --- | --- | --- |
| 1 | `constitution.md` | Principles, constraints and governance, with a version and dates. `init` copies the template; the command fills it in |
| 2 | `spec.md` | Prioritized user stories with Given/When/Then scenarios, edge cases, numbered requirements (`FR-001`), measurable success criteria (`SC-001`) and assumptions |
| 3 | `checklists/requirements.md` | Quality check of the specification, created by the same command |
| 4 | `plan.md`, with `research.md`, `data-model.md`, `contracts/` and `quickstart.md` | Technical context, a check against the constitution, decisions with rejected alternatives, data, interfaces and a validation guide |
| 5 | `tasks.md` | Numbered tasks with file paths, grouped by user story, with a mark on the ones that can run in parallel |
| 6 | Code | Then `converge` compares it with files 1, 2, 4 and 5 and appends the missing work to `tasks.md` |

Sources: the templates of the [constitution][sk-t-constitution], [specification][sk-t-spec] and [plan][sk-plan-template], and the commands [`specify`][sk-c-specify], [`plan`][sk-c-plan], [`tasks`][sk-c-tasks] and [`converge`][sk-c-converge].

Three details matter for CrossTurn:

- **Part of the order is enforced by code.** The script behind `tasks` stops when `spec.md` or `plan.md` is missing ([script][sk-setup-tasks]). The quality checks are instructions to the agent.
- **Tests are optional.** The `tasks` command creates test tasks only when the specification or the user asks for them ([source][sk-c-tasks]).
- **What happens to the files after delivery is left to the team.** The documentation describes [four models][sk-persist], from keeping every file to keeping only the constitution. Spec Kit itself does not version its feature files.

### Q2. How does it install, and which AI tools does it support?

1. Install the command-line tool, which needs Python 3.11 or later. The [installation guide][sk-install] recommends `uv` and a pinned release from GitHub; the [PyPI package][sk-pypi] is the other official channel.
2. Run `specify init <project> --integration <tool>`, or `specify init --here` in an existing project. It writes the files of section 2 and needs no network for its own templates, which ship inside the package ([history][sk-history]).
3. Add, change or remove tools with `specify integration install`, `switch`, `upgrade` and `uninstall` ([reference][sk-int-cli]).

The installation is per project, with few exceptions such as Hermes, whose skills go to the user's home. Each tool gets a manifest with the SHA-256 of the files it generates in the project ([code][sk-manifest]). For those files, uninstalling keeps what the user changed, and upgrading stops when it finds a change, unless forced. `specify integration status --json` reports the state for CI.

This protection has exceptions. Uninstalling Hermes [removes every global `speckit-*` skill directory][sk-hermes], even if edited and without `--force`, because the project's manifest does not protect those files. The cleanup of Kimi's legacy skills does not check for edits either ([reference][sk-int-cli]). CrossTurn installs in the user's home, so its protection must cover the files there.

A project can hold several tools, but only one is the default, and extensions and presets follow only that one. Combinations that share a directory need `--force`. This affects the three tools planned for CrossTurn 1.0 (#270): Codex and Antigravity both read `.agents/skills`, and Antigravity is [not declared safe][sk-agy] to install beside others.

### Q3. How does it keep the same commands working across tools?

It keeps one neutral source per command and generates each tool's version at installation:

1. **One template per command**, in [`templates/commands/`][sk-commands], with placeholders for what varies: the script to run, the arguments, the tool's name and references to other commands.
2. **One small class per tool**, which declares the directory, the format, the argument syntax and the file extension. The [Codex class][sk-codex] is an example.
3. **One base class per format**: Markdown commands, TOML commands, YAML recipes and Agent Skills ([design][sk-design]). `process_template` in the [base module][sk-base] replaces the placeholders.
4. **One table of invocation styles**, because the same skill is `/speckit-plan` in Claude Code, `$speckit-plan` in Codex and `/skill:speckit-plan` in Kimi ([code][sk-invocation]).
5. **The logic that must not vary goes to scripts**, kept in Bash, PowerShell and Python versions with equal output.

The limits are stated too. "Adapter support means Spec Kit can construct the invocation, not that every vendor CLI release has been exercised against it" ([reference][sk-int-cli]). A setting that a tool cannot honor, such as the reasoning effort, makes the step fail instead of being ignored ([design][sk-design]).

CrossTurn already follows the same principle, with `core/`, `targets/` and a committed `dist/` ([decision record 0004](../decisions/0004-tool-agnostic-targets.md)). The main difference is when generation happens: CrossTurn generates before the release and reviews the result; Spec Kit generates on the user's machine.

### Q4. Where does it differ from OpenSpec, and what does each do better?

> **Provisional.** Based on OpenSpec's [repository][os-commit] and [site][os-site], read for this comparison only. Review it when the OpenSpec study (#243) is merged.

| Topic | Spec Kit | OpenSpec |
| --- | --- | --- |
| Unit of work | A feature, in `specs/001-name/` | A change, in `openspec/changes/name/` |
| Files | Specification, plan, tasks and design files | [Proposal, specification deltas, design and tasks][os-schema] |
| Lasting description of the system | None by default; the team chooses | `openspec/specs/`, updated when a change is [archived][os-quickstart] |
| Principles | A constitution with version and governance | `context` and `rules` in [`config.yaml`][os-config] |
| Steps by default | Nine commands | [Six workflows and a router][os-profiles]; six more are optional |
| Check of the files | `analyze`, run by the agent | [`openspec validate`][os-cli], run by code, for the structure |
| Check of the code against the plan | `converge`, part of the main flow, adds the missing tasks | [`verify`][os-skills], optional, only reports |
| Work across repositories | Guides for monorepos and for [contracts shared by projects][sk-contracts]; one `.specify/` per project | [Stores][os-stores], a shared planning repository, in beta |
| Installed where | In the project | [Skills on the machine by default][os-setup], or in the project |
| Same commands across tools | Generates one format per tool | [Skills only, one copy][os-tools] in `.agents/skills/`, with links for tools that need them |
| Runtime | Python 3.11 or later | Node.js 22.20 or later, or a [standalone installer][os-readme] |
| Usage data | None found in a search of its code for telemetry or analytics | [Anonymous, on by default][os-readme], can be turned off |

**Spec Kit does better:** requirements quality (clarification, checklists and a consistency report before any code), the final check of the code as part of the main flow, protection of the edited files its manifests track, and control of long processes with approval points.

**OpenSpec does better:** a specification of the current system that stays up to date, existing products (a change describes only what differs), fewer steps, structural validation by code, and a simpler answer to several tools in the same project.

OpenSpec calls Spec Kit "thorough but heavyweight" ([README][os-readme]). That is a competitor's opinion, but the sizes point the same way: the nine command templates of Spec Kit have about 18,200 words, and its own [`lean` preset][sk-lean] replaces five of them with about 500.

### Q5. What would it replace, complement or duplicate in the CrossTurn cycle?

| CrossTurn | Closest part of Spec Kit | Relation |
| --- | --- | --- |
| `po` | User stories with priorities; the optional `assess` extension decides whether an idea is worth building | **Partly duplicates.** The `po` also produces the backlog and the release cut across features |
| `analyst` | `specify`, `clarify`, `checklist` | **Duplicates** the result, numbered and testable criteria. **Complements** it with a list of areas to check and a file in the repository |
| `architect` | `plan` and its design files | **Duplicates** in part. Spec Kit records alternatives in `research.md`; CrossTurn adds an independent review and the owner's decision |
| `architect-reviewer` | The constitution check, made by the author of the plan | **No equivalent** |
| `dev` | `tasks`, `implement` | **Duplicates.** Spec Kit's detailed task list is new; its optional tests are weaker than the `testing` rule. At the end, `implement` tells the agent that wrote the code to [validate that tests pass and coverage meets requirements][sk-c-implement] |
| Reviewers | `analyze` for the files, `converge` for the code | **No equivalent.** Custom checklists wait for a person's approval, but they cover the requirements. No core command performs or requires a review of the code by someone other than its author: `converge` only [recommends going on to review or opening a pull request][sk-c-converge]. The Claude Code adapter [runs no command in a separate context][sk-claude] |
| `qa` | `converge`, `quickstart.md` | **Complements.** `converge` compares the code with the requirements by reading; it does not write acceptance tests or ask to run them |
| `debugger` | The optional [`bug` extension][sk-bug] | **Duplicates** |
| Git, board and delivery | The optional [`git`][sk-git] and [`github`][sk-github] extensions: branches, commits, and issues created from the tasks | **Duplicates** a small part. No equivalent for the board or the pull request flow |

It would **replace** nothing without a loss: the part it covers best, from the request to the plan, is also the part where CrossTurn has the owner's decisions and an independent review. Running both would give each task two sets of requirements and two plans.

One part goes further than CrossTurn, where another AI can take only the Review and Architecture phases ([decision record 0010](../decisions/0010-phase-in-another-ai.md)). A Spec Kit [workflow][sk-steps] calls each step through a tool's command line, can choose the tool and the model per step, pauses for approval and resumes later. The bundled [SDD workflow][sk-workflow] approves the specification and the plan this way, but has no review of the code.

## 4. Adopt, adapt, discard

These are proposals for the owner. The epic is the one each idea would affect.

### Adopt

| Idea | Reason | Epic |
| --- | --- | --- |
| Record the checksum of every installed file, per tool, including those in the user's home; on update and removal, keep what the user changed and say so | Spec Kit does it for the files its manifests track. CrossTurn does part of it for the Codex agents, and keeping edited files in place on update would be a new rule (see below the table) | #276 Distribution and DX |
| A read-only `status` with stable JSON and a documented exit status | Lets CI and other tools check an installation without parsing text. Today's `scripts/status.sh` is the base | #276 Distribution and DX |
| Fail before starting when a tool cannot honor a requested setting | A model or effort ignored in silence makes the assignment of a harness to each role unreliable (#274) | #270 Harnesses |

**Edited files, first row.** Today CrossTurn records checksums only for the Codex agents, which it installs as copies. On removal, it [keeps an edited copy](../../scripts/uninstall.sh) and says so. On update, it [moves the edited copy to a backup and installs the new one](../installation.md#upgrade), while Spec Kit stops the upgrade. Keeping edited files in place on update would therefore be a new rule, for the owner to decide. The 1.0 package will copy files to the home (#280), whether it comes from npm, PyPI or both (#236), so the decision also affects #324, which covers the home and asks only for backups; #281 already asks to keep edited files on update, but only in the project. Spec Kit's gap is a warning: [edited Hermes skills in the user's home are removed][sk-hermes].

### Adapt

| Idea | What changes for CrossTurn | Epic |
| --- | --- | --- |
| One declaration per tool: directories, format, invocation and supported settings | Keep generation before the release and use the declaration as the source of the parity matrix (#273), for the three tools of 1.0 only | #270 Harnesses |
| Several tools in one project | Avoid Spec Kit's limitation: plan one shared copy in `.agents/skills` for Codex and Antigravity (planned, #272), and a link or copy for Claude Code, as OpenSpec does | #276 Distribution and DX, with #232 Foundation and architecture |
| The list of areas that `clarify` scans, such as scope, data, failures, security and terms | Give it to the `analyst` as a reference. Keep CrossTurn's filter for questions instead of a fixed limit of three or five | #255 Content review |
| A quality check of the requirements before the code | A short self-check of the acceptance criteria by the `analyst`, not another file or role | #255 Content review |
| `converge`: "completion claims are not evidence", and gaps classified as missing, partial, contradictory or not requested | Add the classification to `qa`, which already checks every criterion. The gap goes back to the `dev` as a finding | #255 Content review |
| The constitution | No second rules file: `crossturn init` asks for a few principles and writes them to the project's `AGENTS.md`. The `architect` justifies each exception | #276 Distribution and DX (#283), with #255 |
| Specification kept as a file | Decide where confirmed criteria live. Proposal: the issue stays the default, and a file is an option for projects that want it. Compare with OpenSpec's living specification first | #232 Foundation and architecture, with #255 |
| Workflow with approval points, a tool per step and resume | Use it as a reference for running a role on another harness. Do not build a general workflow engine | #270 Harnesses |
| Table with the invocation of each command in each tool, and a clear split between what is typed in the terminal and in the chat | Generate it from the sources, as planned for the other references (#302) | #296 Documentation |

### Discard

| Idea | Reason | Epic |
| --- | --- | --- |
| Spec Kit as a dependency, or its files as CrossTurn's format | Outside the scope of the studies (#242), and it would duplicate the `analyst`, the `architect` and the `dev` | #232 Foundation and architecture |
| The full sequence of commands and files for every task | Too heavy for small changes; the `lean` preset shows the same concern. It goes against the smaller context (#262) and the fast mode (#263) planned for 1.0 | #255 Content review |
| `converge` or `analyze` in place of the reviewers or `qa` | Neither requires a reviewer separate from the author | #255 Content review |
| Optional tests | Conflicts with the `testing` rule | #255 Content review |
| Extensions, presets, bundles and community catalogs | A platform to maintain and third-party code to trust, with no request for it. Project instructions already customize CrossTurn | #276 Distribution and DX, #266 Security |
| Hooks that the agent must read and run by itself | The instructions are repeated in all nine commands, use context and depend on the model obeying. Prefer the harness's own hooks. Spec Kit has those too: its [runtime events][sk-events] run scripts directly, without asking the agent ([history][sk-history]), and are a reference for #270 | #270 Harnesses |
| Scripts in three languages | 1.0 will support Windows through WSL (#232), so PowerShell versions add work without a user | #232 Foundation and architecture |
| Support for dozens of tools | 1.0 plans the same level on three (#270). Spec Kit itself does not claim to have tested every tool | #270 Harnesses |

No idea was found for #290 CI and quality, #305 Identity and site, #312 Promotion or #317 Integrations.

## 5. Risks

| Risk | Assessment | What to do |
| --- | --- | --- |
| License | Low. MIT allows use and modification, and requires the copyright and license notice in copies or substantial portions | Rewrite ideas in our own words. If a template or code is copied, keep the notice |
| Names and trademarks | Low for the CrossTurn name; no overlap found in commands or files. GitHub's [brand page][gh-brand] says its name must not suggest that GitHub makes or endorses another project, and that its trademarks, logos and artwork must not be used without prior written permission | Name it "GitHub Spec Kit" only to refer to it. That plain reference needs no permission in this study's reading, which is not legal advice. Do not use its logo, `speckit` or `specify` in our names |
| Lock-in, if adopted | Medium. The files are plain Markdown and easy to keep, but commands, scripts, manifests and extensions depend on the `specify` tool and on Python | Do not depend on it |
| Fast change | Medium. Ten releases in the four weeks before 2026-12-15. The [upgrade guide][sk-upgrade] promises compatibility within a major version, while the [history][sk-history] reports that 1.0.0 is "now just a number" | Treat this report as a picture of one commit |
| Third-party code | High if community components are used: catalog entries are [not audited][sk-custom] | Keep them out of CrossTurn |
| Use in the same project | A user may have both. Skill names do not collide, but two processes would give the agent competing instructions | Mention it in the documentation if users ask |

## Open questions

| Question | What was tried |
| --- | --- |
| Do Spec Kit's steps produce better software, or cost less, than working without them or with OpenSpec? | Searched the documentation and `spec-driven.md` for benchmarks and evaluations; found no measurement. Answering needs a trial, which this study excludes |
| Does each of the 41 tools give equivalent results? | Read the integration pages, the design and the CLI reference. They describe how each tool is called, and say not every CLI release was exercised |
| Does GitHub claim "Spec Kit" as a trademark? | Searched the repository's Markdown files for "trademark" (no result) and read GitHub's [brand page][gh-brand], whose list of marks does not name it. Trademark registers were not searched, and this is not legal advice |
| Is the comparison with OpenSpec complete? | Read the parts of its current documentation needed for Q4. Some pages there are still drafts, such as the concepts page. #243 should confirm it |

[sk-commit]: https://github.com/github/spec-kit/tree/571736d35db0f0611f2faf90bc0703f2eb632670
[sk-readme]: https://github.com/github/spec-kit/blob/571736d35db0f0611f2faf90bc0703f2eb632670/README.md
[sk-support]: https://github.com/github/spec-kit/blob/571736d35db0f0611f2faf90bc0703f2eb632670/SUPPORT.md
[sk-history]: https://github.com/github/spec-kit/blob/571736d35db0f0611f2faf90bc0703f2eb632670/docs/overview/history.md
[sk-license]: https://github.com/github/spec-kit/blob/571736d35db0f0611f2faf90bc0703f2eb632670/LICENSE
[sk-releases]: https://github.com/github/spec-kit/releases
[sk-api]: https://api.github.com/repos/github/spec-kit
[sk-api-commits]: https://api.github.com/search/commits?q=repo:github/spec-kit+committer-date:2026-11-27..2026-12-27&per_page=1
[sk-sdd]: https://github.com/github/spec-kit/blob/571736d35db0f0611f2faf90bc0703f2eb632670/docs/reference/agentic-sdd.md
[sk-core]: https://github.com/github/spec-kit/blob/571736d35db0f0611f2faf90bc0703f2eb632670/docs/overview/core.md
[sk-init]: https://github.com/github/spec-kit/blob/571736d35db0f0611f2faf90bc0703f2eb632670/src/specify_cli/command_init.py
[sk-custom]: https://github.com/github/spec-kit/blob/571736d35db0f0611f2faf90bc0703f2eb632670/docs/how-to/customization.md
[sk-integrations]: https://github.com/github/spec-kit/blob/571736d35db0f0611f2faf90bc0703f2eb632670/docs/integrations/index.md
[sk-registry]: https://github.com/github/spec-kit/blob/571736d35db0f0611f2faf90bc0703f2eb632670/src/specify_cli/integrations/__init__.py
[sk-t-constitution]: https://github.com/github/spec-kit/blob/571736d35db0f0611f2faf90bc0703f2eb632670/templates/constitution-template.md
[sk-t-spec]: https://github.com/github/spec-kit/blob/571736d35db0f0611f2faf90bc0703f2eb632670/templates/spec-template.md
[sk-plan-template]: https://github.com/github/spec-kit/blob/571736d35db0f0611f2faf90bc0703f2eb632670/templates/plan-template.md
[sk-commands]: https://github.com/github/spec-kit/tree/571736d35db0f0611f2faf90bc0703f2eb632670/templates/commands
[sk-c-specify]: https://github.com/github/spec-kit/blob/571736d35db0f0611f2faf90bc0703f2eb632670/templates/commands/specify.md
[sk-c-plan]: https://github.com/github/spec-kit/blob/571736d35db0f0611f2faf90bc0703f2eb632670/templates/commands/plan.md
[sk-c-tasks]: https://github.com/github/spec-kit/blob/571736d35db0f0611f2faf90bc0703f2eb632670/templates/commands/tasks.md
[sk-c-implement]: https://github.com/github/spec-kit/blob/571736d35db0f0611f2faf90bc0703f2eb632670/templates/commands/implement.md?plain=1#L171-L175
[sk-c-converge]: https://github.com/github/spec-kit/blob/571736d35db0f0611f2faf90bc0703f2eb632670/templates/commands/converge.md
[sk-setup-tasks]: https://github.com/github/spec-kit/blob/571736d35db0f0611f2faf90bc0703f2eb632670/scripts/bash/setup-tasks.sh
[sk-persist]: https://github.com/github/spec-kit/blob/571736d35db0f0611f2faf90bc0703f2eb632670/docs/how-to/persisting-specs.md
[sk-install]: https://github.com/github/spec-kit/blob/571736d35db0f0611f2faf90bc0703f2eb632670/docs/installation.md
[sk-pypi]: https://pypi.org/project/specify-cli/
[sk-int-cli]: https://github.com/github/spec-kit/blob/571736d35db0f0611f2faf90bc0703f2eb632670/docs/integrations/cli.md
[sk-events]: https://github.com/github/spec-kit/blob/571736d35db0f0611f2faf90bc0703f2eb632670/docs/integrations/cli.md#runtime-events
[sk-hermes]: https://github.com/github/spec-kit/blob/571736d35db0f0611f2faf90bc0703f2eb632670/docs/integrations/hermes.md#global-ownership-and-removal
[sk-manifest]: https://github.com/github/spec-kit/blob/571736d35db0f0611f2faf90bc0703f2eb632670/src/specify_cli/integrations/manifest.py
[sk-agy]: https://github.com/github/spec-kit/blob/571736d35db0f0611f2faf90bc0703f2eb632670/docs/integrations/agy.md
[sk-codex]: https://github.com/github/spec-kit/blob/571736d35db0f0611f2faf90bc0703f2eb632670/src/specify_cli/integrations/codex/__init__.py
[sk-claude]: https://github.com/github/spec-kit/blob/571736d35db0f0611f2faf90bc0703f2eb632670/src/specify_cli/integrations/claude/__init__.py#L36-L47
[sk-design]: https://github.com/github/spec-kit/blob/571736d35db0f0611f2faf90bc0703f2eb632670/design/integration.md
[sk-base]: https://github.com/github/spec-kit/blob/571736d35db0f0611f2faf90bc0703f2eb632670/src/specify_cli/integrations/base.py#L1205
[sk-invocation]: https://github.com/github/spec-kit/blob/571736d35db0f0611f2faf90bc0703f2eb632670/src/specify_cli/_invocation_style.py
[sk-lean]: https://github.com/github/spec-kit/tree/571736d35db0f0611f2faf90bc0703f2eb632670/presets/lean
[sk-bug]: https://github.com/github/spec-kit/blob/571736d35db0f0611f2faf90bc0703f2eb632670/extensions/bug/README.md
[sk-git]: https://github.com/github/spec-kit/blob/571736d35db0f0611f2faf90bc0703f2eb632670/extensions/git/extension.yml
[sk-github]: https://github.com/github/spec-kit/blob/571736d35db0f0611f2faf90bc0703f2eb632670/extensions/github/extension.yml
[sk-steps]: https://github.com/github/spec-kit/blob/571736d35db0f0611f2faf90bc0703f2eb632670/docs/workflow-steps/types.md
[sk-workflow]: https://github.com/github/spec-kit/blob/571736d35db0f0611f2faf90bc0703f2eb632670/workflows/speckit/workflow.yml
[sk-contracts]: https://github.com/github/spec-kit/blob/571736d35db0f0611f2faf90bc0703f2eb632670/docs/how-to/contract-driven-development.md
[sk-upgrade]: https://github.com/github/spec-kit/blob/571736d35db0f0611f2faf90bc0703f2eb632670/docs/upgrade.md
[gh-brand]: https://brand.github.com/foundations/logo
[os-commit]: https://github.com/Fission-AI/OpenSpec/tree/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17
[os-site]: https://openspec.dev/
[os-readme]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/README.md
[os-schema]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/schemas/spec-driven/schema.yaml
[os-quickstart]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/docs-lab/start/quickstart.md
[os-config]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/docs-lab/customize/overview.md
[os-profiles]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/docs-lab/customize/profiles.md
[os-cli]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/docs-lab/reference/cli.md
[os-skills]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/docs-lab/reference/skills.md
[os-stores]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/docs-lab/multi-repo/stores.md
[os-setup]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/docs-lab/start/setup.md
[os-tools]: https://github.com/Fission-AI/OpenSpec/blob/4f1cfc7be541eb04ecb11f4356d2642bdf6c9d17/docs-lab/reference/supported-tools.md
