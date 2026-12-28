# Study: Superpowers

- **Issue:** [#246](https://github.com/ifdevtecnologia/CrossTurn/issues/246), epic [#242](https://github.com/ifdevtecnologia/CrossTurn/issues/242)
- **Version studied:** 7.1.0, repository commit `522986d` (2026-12-11)
- **Sources read on:** 2026-12-28, for every link in this report
- **Method:** source code, official documentation and GitHub data. Superpowers was not installed or run, so behavior described here is what the sources say, not what we observed.

**In short.** Superpowers is a set of 15 skills and a short text that tells the agent to use them. Most tools load that text at the start of each session; Codex does not, and finds the skills by itself. The workflow is enforced by wording, not by blocking actions. What CrossTurn lacks most is the way Superpowers treats that wording: a skill is tested by watching an agent fail without it and comply with it. That is the main idea worth adapting (proposal 1 in [section 4](#4-adopt-adapt-discard)). Of CrossTurn's 28 skills, 3 have a direct counterpart, 3 a partial one and 22 none. Superpowers has no specialized reviews, stack guidance or separate QA, so it does not replace the CrossTurn cycle.

## 1. What it is

Superpowers describes itself as "a complete software development methodology for your coding agents", built from skills and the instructions that make the agent use them ([README][readme]).

| Fact | Value | Source | Read |
| --- | --- | --- | --- |
| Maintainers | Jesse Vincent and others at Prime Radiant; the repository is in his personal account | [README][readme-community], [GitHub API][api-repo] | 2026-12-28 |
| License | MIT, copyright 2025 Jesse Vincent | [LICENSE][license] | 2026-12-28 |
| Created | 2025-10-09 | [GitHub API][api-repo] | 2026-12-28 |
| Popularity | 344,800 stars, 30,566 forks | [GitHub API][api-repo] | 2026-12-28 |
| Installs | 1,009,371 in Claude Code, as shown by the marketplace (installs, not active users) | [Claude marketplace][claude-page] | 2026-12-28 |
| Releases | 7.0.0 on 2026-10-10 (UTC), then three more up to 7.1.0 on 2026-12-12 (UTC) | [Releases][releases] | 2026-12-28 |
| Commits | 283 on `dev` since 2026-09-28; `main` shows only 5: four releases, each one squashed commit, and one direct commit ([`b739a8a`][commit-direct]) | [`dev`][api-commits-dev], [`main`][api-commits-main] | 2026-12-28 |
| Contributors | 44 on `main`, anonymous ones included; the first two have 529 and 80 commits | [GitHub API][api-contributors] | 2026-12-28 |
| Open work | 174 issues, 81 pull requests | [Issues][issues], [pull requests][pulls] | 2026-12-28 |

New skills are generally not accepted from outside, and a change to a skill needs evaluation results ([README][readme-contributing], [contributor guidelines][agents-eval]). The guidelines say that 94% of pull requests are rejected ([same file][agents-rejection]). Commercial support is offered by email ([README][readme-commercial]).

## 2. How it works

**Concepts**

- **Skill:** a folder with a `SKILL.md` and, when needed, reference files, prompt templates and scripts.
- **Bootstrap:** the text of the `using-superpowers` skill, put in the context at the start of each session. The porting guide calls it "the entire integration" and says that without it the skills are never used ([porting guide][porting-parts]). Two tools do not get this text: Antigravity sees only the description of that skill, and Codex has no bootstrap at all ([3.3](#33-how-is-it-distributed-and-updated-and-for-which-ai-tools)).
- **Tool mapping:** skills name actions ("dispatch a subagent"), and one small file per AI tool says which real tool does it ([porting guide][porting-parts]).
- **Ledger:** a progress file for one plan, with finished tasks, commits and decisions, so that work survives a context compaction ([executing-plans][exec-ledger]).

**Flow.** Brainstorm, write a plan, isolate the work in a Git worktree, execute the plan with tests first, review, finish the branch ([README][readme-workflow]). The plan is executed in one of two ways, chosen by the user ([writing-plans][plans-handoff]):

- *With subagents:* a new implementer and a new reviewer for each task, then a review of the whole branch.
- *Inline:* the main session does every task, then one new reviewer reads the whole branch.

**Files it creates in a project**

```text
docs/superpowers/
├── specs/<date>-<topic>-design.md    approved design, committed
└── plans/<date>-<feature>.md         tasks, steps and exact checks
.superpowers/sdd/<plan>/              ledger, task briefs, reports; ignored by Git
```

Both `docs/` locations can be changed by the user ([brainstorming][brain-where], [writing-plans][plans-where]). The working folder is deleted when the final review is clean ([executing-plans][exec-finish]).

**Commands.** It has no command-line program. The user talks normally, or calls a skill by name, such as `/superpowers:brainstorming` in Claude Code ([how plugin skills are named][cc-names]).

**Supported AI tools.** The README has installation steps for 16 entries: Claude Code, Antigravity, the Codex app, Codex CLI, Cursor, Devin CLI, Factory Droid, Gemini CLI, GitHub Copilot CLI, Grok Build CLI, Kimi Code, OpenCode, Pi, Qwen Code, Hermes Agent and Muse ([README][readme-install]).

## 3. Answers to the questions

### 3.1 How is a skill written, named and described so that the agent loads it at the right time?

**Two mechanisms work together in most tools.** The description of each skill says when it applies, and the bootstrap orders the agent to check for a skill before any answer, even at "a 1% chance" that one applies ([using-superpowers][using-rule]). Subagents are told to ignore the bootstrap ([same file][using-subagent]).

| Part | Rule in Superpowers | Source |
| --- | --- | --- |
| Name | Lowercase letters, digits and hyphens, equal to the folder name; verb first, often ending in *-ing* | [Characters and folder][disc-name], [verb first][disc-naming], [*-ing*][disc-gerund] |
| Description | Only *when* to use it, starting with "Use when", in the third person, with symptoms and words an agent would search for. Never a summary of the steps | [Description][disc-description] |
| Size | Under 500 words for the text loaded in every session; under 20,000 bytes for any other `SKILL.md`, checked by a test | [Size][disc-size], [test][size-test] |
| Structure | Main steps in `SKILL.md`; long or occasional material in separate files, read at the step that needs them | [Size][disc-size] |
| Links between skills | By name, marked as required; never with `@`, which loads the file at once | [Cross-references][disc-cross] |

**Why the description must not summarize.** The maintainers report that one saying "code review between tasks" made the agent do one review, although the skill asked for two. Without the summary, the agent read the skill and did both ([discovery guide][disc-why]).

**Official guidance disagrees.** The Agent Skills specification says a description should tell both what the skill does and when to use it ([specification][spec]), and so does the Claude Code documentation ([skills][cc-skills]). Superpowers says it differs from Anthropic's guidance on purpose, based on its own tests ([guidelines][agents-compliance]). Some of its own descriptions still mention the process, such as [verification-before-completion][verify-desc].

**In Codex, the name matters more.** From Codex CLI 0.176.0 on, the initial list has only names and locations by default, without descriptions ([OpenAI documentation][codex-skills]). A description, however well written, does not trigger a skill there unless the user turns descriptions back on. Codex also receives no bootstrap from Superpowers ([release notes][notes-codex]), so by default the name carries most of the automatic triggering. The maintainers wrote that Codex triggers skills reliably on its own, but not with which Codex version they saw it.

**How a skill is tested** ([writing-skills][writing-iron])

1. Run a realistic task without the skill and record how the agent fails.
2. Write the minimum text that addresses that failure.
3. Run the same task with the skill and check that the agent complies.
4. Close the excuses the agent finds, and test again.

For wording, the guide asks for at least five runs per variant and a control without the text; if the control does not fail, nothing needs to be written ([micro-tests][writing-micro]). It also says to choose the form by the type of failure: a prohibition for a rule the agent skips under pressure, but a positive recipe for output with the wrong shape, where prohibitions made results worse in its tests ([form and failure][writing-form]).

### 3.2 Which workflows does it enforce, and how?

| Workflow | What it demands | What stops the agent |
| --- | --- | --- |
| Planning | No code before the user approves a design; then a plan whose steps have files, signatures, tests and expected output | A written gate ([brainstorming][brain-gate]) and the user's review of the plan ([writing-plans][plans-handoff]). Small one-file tools, changes shown whole and users who opt out skip part of it ([sizes][brain-first]) |
| Tests first | No production code without a test that failed first; code written before its test is deleted | Text only ([test-driven-development][tdd-law]). Exceptions need the user's agreement |
| Debugging | Four phases, with the root cause before any fix; after three failed fixes, question the architecture with the user | Text only ([systematic-debugging][debug-three]) |
| Review | With subagents, a review per task and one of the branch; inline, only the one of the branch | Text and prompt templates. At most five fix rounds per task, then the coordinating agent decides each open finding and records why ([fix loop][fix-loop]) |
| Finishing | Evidence from a command before any claim of success; the user chooses to merge, open a pull request or keep the branch | Text ([verification][verify-law], [finishing][finish-menu]). A script records a task as done only if its tests pass ([executing-plans][exec-done]) |

**The enforcement is persuasion.** The only hook it ships runs at session start and adds text ([hooks][hooks]); nothing blocks a commit or an edit. The skills use absolute rules, lists of warning signs and tables that answer the excuses an agent may give.

**Text alone can fail.** Version 7.0.2 already said never to start on `main` without the user's consent ([7.0.2 text][exec-702]). In the maintainers' tests with Cursor, the agent still committed to `main` in 21 of 21 runs; with the new wording, in none of 21 ([release notes][notes-main]). We read this both as a warning about untested instructions and as evidence that testing them pays off. These are the project's own numbers, which we did not reproduce.

**During execution it avoids stopping.** Only four situations stop a plan: a destructive operation, a security-sensitive action, an effect outside the worktree, or a plan too broken to follow. Every other doubt is decided by the agent and listed for the user at the end, with its cost if wrong ([executing-plans][exec-rulings]).

### 3.3 How is it distributed and updated, and for which AI tools?

**Distribution.** One repository holds the skills once, plus a small manifest per tool. Each tool installs it with its own plugin system, and the user installs it separately in each one ([README][readme-install]). A port must never edit the user's own configuration files ([porting guide][porting-rules]).

| How the bootstrap arrives | Tools | Source |
| --- | --- | --- |
| Hook at session start | Claude Code, Cursor, Copilot CLI, Muse | [session-start][session-start] |
| Code in a plugin or extension | OpenCode, Pi | [Porting guide][porting-hard] |
| Context file shipped in the extension | Gemini CLI | [GEMINI.md][gemini-md] |
| Setting in the plugin manifest | Kimi Code | [Kimi guide][kimi] |
| Only the description of `using-superpowers` | Antigravity | [Porting guide][porting-agy] |
| None: Codex finds the skills by itself, and the plugin declares no hook | Codex | [Porting guide][porting-codex], [table of integrations][porting-table] |

The table lists only the tools whose mechanism we read. Codex had a session-start hook until version 6.1.0 removed it, because Codex "reliably triggers skills on its own" and the hook made the experience worse ([release notes][notes-codex]). A new tool is accepted only with the transcript of a clean session in which a fixed message, "Let's make a react todo list", triggers `brainstorming` before any code ([guidelines][agents-harness]).

**Update.** It depends on the tool, and the README says only that updates are "often automatic" ([README][readme-updating]). In Claude Code, plugins from the official marketplace update automatically by default and those from most other marketplaces do not ([installation][cc-update]). OpenCode may keep an old copy in its cache, and a version can be pinned there by tag ([OpenCode guide][opencode-update]). The maintainers raise the version in 12 manifests with one script, which also reports differences ([releasing][releasing-bump]).

**The channels are not at the same version.** On 2026-12-28:

| Channel | Version | Source |
| --- | --- | --- |
| Repository and its own marketplace | 7.1.0 | [Marketplace file][own-marketplace] |
| Anthropic's official marketplace | Fixed to commit `22f0b46`, which is 7.0.2, although the [public page][claude-page] shows 7.1.0 | [Marketplace file][claude-marketplace], [commit][commit-702] |
| OpenAI's plugin repository | 6.3.0 | [Plugin manifest][codex-plugin] |

We did not check by installation which version a user receives.

### 3.4 How does a user add or override a skill?

**Add.** Write a skill in the tool's personal or project folder, for example `~/.claude/skills/` in Claude Code, or `~/.agents/skills/`, which Codex, Copilot CLI and Gemini CLI also read ([writing-skills][writing-personal]). Nothing has to be registered in Superpowers. The bootstrap speaks of any relevant skill, not only its own.

**Override.** Superpowers has no override mechanism of its own in this version; an earlier one, in which personal skills won over its own, existed for Codex in 2025 ([version 3.3.0 notes][notes-330]). There are three ways today:

1. **Write an instruction.** The user's instructions, such as `CLAUDE.md` or `AGENTS.md`, take precedence over the skills ([using-superpowers][using-user]). This is the way the project documents, and it depends on the agent following it.
2. **Create a skill with the same name.** The result depends on the tool:

   | Tool | Result |
   | --- | --- |
   | Claude Code | Both load, because a plugin's skill has a prefix ([documentation][cc-same]) |
   | OpenCode 2 | The project's skill wins, then the personal one ([OpenCode guide][opencode-priority]) |
   | OpenCode 1 | The Superpowers skill wins in the version they tested ([same guide][opencode-priority]) |
   | Codex | Two local skills with one name are not merged, and both can appear ([documentation][codex-skills]). For a plugin's skill, see the open questions |

3. **Keep a fork.** The license allows it, but changes specific to a fork are not accepted back ([guidelines][agents-fork]).

### 3.5 Which skills overlap with CrossTurn's twenty-eight, and which have no equivalent?

**From Superpowers to CrossTurn: all 15 skills**

| Superpowers skill | Closest part of CrossTurn | Overlap |
| --- | --- | --- |
| `test-driven-development` | [`testing`](../../core/rules/testing.md) rule, "Test first"; [`dev`](../../core/agents/dev.md) | **Equivalent.** Ours records exceptions instead of deleting code |
| `systematic-debugging` | [`debugging`](../../core/skills/debugging/SKILL.md) skill, [`debugger`](../../core/agents/debugger.md) | **Equivalent.** Ours only investigates and leaves the fix to the `dev`. `work-session` records a blocker when the same cause persists without a new hypothesis, but no text of ours limits the number of failed fixes |
| `verification-before-completion` | [`verify-changes`](../../core/skills/verify-changes/SKILL.md) skill, `testing` rule, and the main agent's check of each claim in the [instructions](../../core/instructions.md) | **Equivalent** |
| `requesting-code-review` | [`change-review`](../../core/skills/change-review/SKILL.md) skill, run by the `dev-reviewer` | **Equivalent.** Ours adds seven specialized reviews |
| `subagent-driven-development` | The team in the [instructions](../../core/instructions.md): `dev`, reviewers and `qa`, each in a fresh context | **Equivalent in purpose.** Ours reviews the task's whole diff, not each step of the plan, and adds QA |
| `using-superpowers` | The always-loaded [instructions](../../core/instructions.md), which say when each role and skill runs | **Partial.** Ours names the triggers instead of asking for a check before every answer |
| `brainstorming` | [`po`](../../core/agents/po.md) and [`analyst`](../../core/agents/analyst.md); [`discovery`](../../core/skills/discovery/SKILL.md) for written sources; prototypes by [`ux`](../../core/agents/ux.md) | **Partial.** Ours has no open conversation with the user |
| `writing-plans` | The plan step of the [instructions](../../core/instructions.md); the slicing by the [`architect`](../../core/agents/architect.md) | **Partial.** Ours does not define what a step of the plan contains |
| `executing-plans` | [`work-session`](../../core/skills/work-session/SKILL.md) skill | **Partial.** Ours writes a plan and a result, not progress per step |
| `finishing-a-development-branch` | [`delivery`](../../core/skills/delivery/SKILL.md) skill, [`git-workflow`](../../core/rules/git-workflow.md) rule | **Partial.** Ours always delivers by pull request, never merges, and follows the checks |
| `receiving-code-review` | The [instructions](../../core/instructions.md): the `dev` fixes material findings. For findings of another AI, [`second-ai`](../../core/skills/second-ai/SKILL.md): the main agent verifies each one in the code and accepts or refuses it with a reason. [`process-metrics`](../../core/skills/process-metrics/references/findings.md): a finding can be rejected as wrong, out of scope or not worth it | **Partial.** Ours does not ask for this check on the findings of our own reviewers, and gives the `dev` no procedure |
| `dispatching-parallel-agents` | Only two specific cases: the estimates and the runs of `second-ai` | **No equivalent** as general guidance |
| `using-git-worktrees` | Only the temporary worktree of the `debugger` | **No equivalent** |
| `writing-skills` | Rules to add a skill in [docs/development.md](../development.md), for maintainers | **No equivalent** for testing a skill |
| `diagnosing-superpowers` | None | **No equivalent** |

**From CrossTurn to Superpowers: all 28 skills**

A skill counts as direct or partial when its main purpose has a counterpart. A single step or question in common is noted, but counts as none.

| CrossTurn skill | Counterpart in Superpowers |
| --- | --- |
| `change-review` | **Direct:** `requesting-code-review` and the task reviewer |
| `debugging` | **Direct:** `systematic-debugging` |
| `verify-changes` | **Direct:** `verification-before-completion` |
| `delivery` | **Partial:** `finishing-a-development-branch`, which does not follow the pull request's checks |
| `discovery` | **Partial:** `brainstorming` draws out intent, but in conversation, not from transcripts or a questions file |
| `work-session` | **Partial:** `executing-plans` and `subagent-driven-development` |
| `safe-refactor` | None; only the refactor step of `test-driven-development` resembles it |
| `secure-code-review`, `performance-review`, `db-review` | None; the general reviewer's template has one question on each ([template][code-reviewer]) |
| `architecture-review` | None; the same template has a few questions about the finished code, but no proposal is reviewed |
| `api-review` | None; the same template has one question on backward compatibility |
| `privacy-review`, `observability-review` | None |
| `design-review`, `ux-review`, `visual-identity` | None |
| `flutter-dev`, `java-spring-dev`, `supabase-dev`, `web-dev` | None; skills for one domain or tool are kept out of the project ([guidelines][agents-domain]) |
| `devops`, `e2e-testing`, `diagrams`, `tech-writing` | None |
| `product-metrics` | None |
| `process-metrics` | None; only its rejection of a finding with a reason resembles `receiving-code-review` |
| `second-ai` | None; its reviewers are subagents of the same tool. Only the check of each finding in the code resembles `receiving-code-review` |

**The structural difference.** In Superpowers the main session decides which skill applies, and none of its skills is hidden from the model. In CrossTurn, 19 of the 28 skills are hidden from the model and read by a role, so a role defines who acts and a skill defines how ([decision 0011](../decisions/0011-role-restructure.md)).

## 4. Adopt, adapt, discard

These are proposals for the owner to accept, change or reject. *Adopt* means take the idea as it is, *adapt* means take it in a different form, and *discard* means leave it out of 1.0. The phases are those listed in [#256](https://github.com/ifdevtecnologia/CrossTurn/issues/256), plus *Skills* (how our own texts are written) and *Setup* (installation and support). A story in parentheses is an existing one where the idea could fit.

| # | Phase | Proposal | Idea | Reason | Epic |
| --- | --- | --- | --- | --- | --- |
| 1 | Skills | Adapt | Test a new or changed rule or skill with an agent: a [baseline without the text][writing-iron], then with it | Our tests check that a text exists and is consistent, not that an agent follows it. Runs call a model and cost money, so start with the few rules that matter most and run them only with the owner's authorization | #290 (no story yet) |
| 2 | Skills | Adapt | Review the names and descriptions of our nine listed skills: trigger first, no summary of steps | The [failure reported][disc-why] is plausible for ours, which mostly start with what the skill does. Official guidance disagrees, so compare both forms with proposal 1 before changing all. In Codex, which by default lists only names and gets no bootstrap, the name does most of the work, so check there whether each name alone is enough | #255 (#257, #262) |
| 3 | Skills | Adopt | A [size limit for every `SKILL.md`][size-test], checked by the validator | After a compaction, Claude Code [keeps only the first 5,000 tokens][cc-compaction] of a skill. `second-ai` has 19,513 bytes, just under the 20,000 of Superpowers. #262 limits only the always-loaded text | #255 (#262) |
| 4 | Skills | Adapt | Choose the [form of a rule by the failure][writing-form] it corrects, and answer known excuses only for rules that agents were seen to break | Useful guidance for whoever edits `core/`. Applied everywhere, it would make the texts long and aggressive | #296 (#299) |
| 5 | Skills | Discard | A session-start text that forces a skill check before every answer | Our instructions already load in every session and name the triggers. It would add cost to simple questions and compete with the roles. Superpowers itself [removed it from Codex][notes-codex], where it made the experience worse | #232 (#236) |
| 6 | Requirements | Adapt | A [builder check][brain-builder]: a fresh agent reads the requirements and lists only what it would still have to ask | The architecture proposal has an independent reviewer, but the requirements do not. Worth it only for large features | #255 (#257) |
| 7 | Requirements | Discard | A separate brainstorming conversation, with mockups in a local browser page | `po`, `analyst` and `ux` cover the result. The page needs a local server to maintain | #255 (#257) |
| 8 | Architecture | Adapt | Each step of a plan names [what it uses from earlier steps and what it provides][plans-task], and its exact check | A `dev` in a fresh context sees only its own step. Our slicing asks for verifiable steps, but not for these names or the check | #255 (#257) |
| 9 | Implementation | Adapt | A [progress file][exec-ledger] with the commits and test result of each finished step, read before continuing | `work-session` records the plan and the result, not the steps between. The maintainers report finished tasks being [done again][sdd-ledger] after a compaction | #255 (#257) |
| 10 | Implementation | Adapt | The `dev` lists [every decision it took][exec-rulings] where the plan was silent, with the cost if wrong | `analyst` and `po` already record assumptions this way; the `dev` does not. Keep our rule of asking when a business rule is missing | #255 (#257, #260) |
| 11 | Implementation | Adapt | After [three failed fixes][debug-three] of the same problem, the `dev` stops and the design is questioned | `work-session` already stops when the same cause persists without a new hypothesis, but it covers only those sessions and sets no number. The limit belongs to the `dev`, because the `debugging` skill applies no fixes. It is also the point to call the `architect` | #255 (#257) |
| 12 | Implementation | Adapt | Before the first change, [run the affected tests][worktree-baseline] and note what already fails | We ask to separate old failures from new ones, but only `safe-refactor` asks for a run before starting | #255 (#257) |
| 13 | Implementation | Discard | A skill that creates and removes worktrees | It depends on each tool, and #318 already evaluates the worktrees of Orca | #317 (#318) |
| 14 | Implementation | Discard | Deleting code written before its test | Our `testing` rule asks for the same order and records exceptions; deleting work is a loss the user should decide | #255 (#257) |
| 15 | Review | Adopt | The `dev` [checks each finding of our own reviewers against the code][receiving] before fixing it, and answers with evidence when it is wrong | Part of this exists: `second-ai` has the main agent verify the other AI's findings in the code, and `process-metrics` records a rejection with its reason. The gap is the findings of our own reviewers, which nothing tells the `dev` to check first | #255 (#257) |
| 16 | Review | Adopt | The reviewer lists [what it noticed and set aside][code-reviewer-declined] as out of scope | Today our reviewer lists its limitations only when it has no findings, so a doubt can disappear | #255 (#257) |
| 17 | Review | Adapt | A [limit of fix rounds][fix-loop] between review and `dev`; at the limit, the open findings go to the user | We limit attempts on the pull request's checks (3), but not review rounds. Superpowers lets the agent decide at the limit; for us the user should | #255 (#257) |
| 18 | Review | Discard | A review after every task of the plan | Its cost is a new context per task, and Superpowers itself offers one final review as the [cheaper option][plans-handoff] | #255 (#263) |
| 19 | Review | Adapt | State which roles [may run at the same time][parallel]: the read-only reviews yes, two roles that edit the same tree no | The independent reviews are the clearest case, and our instructions do not mention it | #255 (#257) |
| 20 | Tests | Adopt | For each test, name the [change in the code that would make it fail][good-tests] | A cheap way for the reviewer and `qa` to find tests that prove nothing | #255 (#257) |
| 21 | Delivery | Adopt | Findings left for later are [listed in the pull request][finish-deferred] | The user reviews there. Today our `delivery` skill asks only for general risks and notes | #255 (#260) |
| 22 | Setup | Adapt | One fixed [acceptance message in a clean session][agents-harness] per harness, with the transcript as evidence | Gives #273 a simple, repeatable first check that the instructions load and the right role starts | #270 (#273) |
| 23 | Setup | Discard | Marketplaces as the only channel | The three channels in [3.3](#33-how-is-it-distributed-and-updated-and-for-which-ai-tools) hold three versions. [Decision 0002](../decisions/0002-plugin-distribution.md) also found that a Claude Code plugin cannot deliver global instructions or rules. They may still be an extra channel | #276 (#277) |
| 24 | Setup | Adapt | After a release, check the version that [each channel][releasing-verify] really offers | #287 compares package, changelog and tag, but not what the user finds in each channel | #276 (#287) |
| 25 | Setup | Adapt | A guided [diagnosis of a session that went wrong][diagnosing], with the evidence line by line and a report cleaned of private data | #282 checks the installation and #288 logs the CLI; neither explains why a role did not run. Transcripts have private data, so nothing leaves the machine without approval | #276 (#282, as a gap) |
| 26 | Setup | Adapt | Contributions made with an agent [say which one][agents-identify], and a person writes the summary | #299 already asks for a rule on such contributions; this is a tested example | #296 (#299) |
| 27 | Setup | Discard | Usage counting through a remote image | #288 already says that nothing is sent anywhere | #276 (#288) |

**Already in CrossTurn, so not proposed:** neutral skills with a thin layer per tool, reference files read only when needed, tests first with the failure recorded, a fresh reviewer without the implementer's history, evidence before a claim, and a choice of model per phase.

**Where the studies meet.** Proposals 8 and 9 are close to ideas that also come up in the study of OpenSpec ([#243](https://github.com/ifdevtecnologia/CrossTurn/issues/243)), still under review. If both are accepted, they should become one change.

**Input for other stories**

- **#271 (Antigravity).** The porting guide says that `agy` 1.3.1 had no session-start hook, that versions from 1.5.16 on have one, and that rules in a plugin load in every session ([porting guide][porting-agy]). It is a lead to verify, not a fact about Antigravity.
- **#274 (harness per role).** Superpowers advises a mid-tier model as the minimum for reviewers, because in its experience the cheapest models take two to three times more turns ([model selection][sdd-models]).

**Phases Superpowers does not touch:** operation, post-production monitoring and product metrics. In design, it has mockups during brainstorming, but no accessibility or interface review.

**Epics that receive no idea:** #266 (Security), #305 (Identity and site) and #312 (Promotion). Section 5 has a note for each.

## 5. Risks

**License**

- MIT allows reuse, but copied text or code must keep the copyright and license notice ([LICENSE][license]). Rewriting an idea in our own words is simpler, and is what this study proposes.
- The repository includes a [skill authoring guide][anthropic-copy] that its own skill presents as Anthropic's ([writing-skills][writing-official]). We did not check under which terms it is distributed, so nothing should be copied from that file.
- The evaluation scenarios are in another repository, for which GitHub reports no license ([API][api-evals]). They can be read as an example, but not reused.

**Name and trademark**

- We found no trademark claim in the repository or on the pages read, which does not prove that none exists. The site and the launch material (#305 and #312) should not use the Superpowers name or logo beyond a plain, checked comparison.
- No skill name is the same in the two projects today. CrossTurn should avoid the `superpowers` prefix and the `.superpowers/` and `docs/superpowers/` folders.

**Using both in the same project**

- **Two flows would compete.** Where it loads, the Superpowers bootstrap asks for `brainstorming` before building anything, while CrossTurn starts a role. Superpowers gives precedence to the user's instructions, but only when they [explicitly say to skip][using-user] a workflow. We did not test the combination; the documentation (#303) could say to choose one.
- **Approvals differ.** Superpowers offers to [merge locally][finish-menu]. CrossTurn never merges.

**Lock-in, if a project or CrossTurn depended on it**

- **Files: low.** Designs and plans are plain Markdown. Plans do tell the agent to use a Superpowers skill ([plan header][plans-header]).
- **Skills: medium.** They are readable text, but they call each other by name and share scripts.
- **Pace of change: high.** Version 7.0.0 rebuilt `brainstorming`, and each of the three later releases adjusted it again ([release notes][notes]).
- **People: high.** Two contributors made most of the commits on `main`, and the repository is in a personal account.

**Security and privacy** (for #266)

- In the tools that use a hook, a plugin of this kind runs a script at every session start and puts text in the context with high authority. With automatic updates, that text changes without a review by the user. The same reasoning applies to CrossTurn and belongs in the threat model of #267.
- The optional browser page loads a logo from the company's site, with the version in the address. It can be turned off with an environment variable ([README][readme-telemetry], [source][telemetry]).

## Open questions

| Question | What was tried | Status |
| --- | --- | --- |
| Which version does a user of Anthropic's marketplace receive (part of question 3)? | Read the marketplace file, fixed to 7.0.2, and the public page, which shows 7.1.0. Installing was out of scope. | Open |
| How does each remaining tool update, and is it automatic (part of question 3)? | Read the README and the guides in the repository. They give update commands for some tools and only a general sentence for the rest. | Partly answered in 3.3 |
| What happens in Codex, Antigravity, Cursor and the other tools when a personal skill has the same name as a Superpowers one (part of question 4)? | Read the repository's guides and the Claude Code and Codex documentation. The Codex page covers local skills, and says nothing we found about a plugin's skill with the same name. The documentation of the others was not searched. | Open; only Claude Code and OpenCode are answered |
| Does a trigger-only description work better for CrossTurn's skills? | Read the maintainers' account, which gives one case without published numbers, and the official guidance, which says the opposite. | Open; proposal 2 depends on it |
| Is "Superpowers" a registered trademark? | Searched the repository's text and issues, and the Prime Radiant home, product, about, products and community pages. The [US register][uspto] needs an interactive search, which was not done. | Open; matters only if CrossTurn uses the name in public material |
| Does it behave as documented? | Running it is out of scope for this study. | Unverified |

[readme]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/README.md
[readme-commercial]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/README.md#commercial-services
[readme-install]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/README.md#installation
[readme-workflow]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/README.md#the-basic-workflow
[readme-community]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/README.md#community
[readme-contributing]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/README.md#contributing
[readme-updating]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/README.md#updating
[readme-telemetry]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/README.md#visual-companion-telemetry
[license]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/LICENSE
[agents-rejection]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/AGENTS.md?plain=1#L7
[agents-identify]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/AGENTS.md#pull-request-requirements
[agents-compliance]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/AGENTS.md?plain=1#L42-L44
[agents-domain]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/AGENTS.md#domain-specific-skills
[agents-fork]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/AGENTS.md#fork-specific-changes
[agents-harness]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/AGENTS.md#new-harness-support
[agents-eval]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/AGENTS.md#skill-changes-require-evaluation
[using-subagent]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/using-superpowers/SKILL.md?plain=1#L6-L8
[using-rule]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/using-superpowers/SKILL.md?plain=1#L10-L20
[using-user]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/using-superpowers/SKILL.md?plain=1#L63-L65
[brain-first]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/brainstorming/SKILL.md?plain=1#L17-L50
[brain-where]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/brainstorming/SKILL.md?plain=1#L280-L285
[brain-builder]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/brainstorming/SKILL.md?plain=1#L287-L304
[brain-gate]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/brainstorming/SKILL.md?plain=1#L306-L321
[plans-where]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/writing-plans/SKILL.md?plain=1#L16-L17
[plans-header]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/writing-plans/SKILL.md?plain=1#L52-L59
[plans-task]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/writing-plans/SKILL.md?plain=1#L92-L130
[plans-handoff]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/writing-plans/SKILL.md?plain=1#L179-L204
[exec-rulings]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/executing-plans/SKILL.md?plain=1#L36-L47
[exec-ledger]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/executing-plans/SKILL.md?plain=1#L129-L157
[exec-done]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/executing-plans/SKILL.md?plain=1#L239-L249
[exec-finish]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/executing-plans/SKILL.md?plain=1#L315-L326
[exec-702]: https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/executing-plans/SKILL.md?plain=1#L112
[sdd-ledger]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/subagent-driven-development/SKILL.md?plain=1#L111-L114
[sdd-models]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/subagent-driven-development/SKILL.md?plain=1#L144-L179
[fix-loop]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/subagent-driven-development/references/fix-loop.md
[tdd-law]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/test-driven-development/SKILL.md?plain=1#L24-L45
[good-tests]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/test-driven-development/writing-good-tests.md?plain=1#L20
[debug-three]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/systematic-debugging/SKILL.md?plain=1#L191-L212
[verify-desc]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/verification-before-completion/SKILL.md?plain=1#L3
[verify-law]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/verification-before-completion/SKILL.md?plain=1#L14-L36
[finish-menu]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/finishing-a-development-branch/SKILL.md?plain=1#L92-L121
[finish-deferred]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/finishing-a-development-branch/SKILL.md?plain=1#L165-L168
[receiving]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/receiving-code-review/SKILL.md
[code-reviewer]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/requesting-code-review/code-reviewer.md?plain=1#L63-L93
[code-reviewer-declined]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/requesting-code-review/code-reviewer.md?plain=1#L43-L48
[parallel]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/dispatching-parallel-agents/SKILL.md?plain=1#L36-L45
[worktree-baseline]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/using-git-worktrees/SKILL.md?plain=1#L143-L154
[diagnosing]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/diagnosing-superpowers/SKILL.md
[writing-personal]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/writing-skills/SKILL.md?plain=1#L12
[writing-official]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/writing-skills/SKILL.md?plain=1#L20
[writing-iron]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/writing-skills/SKILL.md?plain=1#L272-L293
[writing-form]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/writing-skills/SKILL.md?plain=1#L248-L263
[writing-micro]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/writing-skills/SKILL.md?plain=1#L295-L305
[anthropic-copy]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/writing-skills/references/anthropic-best-practices.md
[disc-description]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/writing-skills/references/discovery.md?plain=1#L56-L117
[disc-why]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/writing-skills/references/discovery.md?plain=1#L66-L70
[disc-name]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/writing-skills/references/discovery.md?plain=1#L10
[disc-gerund]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/writing-skills/references/discovery.md?plain=1#L192-L194
[disc-naming]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/writing-skills/references/discovery.md?plain=1#L119-L123
[disc-size]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/writing-skills/references/discovery.md?plain=1#L125-L133
[disc-cross]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/writing-skills/references/discovery.md?plain=1#L196-L206
[size-test]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/tests/skill-size/test-skill-size.sh
[hooks]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/hooks/hooks.json
[session-start]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/hooks/session-start#L112-L149
[gemini-md]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/GEMINI.md?plain=1#L1
[kimi]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/docs/README.kimi.md#how-it-works
[opencode-priority]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/docs/README.opencode.md?plain=1#L97-L100
[opencode-update]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/docs/README.opencode.md#updating
[porting-parts]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/docs/porting-to-a-new-harness.md?plain=1#L31-L55
[porting-rules]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/docs/porting-to-a-new-harness.md?plain=1#L65-L77
[porting-hard]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/docs/porting-to-a-new-harness.md?plain=1#L86-L99
[porting-agy]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/docs/porting-to-a-new-harness.md?plain=1#L527-L548
[porting-codex]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/docs/porting-to-a-new-harness.md?plain=1#L240-L243
[porting-table]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/docs/porting-to-a-new-harness.md?plain=1#L816
[releasing-bump]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/docs/releasing.md#2-version-bump
[releasing-verify]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/docs/releasing.md#6-verify
[telemetry]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/brainstorming/scripts/server.cjs#L106-L112
[notes]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/RELEASE-NOTES.md
[notes-main]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/RELEASE-NOTES.md?plain=1#L47
[notes-codex]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/RELEASE-NOTES.md?plain=1#L442
[notes-330]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/RELEASE-NOTES.md?plain=1#L1319-L1327
[commit-direct]: https://github.com/obra/superpowers/commit/b739a8af570e10a95898f2bdf6cec97467fa6c12
[commit-702]: https://github.com/obra/superpowers/commit/22f0b463e7a5e579904dd6211a520321035526f7
[releases]: https://github.com/obra/superpowers/releases
[issues]: https://github.com/obra/superpowers/issues
[pulls]: https://github.com/obra/superpowers/pulls
[api-repo]: https://api.github.com/repos/obra/superpowers
[api-contributors]: https://api.github.com/repos/obra/superpowers/contributors?per_page=100&anon=1
[api-commits-main]: https://api.github.com/repos/obra/superpowers/commits?since=2026-09-28T00:00:00Z&per_page=100
[api-commits-dev]: https://api.github.com/repos/obra/superpowers/commits?sha=dev&since=2026-09-28T00:00:00Z&per_page=100
[api-evals]: https://api.github.com/repos/prime-radiant-inc/superpowers-evals
[own-marketplace]: https://github.com/obra/superpowers-marketplace/blob/1657301b81098a34999b00dd260c1f4cbd84c8c7/.claude-plugin/marketplace.json
[claude-marketplace]: https://github.com/anthropics/claude-plugins-official/blob/c9308d8f85c0dd11919e9c9620743e5246980241/.claude-plugin/marketplace.json
[codex-plugin]: https://github.com/openai/plugins/blob/33bd9529725fcee78c9e51fcbaa93cd963c3a47b/plugins/superpowers/.codex-plugin/plugin.json
[claude-page]: https://claude.com/marketplace/plugins/superpowers
[cc-skills]: https://code.claude.com/docs/en/skills
[cc-names]: https://code.claude.com/docs/en/skills#how-a-skill-gets-its-command-name
[cc-same]: https://code.claude.com/docs/en/skills#resolve-skills-that-share-a-name
[cc-compaction]: https://code.claude.com/docs/en/skills#skill-content-lifecycle
[cc-update]: https://code.claude.com/docs/en/plugins/install
[codex-skills]: https://learn.chatgpt.com/docs/build-skills
[spec]: https://agentskills.io/specification
[uspto]: https://tmsearch.uspto.gov/
