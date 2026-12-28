# Study: BMAD-METHOD

- **Issue:** [#245](https://github.com/ifdevtecnologia/CrossTurn/issues/245), epic [#242](https://github.com/ifdevtecnologia/CrossTurn/issues/242)
- **Version studied:** 7.3.0, repository commit `2047f07` (2026-12-22)
- **Sources read on:** 2026-12-28, for every link in this report
- **Method:** official documentation, source code and GitHub data. BMAD-METHOD was not installed or run, so behavior described here is what the sources say, not what we observed.

**In short.** BMAD-METHOD is a set of named agents that cover the work from the first idea to the finished code. The user calls the planning agents one by one; the build of a whole epic can run on its own. It overlaps most of the CrossTurn cycle, but it has no separate QA agent. The main decision for the owner is proposal 1 in [section 4](#4-adopt-adapt-discard): a learning step after an epic, which turns repeated mistakes into checks or rules. CrossTurn has no such step. The other proposals to take are smaller: three make our review stricter (2 to 4), three keep instructions small and skills well triggered (7 to 9), and four are about test evidence, small doubts, plugins and the result of a role (5, 6, 10 and 11).

## 1. What it is

BMAD-METHOD describes itself as "Agile Ai Driven Development", a way to "turn an idea or change request into working software without giving up the thinking" ([README][readme]). It is a set of skills, with Python scripts, that an AI coding tool follows. This report calls it BMAD.

| Fact | Value | Source | Read |
| --- | --- | --- | --- |
| Maintainer | BMad Code, with open source contributors; the copyright belongs to BMad Code, LLC | [README][readme-support], [LICENSE][license] | 2026-12-28 |
| License | MIT, with a trademark notice added at the end. GitHub reports it as "Other" | [LICENSE][license], [GitHub API][api-license] | 2026-12-28 |
| Created | 2025-04-13 | [GitHub API][api-repo] | 2026-12-28 |
| Popularity | 57,457 stars, 6,298 forks | [GitHub API][api-repo] | 2026-12-28 |
| Downloads | 136,085 on npm from 2026-11-28 to 2026-12-27 (downloads, not users; npm is only one way to install) | [npm API][api-npm] | 2026-12-28 |
| Releases | 7.0.0 on 2026-11-29, then five more up to 7.3.0 on 2026-12-23 (UTC) | [Releases][releases] | 2026-12-28 |
| Commits | 306 on `main` from 2026-09-29 to 2026-12-28, counted over all result pages | [GitHub API][api-commits] | 2026-12-28 |
| Contributors | 170, anonymous ones included; the top two have 1,274 and 732 commits | [GitHub API][api-contributors] | 2026-12-28 |
| Open work | 12 issues, 10 pull requests | [Issues][issues], [pull requests][pulls] | 2026-12-28 |

Work happens on the `dev` branch, and `main` receives only releases ([CONTRIBUTING.md][contributing]). Version 7 is a "ground-up rebuild". Version 6.12 still gets bug fixes on its own branch ([changelog][changelog-v7]). Articles about BMAD written before December 2026 probably describe version 6 (our inference from the dates).

## 2. How it works

**Concepts** ([key terms][key-terms])

- **Skill:** a named command that does one job inside the AI tool.
- **Agent:** a skill with a persona, such as Mary the analyst, that covers one role.
- **Module:** a group of skills installed together. `core-tools` is always needed and `method` holds the development cycle. The others are optional.
- **Ticket tree:** the plan, kept as files at up to four levels: program, initiative, epic and story. [The ticket is the specification][ticket-spec] at its level.

**Flow.** Four activities: clarify, plan, build and verify, learn and adjust. [They are not a sequence][activities]: a small fix starts at build, and a rough idea starts at clarify.

**Files it creates in a project** ([ticket tree][ticket-tree], [configuration][config-layers])

```text
_bmad/                                settings and scripts, written by the setup
└── custom/                           changes made by the team or by one person
_bmad-output/
└── initiative-<slug>/
    ├── initiative-<slug>.md          the specification of the initiative
    ├── prd-…/  ux-system-…/  arch-spine-…/
    └── tickets/epic-<slug>/
        ├── epic-<slug>.md            the specification of the epic
        ├── epic-<slug>-retrospective.md
        └── tickets/
            ├── story-<slug>.md
            └── story-<slug>-result.md   status, evidence and review
```

**Commands.** In the terminal, `npx bmad-method` has `install`, `update` and `status` ([installer][installer-commands]). In the chat, `/bmad setup` finishes the installation. After that the user calls an agent, for example `/bmad-agent-dev`, or asks `/bmad` what to do next.

**Supported AI tools.** Any tool that supports skills; see [section 3.4](#34-which-ai-tools-does-it-support).

## 3. Answers to the questions

### 3.1 Which roles does it define, and how do they compare with the twelve CrossTurn roles?

The `method` module has [six agents][method-agents], and `core-tools` adds one, the BMad Agent, which guides the user. Optional modules add [more][optional-agents].

**The main difference is who runs them.** To clarify and plan, the user calls each BMAD agent, a persona in the user's own chat. To build, there are also [two orchestrators][loops]:

- **`ORCHESTRATE`, a mode of Amelia.** She edits no code herself. She [starts fresh workers][orchestrate], in parallel when the stories allow it, merges their work and has the result reviewed.
- **BMad Loop, a separate program.** It is not an AI model: it takes the next story, starts a new session for it and reads the result file. We read only what the BMAD documentation says about it.

Our main agent also starts fresh workers and does not edit, but its scope is different. It takes one task through different roles, from requirements to the pull request. BMAD's orchestrators take the ready stories of an epic through build and review, always with the developer agent, and Amelia never pushes.

| CrossTurn role | Closest BMAD agent | Comparison |
| --- | --- | --- |
| [`po`](../../core/agents/po.md) | Sofia, product owner; John, product manager | BMAD splits it in two: John writes the product requirements and [limits the first version][john-scope], Sofia turns them into tickets and keeps them up to date |
| [`analyst`](../../core/agents/analyst.md) | Sofia; Mary, business analyst | Not the same job despite the name. Mary does research and business cases. The numbered, testable requirements come from Sofia |
| [`metrics-analyst`](../../core/agents/metrics-analyst.md) | None of its own | The requirements document of an epic has a [section for instrumentation][instrumentation] |
| [`architect`](../../core/agents/architect.md) | Winston, architect | Similar. Winston also covers migrations, security review and incident analysis |
| [`ux`](../../core/agents/ux.md) | Sally, UX designer | Similar: flows, screens and interactive mockups |
| [`designer`](../../core/agents/designer.md) | Sally | BMAD joins both roles; the brand is one of her documents |
| [`ux-reviewer`](../../core/agents/ux-reviewer.md) | Sally | She audits interfaces herself. Her documents can get a fresh reader, as described below |
| [`dev`](../../core/agents/dev.md) | Amelia, developer | Amelia is much broader: she builds, debugs, refactors, writes end-to-end tests, starts the review and runs the retrospective |
| [`debugger`](../../core/agents/debugger.md) | Amelia, in one of her workflows | BMAD joins it with the developer |
| [`qa`](../../core/agents/qa.md) | None in `method` | The QA agent was [retired in version 7][retired-agents]: Amelia "builds and tests". An optional module, [TEA][tea], adds a test architect |
| [`devops`](../../core/agents/devops.md) | None of its own | Winston covers part of it: [migrations, rollback and readiness for launch][winston-launch] |
| [`tech-writer`](../../core/agents/tech-writer.md) | None | Also [retired in version 7][retired-agents] |

CrossTurn also generates two reviewers from the pairs above, `dev-reviewer` and `architect-reviewer`:

- **Code review.** BMAD has it as a skill, not as an agent. At its default level it uses [fresh reviewers][review-levels], but Amelia starts them and then fixes what they find.
- **Architecture review.** It depends on the depth chosen for the document. A quick document is checked by its author, and a thorough one gets [separate reviewers][doc-review], one of them a fresh reader. For organizations, BMAD also suggests a [human sign-off][sign-offs].

**BMAD agents with no counterpart here:** the BMad Agent (guide, setup and updates), Smithy (builds skills), Nadia (startup advice), Clio (creative writing) and, in part, Mary (market research).

**What this says about our own plan.** #255 already decided to retire `metrics-analyst`, `debugger`, `devops` and `tech-writer` as agents and keep their knowledge in skills. BMAD made a similar move: it also has no separate debugger or technical writer. The two differ on QA, which the owner decided always runs.

### 3.2 How does work pass from one role to the next, and what is written down at each step?

Work passes through files, not through the conversation. Each session [reads the ticket first and trusts it][ticket-spec].

| Step | Who | What is written | Who decides to go on |
| --- | --- | --- | --- |
| Clarify | Mary | A brief, a business case or a mock press release | The user |
| Requirements | John | A product requirements document (PRD) | The user |
| Tickets | Sofia | Initiative, epic and story files with numbered requirements | The user approves the list of stories |
| Design and architecture | Sally, Winston | Design files, architecture documents and decision records, linked from the ticket | The user |
| Build and review | Amelia, with fresh reviewers | Code and tests; then checks, review and fixes; last, the [result file][result-file], with the evidence and the review, and a local commit | Amelia checks each finding against the code. The build stops at `built` |
| Done | The user | The status of the ticket | [Only a person][done-person], or an automation that a person directed |
| Learn | Amelia | A [retrospective][retro] with ranked improvements and, for an epic, a verdict | The user approves each edit |

- **It can run unattended.** With [`auto`][loops], Amelia builds one story without questions and ends as `built` or `blocked`. Stories marked for a person are skipped by the orchestrators.
- **The result file is the evidence.** It has one row per requirement: where it is implemented, which test or command ran and what was observed. What did not run is marked [`NOT VERIFIED`][result-table].
- **The reviewer reads the code first.** It reads the difference [before the specification][cold-pass], so the author's intent does not frame its reading. It reads changed rules in their earlier version, and ends with [the list of files it checked][checked-list].
- **Large organizations** get [five sign-off points][sign-offs], from the product concept to the retrospective. They are a recommendation about where people decide; we did not look for anything that enforces them.
- **Finished tickets are not updated.** They stay as [a historical record][history].

### 3.3 How is it installed, configured and extended by a user?

**Install.** There are three routes. All of them use `uv`, a Python tool, for the setup and the scripts:

| Route | Also needs | How it works |
| --- | --- | --- |
| [Installer][install-main] (recommended) | Node.js 22 or newer, npm, Git | `npx bmad-method` asks for the modules and the AI tools, or runs without questions. [Without `uv`][installer-needs] it warns and still installs the skills |
| [Skills command][install-main] | Node.js, npm, Git | `npx skills add …`, a third-party program. The installer is [a thin layer over it][installer-what] and copies no files itself |
| [Plugins][install-plugins] | No Node.js | From a separate repository that is [generated from the main one][plugins-repo] |

Every route then needs [`/bmad setup`][install-setup] in the chat, in each project.

**Update and remove.** `/bmad setup` in the chat updates the skills and the project. After an update from the terminal or from a plugin manager, [it must run again][install-update]. The installer [has no uninstall command][installer-remove]; the BMad Agent removes a module after [showing what it would delete][remove-preview].

**Configure.** Settings are TOML files in [four layers][config-layers]. From weakest to strongest: module defaults, project setup, team changes and personal changes. Git ignores the personal ones. Changes to one skill go in a file of their own, so [an update does not overwrite them][config-safe]. Each change is for [the team or for one person][customize-scope].

**Extend.** A user can add review checks, document templates or whole modules. Smithy, the agent of the Toolsmith module, helps to write them.

**A weak point.** On 2026-12-23 a user reported that agents could no longer run the documented `npx skills add` commands, because the skills program had started to refuse skills that a scanner rates as critical ([issue 3481][issue-3481]). BMAD's own installer still worked, and the reporter closed the issue. So, according to the report, a rule that is not BMAD's broke BMAD's documented commands.

### 3.4 Which AI tools does it support?

The documentation asks only for "an AI coding tool that supports skills" ([prerequisites][install-pre]). In practice:

- **Installer:** its [list][installer-agents] has 78 entries, 77 named tools and one universal option. Claude Code, Codex and Antigravity are there. The list is copied from the skills program, so it shows where files can be written, not what BMAD was tested with.
- **Plugins:** Claude Code, Codex, GitHub Copilot CLI, Qwen Code, Cursor and Antigravity ([plugins repository][plugins-repo]).

**Without subagents, the review changes.** The default review then prepares prompts for the user to run in separate chats, and an unattended run [stops and reports it][review-no-subagents].

**Sources disagree on Antigravity.** The [documentation][skill-folders] says its project folder is `.agent/skills/`; the [installer's list][installer-agents] says `.agents/skills`. We did not test either.

### 3.5 How does it keep the always-loaded context small?

**It installs no global instruction file.** What a tool always sees is the name and description of each skill. The rest is read when a skill runs.

| Always loaded | Bytes | Tokens (bytes ÷ 4) |
| --- | --- | --- |
| BMAD, `core-tools` and `method`: names and descriptions of 25 skills | 9,554 | about 2,389 |
| CrossTurn on Claude Code: instructions and rules | 44,818 | about 11,205 |
| CrossTurn on Codex: instructions and rules | 45,199 | about 11,300 |
| CrossTurn: names and descriptions of the 9 listed skills | 4,294 | about 1,074 |

The CrossTurn figures come from `python3 scripts/context_budget.py` at commit `7ccad76`. The BMAD figure comes from this command, run in its repository at the commit studied, with PyYAML installed:

```bash
python3 -I -c "
import glob, yaml
files = glob.glob('skills/core-tools/*/SKILL.md') + glob.glob('skills/method/*/SKILL.md')
metas = [next(yaml.safe_load_all(open(f).read().split('\n---')[0])) for f in files]
print(len(files), sum(len((m['name'] + m['description']).encode()) for m in metas))"
```

**The comparison is not like for like.** Our text carries the order of the roles and the testing, Git and safety rules. BMAD leaves the order of planning to the user, keeps the order of the build inside Amelia's skill, and leaves the project rules to the project's `AGENTS.md`, whose size is not in the table. Its skills also have a cost when they run.

How BMAD keeps text small:

- **One skill per agent.** Each capability is in a [reference file read only when needed][skill-load].
- **Descriptions are treated as a cost.** They say [when to use the skill, not how it works][skill-description], with a limit of 1,024 characters.
- **Trigger tests.** Sample requests check that [the right skill loads][trigger-evals], also with all skills installed together.
- **A lean `AGENTS.md`.** One skill keeps it at [about 60 to 120 lines][context-size]. Each line must pass a test: [would removing it change what an agent does?][line-test]
- **Pointers with a visible trigger.** What an agent must always follow stays in the file. A pointer to another file names [a folder, a file type or a task][pointer-trigger], because agents often skip reading that they have to decide on.

BMAD states that long instruction files make agents follow rules less well, but [that page][bloat] cites no measurement.

## 4. Adopt, adapt, discard

These are proposals for the owner to accept, change or reject. *Adopt* means take the idea as it is, *adapt* means take it in a different form, and *discard* means leave it out of 1.0. The phases are those listed in [#256](https://github.com/ifdevtecnologia/CrossTurn/issues/256), plus groups for what is outside the cycle: learning, context, setup and integrations. A story in parentheses is an existing one where the idea could fit.

| # | Phase | Proposal | Idea | Reason | Epic |
| --- | --- | --- | --- | --- | --- |
| 1 | Learning | Adapt | After an epic, look for mistakes that repeated and propose, in this order: [an automated check, a rule, or removing text][retro]. Each proposal cites its evidence, and the user approves each edit | We found no step in CrossTurn that learns from past findings, and #256 does not list one. The evidence comments of #260 would be part of its source; what they lack is explained below the table | #255 (#256, as a gap; #260) |
| 2 | Review | Adopt | The reviewer [reads the difference before the criteria][cold-pass] | Ours works without the author's history, but the objective and criteria are in its prompt, so it reads them first. The [reviewer's text](../../core/reviewers/review.md) and the hand-off must both change: the prompt gives a reference to the criteria, to open after the first pass. The brief for a second AI needs the same change | #255 (#257) |
| 3 | Review | Adopt | When a change edits a rule, the reviewer applies [the version before the change][cold-pass] | Otherwise a change could relax the rule it is judged by. Our review text does not cover this | #255 (#257) |
| 4 | Review | Adopt | The reviewer [lists the files and callers it checked][checked-list]; a missing part makes the review [incomplete, not clean][review-incomplete] | Today a review without findings lists its limitations, but not what it read | #255 (#257) |
| 5 | Tests | Adapt | The evidence comment shows a criterion that could not be checked as [not verified][result-table], with the reason | We already have this state: the [`testing` rule](../../core/rules/testing.md) and the [`qa`](../../core/agents/qa.md) say that a blocked check is not a pass. But #260 asks only for pass or fail per criterion, so the comment would lose it | #255 (#260) |
| 6 | Implementation | Adapt | For a small, reversible doubt, the `dev` decides and records [the decision, the reason and the cost if wrong][ruling] | Keeps the work moving and makes the choice visible to the reviewer. Large doubts still stop the work | #255 (#257) |
| 7 | Context | Adopt | Two tests when moving text out of the always-loaded files: [does the line change behavior][line-test], and does the pointer left behind have [a visible trigger][pointer-trigger] | #262 sets a size limit and names Git parts that move or stay, but gives no general test for the other lines, or for how a moved text is found again | #255 (#262) |
| 8 | Context | Adapt | [Sample requests][trigger-evals] that check whether each listed skill loads when it should. Run by hand when a description changes, not in CI | #264 asks for a trigger in the description of each stack skill, but not for a test of it. Each run calls a model, so it costs money and can vary | #255 (#264) |
| 9 | Setup | Adapt | `init` writes into the project file only [what the code does not already show][left-out], such as commands with a catch and team policies | Keeps the project file small from the first day | #276 (#283) |
| 10 | Setup | Adapt | A [plugin][install-plugins] plus a [setup step in the chat][install-setup], as a second channel next to the main package | Not a new idea: it is option C of our [decision record 0005](../decisions/0005-plugin-and-setup.md), proposed and deferred, where the setup writes the global instructions and rules that a plugin cannot deliver. BMAD is a published example of the same shape, although its setup writes project files. Useful for question 3 of #277 | #276 (#277) |
| 11 | Integrations | Adapt | The `dev` also ends with [a small fixed block][machine-summary]: result, status, changed files, reason if blocked, and risks not verified | Reviews, architecture and criteria checks run by another AI [already return one JSON result](../../core/skills/second-ai/references/phase-runs.md). New here are the `dev`, the changed files and the risks. With it, a plain program could run tasks one after another, as BMad Loop does | #317 (#318) |
| 12 | Tests | Discard | Joining QA with the developer | In BMAD the agent that builds also writes the proof. Our `qa` is independent, and #255 decided that it always runs | #255 (#257) |
| 13 | Review | Discard | A review level [`none`][review-levels] | Independent review is the core of CrossTurn; the fast mode of #263 keeps one reviewer | #255 (#263) |
| 14 | Product | Discard | Personas with names, and a guide agent that tells the user whom to call | Our main agent already runs the roles in order from the start, so nobody has to choose. Names would add text to load and to learn | #255 (#257) |
| 15 | Requirements | Discard | The plan and its status as files in the repository | CrossTurn keeps them in issues and on the board. Two places could disagree | #255 (#259) |
| 16 | Setup | Discard | Building skills on the user's machine from templates at each run | Needs `uv`, and an open report says it [fails without network][issue-3114]. Our files are generated before release | #232 (#236) |
| 17 | Setup | Discard | An installer that depends on the third-party skills program | It installs only skills, and we also have instructions, rules and agents. [Issue 3481][issue-3481] shows its rules can change under a product | #276 (#280) |

**What proposal 1 costs**

- **More text and one more run per epic.** It should be a skill that loads only when called, not a new role or an always-loaded rule.
- **It can make the rules grow.** BMAD's order is the protection: a check comes before a rule, and removing text counts as an improvement.
- **It needs more evidence than #260 plans.** Those comments record the bugs found in testing, but only the time spent by reviewers, and no cause. #261 removes the old record format, where review findings are kept today. So the comment would also need each accepted review finding, with its cause in one line and no text copied from the code. BMAD also reads session logs on the machine; we suggest leaving that out, because #261 removes our reading of transcripts.

**Questions it leaves for the owner**

1. When does it run: after each epic, before each release, or only when asked?
2. Where do the improvements go: only to the project's own files, or also to CrossTurn as proposed issues?

**Compared with the [OpenSpec study](https://github.com/ifdevtecnologia/CrossTurn/issues/243).** On 2026-12-28 the owner accepted its proposal 3, a lasting specification that is optional per project and edited in the task branch. The other 19 are not decided yet.

- **Input for proposal 3, to detail in #256.** BMAD has no lasting specification per area, and its finished tickets are frozen. Its page on project context suggests what ours should hold. Agents [read code better than a description of it][code-first], which goes out of date; but intent, policy, rejected options and traps that are not obvious cannot be recovered from the code. Our inference: the specification should record the required behavior and the reasons behind it, such as those four, and not how the code is built.
- **In favor of 8 and 12.** Proposal 6 here is the small-doubt side of "stop and ask". BMAD's result file records the commit before the work; OpenSpec's idea is to record the commit tested. The second is more useful as evidence.
- **Close to 18.** Named checkpoints and proposal 11 are both connection points for other tools. #318 could look at them together.

**Confirms what is already planned:** separate personal and team settings (#284), a preview before removing (#324) and no usage data (#288). There is also a warning for the language setting of #284: BMAD removed its own in version 7, users then found [plans and fixed texts in English][issue-3397], and the maintainers said on 2026-12-24 that they will bring it back.

**Phases with no idea to take:** architecture, design, delivery, operation, post-production monitoring and metrics. **Epics that receive no idea:** #266 (Security), #270 (Harnesses), #290 (CI and quality), #296 (Documentation), #305 (Identity and site) and #312 (Promotion). Section 5 has a trademark warning for #305 and #312, and the open questions have a lead for #271, in #270.

## 5. Risks

**License**

- MIT allows reuse, but copied text or code must keep the copyright and license notice ([LICENSE][license]). Rewriting an idea in our own words is simpler.

**Name and trademark**

- BMad Code, LLC claims "BMad", "BMad Method", "BMad Core", "BMad Code", the logo and a slogan as trademarks, in any spelling. They are [not covered by the MIT license][trademark].
- Its guidelines [allow][trademark-use] a truthful statement of compatibility, and give "An alternative implementation inspired by BMad" as a permitted example. They forbid the marks in [marketing, domain names and product identity][trademark-commercial]. Any comparison on the site or in the launch material (#305 and #312) should be checked first.
- CrossTurn should not create names that collide in a project that has both: the `_bmad/` and `_bmad-output/` folders, and skills that start with `bmad` or `bmod-`.

**Lock-in, if a project or CrossTurn depended on it**

- **Files: low.** Tickets and results are Markdown and TOML, readable without the tool.
- **Skills: high.** They need the scripts in `_bmad/`, `uv`, and for most routes the third-party skills program.
- **Pace of change: high.** Version 7 removed or renamed many skills on 2026-11-29 ([changelog][changelog-v7]). Version 7.3, about three weeks later, [deprecated both build commands][changelog-build]. The maintainers have [announced 7.4][issue-3397]; it was not released when read.

**Security and privacy**

- The [security policy][security-model] says that following instructions found in files is the intended design, and that installing a module is [the same as running its code][security-scope]. The same is true of any toolkit made of instructions, ours included (our inference), so it is useful input for the threat model of #267.
- Scanners rate some BMAD skills as risky because they run scripts and read text written by other people. The [documentation][install-scan] mentions medium and high ratings; [issue 3481][issue-3481] reports critical ones, for which the skills program refused the installation by an agent. CrossTurn skills do similar things, so publishing them there could end in a refused installation, not only in a bad label (our inference).
- The installer sends nothing itself, but the skills program it runs [sends skill names and tool names][installer-telemetry] to skills.sh for public repositories. It can be turned off.

## Open questions

| Question | What was tried | Status |
| --- | --- | --- |
| Are the BMad names registered trademarks? | Read [TRADEMARK.md][trademark] and the license: they claim the marks but give no registration number. Registers were not searched. | Open; matters only if CrossTurn uses the names in public material |
| Which of the 77 tools do the maintainers test? | Read the installation page, the installer's list and the plugins page. None says it. | Open |
| Which project folder does Antigravity read, `.agent/skills/` or `.agents/skills/`? | Two BMAD sources disagree ([documentation][skill-folders], [installer][installer-agents]). | Open; a lead for #271 |
| Do the review and context techniques give better results? | The sources explain the reasons. We found no independent measurement, and did not check the results BMAD reports about itself. | Open; the proposals rest on reasoning, not on measured gains |
| Does our budget cover everything that is always loaded? | `context_budget.py` counts instructions, rules and skill descriptions, but not the descriptions of the 14 agents. Whether each harness loads them was not checked. | Open; a lead for #262 |

[activities]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/docs/start/how-bmad-works.md?plain=1#L28-L41
[api-commits]: https://api.github.com/repos/bmad-code-org/BMAD-METHOD/commits?since=2026-09-29T00:00:00Z&until=2026-12-28T00:00:00Z
[api-contributors]: https://api.github.com/repos/bmad-code-org/BMAD-METHOD/contributors?anon=1
[api-license]: https://api.github.com/repos/bmad-code-org/BMAD-METHOD/license
[api-npm]: https://api.npmjs.org/downloads/point/2026-11-28:2026-12-27/bmad-method
[api-repo]: https://api.github.com/repos/bmad-code-org/BMAD-METHOD
[bloat]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/docs/existing-codebases/theory-of-project-context.md?plain=1#L16-L25
[changelog-build]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/CHANGELOG.md?plain=1#L15
[changelog-v7]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/CHANGELOG.md?plain=1#L125-L150
[checked-list]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/skills/method/bmad-agent-dev/references/review-two-pass.md?plain=1#L3
[code-first]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/docs/existing-codebases/theory-of-project-context.md?plain=1#L14
[cold-pass]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/skills/method/bmad-agent-dev/references/review-two-pass.md?plain=1#L9-L12
[config-layers]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/docs/reference/configuration.md?plain=1#L24-L33
[config-safe]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/docs/reference/configuration.md?plain=1#L8
[context-size]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/docs/existing-codebases/set-and-maintain-project-context.md?plain=1#L8
[contributing]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/CONTRIBUTING.md?plain=1#L75-L81
[customize-scope]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/docs/customize/customize-bmad.md?plain=1#L48-L55
[doc-review]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/skills/core-tools/bmad-facilitate/references/finalize.md?plain=1#L9-L21
[done-person]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/docs/start/why-bmad-works-this-way.md?plain=1#L34-L36
[history]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/docs/start/why-bmad-works-this-way.md?plain=1#L56-L58
[install-main]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/docs/start/install-bmad.md?plain=1#L16-L35
[install-plugins]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/docs/start/install-bmad.md?plain=1#L50-L129
[install-pre]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/docs/start/install-bmad.md?plain=1#L8-L14
[install-scan]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/docs/start/install-bmad.md?plain=1#L131-L140
[install-setup]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/docs/start/install-bmad.md?plain=1#L142-L152
[install-update]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/docs/start/install-bmad.md?plain=1#L160-L166
[installer-agents]: https://github.com/bmad-code-org/bmad-installer/blob/a6eec1c908ecbe5bac27a31d887c00fe9f229249/agents.json
[installer-commands]: https://github.com/bmad-code-org/bmad-installer/blob/a6eec1c908ecbe5bac27a31d887c00fe9f229249/README.md?plain=1#L7-L16
[installer-needs]: https://github.com/bmad-code-org/bmad-installer/blob/a6eec1c908ecbe5bac27a31d887c00fe9f229249/README.md?plain=1#L9
[installer-remove]: https://github.com/bmad-code-org/bmad-installer/blob/a6eec1c908ecbe5bac27a31d887c00fe9f229249/README.md?plain=1#L102-L104
[installer-telemetry]: https://github.com/bmad-code-org/bmad-installer/blob/a6eec1c908ecbe5bac27a31d887c00fe9f229249/README.md?plain=1#L117-L123
[installer-what]: https://github.com/bmad-code-org/bmad-installer/blob/a6eec1c908ecbe5bac27a31d887c00fe9f229249/README.md?plain=1#L5
[instrumentation]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/skills/method/bmod-method/doc-templates/template-prd-epic.md?plain=1#L48-L49
[issue-3114]: https://github.com/bmad-code-org/BMAD-METHOD/issues/3114
[issue-3397]: https://github.com/bmad-code-org/BMAD-METHOD/issues/3397
[issue-3481]: https://github.com/bmad-code-org/BMAD-METHOD/issues/3481
[issues]: https://github.com/bmad-code-org/BMAD-METHOD/issues
[john-scope]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/docs/agents/john-pm.md?plain=1#L24
[key-terms]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/docs/start/how-bmad-works.md?plain=1#L14-L26
[left-out]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/docs/existing-codebases/theory-of-project-context.md?plain=1#L36-L58
[license]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/LICENSE
[line-test]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/docs/existing-codebases/theory-of-project-context.md?plain=1#L36-L38
[loops]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/docs/build/autonomous-development-loops.md?plain=1#L8-L62
[machine-summary]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/skills/method/bmad-agent-dev/references/machine-summary.md?plain=1
[method-agents]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/docs/reference/skills-and-agents.md?plain=1#L60-L71
[optional-agents]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/docs/reference/skills-and-agents.md?plain=1#L73-L81
[orchestrate]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/skills/method/bmad-agent-dev/references/build-orchestrated.md?plain=1#L4
[plugins-repo]: https://github.com/bmad-code-org/bmad-plugins/blob/e34bb38dd76c6ef98b867e7dd23e3166872b79a8/README.md?plain=1#L1-L19
[pointer-trigger]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/docs/existing-codebases/theory-of-project-context.md?plain=1#L27-L34
[pulls]: https://github.com/bmad-code-org/BMAD-METHOD/pulls
[readme-support]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/README.md?plain=1#L195-L199
[readme]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/README.md?plain=1#L8
[releases]: https://github.com/bmad-code-org/BMAD-METHOD/releases
[remove-preview]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/docs/customize/add-modules.md?plain=1#L42-L53
[result-file]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/skills/method/bmad-agent-dev/references/finalize.md?plain=1#L5-L27
[result-table]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/skills/method/bmad-agent-dev/references/finalize.md?plain=1#L26
[retired-agents]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/docs/start/upgrade-from-v6.md?plain=1#L44
[retro]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/docs/learn/finish-an-epic.md?plain=1#L14-L31
[review-incomplete]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/docs/build/review-a-change.md?plain=1#L92
[review-levels]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/docs/build/review-a-change.md?plain=1#L48-L56
[review-no-subagents]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/docs/build/review-a-change.md?plain=1#L60
[ruling]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/skills/method/bmad-agent-dev/references/build.md?plain=1#L43-L46
[security-model]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/SECURITY.md?plain=1#L60-L66
[security-scope]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/SECURITY.md?plain=1#L82
[sign-offs]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/docs/plan/plan-inside-an-organization.md?plain=1#L54-L66
[skill-description]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/docs/toolsmith/write-a-good-skill.md?plain=1#L51-L65
[skill-folders]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/docs/reference/skills-and-agents.md?plain=1#L36-L42
[skill-load]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/docs/toolsmith/write-a-good-skill.md?plain=1#L69-L78
[tea]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/docs/build/test-completed-work.md?plain=1#L12-L23
[ticket-spec]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/docs/start/how-bmad-works.md?plain=1#L99-L130
[ticket-tree]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/docs/reference/ticket-tree.md?plain=1#L20-L43
[trademark-commercial]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/TRADEMARK.md?plain=1#L43-L49
[trademark-use]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/TRADEMARK.md?plain=1#L20-L41
[trademark]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/TRADEMARK.md?plain=1#L3-L16
[trigger-evals]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/docs/toolsmith/bmad-eval.md?plain=1#L88-L96
[winston-launch]: https://github.com/bmad-code-org/BMAD-METHOD/blob/2047f07bc848a1f92fa28790237092cf3d260427/docs/agents/winston-architect.md?plain=1#L36
