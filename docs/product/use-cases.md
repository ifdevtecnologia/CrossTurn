# Use cases of CrossTurn 1.0

- **Status:** draft, waiting for the owner's validation. No use case is accepted yet (see [Owner's decisions](#owners-decisions)).
- **Story:** #234 Write the use cases of 1.0, of #232 [Epic] Foundation and architecture.
- **Describes:** CrossTurn 1.0.0 as planned in the issues of milestone `1.0.0`, not the behavior of `v0.3.0`. One use case belongs to 1.1.0 and is marked as such.
- **Diagram:** [Actors and their use cases](../diagrams/use-cases-crossturn-1.0.md).

## How to read this document

Each use case describes one thing a person does with CrossTurn, from where they start to what they see at the end. The owner validates the use cases one by one before anything is built. The CLI prototype (#278), the site prototype (#307), the journey of each harness (#279) and the definition of done of 1.0 (#237) are written from them.

Every use case has the same fields, in the same order:

| Field | What it holds |
| --- | --- |
| Actor | Who does it: the primary actor, and the others who do the same thing. |
| Release | `1.0.0`, or `1.1.0` for what is not part of 1.0. |
| Goal | What the actor wants to have at the end. |
| Starting point | What is true before the first step. |
| Main steps | The main path, numbered. |
| Alternatives | The other paths: variations, refusals and failures. |
| What the actor sees at the end | The observable result. |
| Delivered by | The epics and stories that build it, by number and title. |
| Assumptions to confirm | What the planning does not say yet and this document supposes, for the owner to confirm or correct. |
| Owner's decision | Pending, accepted, changed or rejected, with its date. |

Commands, options and file names are written as the stories write them. They are proposals until the owner accepts the CLI prototype (#278) and the architecture decision (#236); nothing here fixes a name the stories do not give.

## What CrossTurn never does on its own

This rule holds for every use case below, and no step may contradict it.

CrossTurn never merges a pull request, deploys, publishes a package, a release or a site, creates a tag, or changes an outside service on its own. Where a flow reaches one of these points, the step names who does it:

- **A person does it:** reviewing and merging a pull request, deploying, creating a tag, approving a publication, changing a setting of GitHub, of the package registry or of the hosting provider, creating a project board, committing the files the CLI wrote.
- **An agent does it only with the user's recorded authorization for that action:** committing, pushing the task branch and opening the pull request of a task, creating the task's issue, moving its item on the board, and posting the evidence comments. Without that authorization the agent proposes them and waits.
- **The CLI changes only the user's machine or the repository's working tree.** It removes only what CrossTurn installed, backs up anything it replaces, and writes a settings file or a project instruction file only when the user runs `crossturn config set` or `crossturn init`. It commits nothing, creates no issue, board or external service, and sends no telemetry and no project content.
- **Project content goes to another AI provider** only in a project the user allowed, by a line the user wrote. No agent edits the settings file or runs the command that changes it.

## Actors

| Id | Short name | Who it is |
| --- | --- | --- |
| A1 | Newcomer | A person new to CrossTurn, with one or more of the supported harnesses on their machine and nothing of CrossTurn installed. Once installed, this is the regular user of every day. |
| A2 | Upgrader | A person who has `v0.3.0` installed, by links to a checkout and under the old name. After the upgrade (UC-15) this person is a regular user and does everything A1 does. |
| A3 | Team | A team that adopts CrossTurn in an existing project: the member who sets it up in the repository, and the teammates who use it afterwards. |
| A4 | Contributor | A person who proposes a change to CrossTurn itself. |
| A5 | Visitor | A person who reaches the site, with or without CrossTurn installed. |

The three supported harnesses are Claude Code, Codex and Antigravity, at the same level of support. "Harness" below always means one of the three.

The owner of CrossTurn, as the maintainer who releases and publishes it, is not an actor of this document: see [Not written as use cases](#not-written-as-use-cases).

## Overview

**P** marks the primary actor and **S** an actor who does the same thing, with the differences noted in the use case. The diagram draws one link for each P and each S. A2 is marked only where coming from `v0.3.0` makes a difference; after UC-15 this person is A1.

| Id | Use case | Release | A1 Newcomer | A2 Upgrader | A3 Team | A4 Contributor | A5 Visitor |
| --- | --- | --- | --- | --- | --- | --- | --- |
| UC-01 | Install globally | 1.0.0 | P | | | | |
| UC-02 | Install in a project | 1.0.0 | | | P | | |
| UC-03 | Join a project that uses CrossTurn | 1.0.0 | | | P | | |
| UC-04 | Check the installation | 1.0.0 | P | S | S | | |
| UC-05 | Prepare a project | 1.0.0 | P | | S | | |
| UC-06 | Run a task in the full mode | 1.0.0 | P | | S | | |
| UC-07 | Run a small change in the fast mode | 1.0.0 | P | | S | | |
| UC-08 | Assign roles to harnesses | 1.0.0 | P | S | S | | |
| UC-09 | Read the evidence of a task | 1.0.0 | S | | P | | |
| UC-10 | Read the metrics report | 1.0.0 | S | | P | | |
| UC-11 | View and change the configuration | 1.0.0 | P | S | S | | |
| UC-12 | Choose the language the agents write in | 1.0.0 | P | | S | | |
| UC-13 | Override an issue template | 1.0.0 | | | P | | |
| UC-14 | Update CrossTurn | 1.0.0 | P | | S | | |
| UC-15 | Upgrade from `v0.3.0` | 1.0.0 | | P | | | |
| UC-16 | Remove CrossTurn | 1.0.0 | P | | S | | |
| UC-17 | Discover CrossTurn on the site | 1.0.0 | | | | | P |
| UC-18 | Find and read the documentation on the site | 1.0.0 | S | | | | P |
| UC-19 | Contribute a change to CrossTurn | 1.0.0 | | | | P | |
| UC-20 | Use CrossTurn inside Orca | **1.1.0, not part of 1.0** | P | | | | |

## Use cases

### UC-01 Install globally

- **Actor:** A1 Newcomer.
- **Release:** 1.0.0.
- **Goal:** have CrossTurn's roles, skills and rules available in every project on this machine, for the harnesses the actor uses.
- **Starting point:** a machine with macOS, Linux or Windows through WSL, at least one of the three harnesses installed, and nothing of CrossTurn installed.

**Main steps**

1. The actor runs `npx crossturn install --global`, without cloning a repository.
2. The CLI checks the prerequisites and, when one is missing, explains it before changing anything.
3. With no harness named, the CLI detects the installed harnesses and asks which ones to install for, among Claude Code, Codex and Antigravity.
4. The CLI installs versioned copies of everything the toolkit manages, only inside the actor's home, and keeps a backup of anything it replaces.
5. The CLI shows what it installed, for which harnesses, and the next step.
6. The actor confirms the result with `crossturn status` (UC-04).

**Alternatives**

- **On each harness.** The same command serves the three harnesses; a step that differs between them is shown with the reason in the journey of each harness (#279). The Antigravity part is provisional until its spike (#271) is done.
- **See before changing.** `--dry-run` lists what would be done and changes nothing.
- **Without questions.** With `--yes` and no harness named, the CLI stops with the list of options.
- **Run again.** The command is idempotent: a second run changes nothing that is already right.
- **Unknown file at a destination.** It is moved to a backup, never deleted.
- **Symlinked parent directory.** The CLI refuses and says why.
- **Native Windows.** Refused with a clear message that points to WSL.
- **Plain output.** In CI, without color support or when asked, the output is plain text.
- **`v0.3.0` already installed.** The actor is an Upgrader: see UC-15.

**What the actor sees at the end**

The version installed, the list of installed items per harness with their state, where the backups are, and what to do next: prepare a project (UC-05) and run a first task (UC-06). The personal settings file and the harness's own configuration were not touched beyond what is documented.

**Delivered by**

- #276 [Epic] Distribution and DX: #277 Decide the distribution model; #278 Prototype the CLI; #279 Design the setup and usage journey for each harness; #280 Build the `crossturn` CLI: base, `install` and `help`; #324 Add `update`, `uninstall` and `status` to the CLI, for the `status` step; #286 Publish the package on npm with provenance.
- #270 [Epic] Harnesses: #271 Evaluate Antigravity as a full harness; #272 Build the Antigravity adapter; #273 Prove parity across the three harnesses.

**Assumptions to confirm**

1. The package and the command are both named `crossturn` and run through `npx`; #277 and #236 confirm the names.
2. Adding a harness later is done by running the same command again and naming it. No story says so: see [G-1](#for-the-owner-to-decide).

**Owner's decision:** Pending.

### UC-02 Install in a project

- **Actor:** A3 Team, the member who sets it up.
- **Release:** 1.0.0.
- **Goal:** have CrossTurn inside the repository, versioned with it, so that everyone on the team runs the same version without each one setting up a machine.
- **Starting point:** an existing repository of the team, and a member with at least one harness installed.

**Main steps**

1. In the repository, the member runs `crossturn install --project`; with neither `--project` nor `--global`, the CLI asks which scope.
2. The member chooses the harnesses the team uses.
3. The CLI writes the managed content inside the repository, in the project directories that each chosen harness reads.
4. The CLI writes a lock file in the repository with the CrossTurn version, the harnesses and the checksum of each managed file.
5. The CLI lists the files it wrote, for the member to commit. It commits nothing.
6. The member commits the files and opens a pull request; the team reviews and merges it like any other change.

**Alternatives**

- **See before changing.** `--dry-run` lists what would be written.
- **Name clash.** When a managed file would take the place of the project's own instruction file, rule or agent, the CLI stops and lists the clashes; it never overwrites them.
- **Both scopes on one machine.** When a member also has a global installation, the project one prevails for that repository, and `status` shows which is in effect and why.
- **Nothing personal.** No home path, user name or personal setting is written inside the repository.
- **Prepare the project in the same sitting.** `crossturn init` (UC-05) offers to run this installation.

**What the actor sees at the end**

The list of files written, the lock file, and the reminder that committing is the member's step. After the merge, every teammate who pulls the repository has the same version (UC-03).

**Delivered by**

- #276 [Epic] Distribution and DX: #281 Install CrossTurn inside a project; #280 Build the `crossturn` CLI: base, `install` and `help`; #324 Add `update`, `uninstall` and `status` to the CLI, for `status` with both scopes; #279 Design the setup and usage journey for each harness; #278 Prototype the CLI.
- #296 [Epic] Documentation: #303 Write the team adoption guide.

**Assumptions to confirm**

1. Who on the team installs, what is committed and how an update is reviewed are defined in the journey (#279); this use case supposes one member installs and the others only pull.
2. The name and the place of the lock file are not defined yet (#236).

**Owner's decision:** Pending.

### UC-03 Join a project that uses CrossTurn

- **Actor:** A3 Team, a teammate.
- **Release:** 1.0.0.
- **Goal:** start working in a repository that already has CrossTurn installed, with the same version as the rest of the team.
- **Starting point:** a repository with the project installation merged (UC-02), and a teammate with one of the team's harnesses installed and logged in.

**Main steps**

1. The teammate clones or pulls the repository.
2. The teammate runs one command that checks the lock file against the files and reports any difference.
3. The teammate runs `crossturn status` and sees that the project scope is in effect for this repository, and why.
4. The teammate opens a session of the harness in the repository and runs a task (UC-06 or UC-07).

**Alternatives**

- **A difference is reported.** The command lists each file that differs from the lock file; it changes nothing.
- **A global installation of another version.** The project one prevails for this repository; the teammate's global installation stays as it is for other projects.
- **A harness the team did not install for.** The teammate asks the team to add it to the project installation (UC-02); nothing is installed in the repository without a pull request.

**What the actor sees at the end**

One line per managed file with its state against the lock file, the scope in effect, and a harness session that loads the team's version of the roles.

**Delivered by**

- #276 [Epic] Distribution and DX: #281 Install CrossTurn inside a project; #324 Add `update`, `uninstall` and `status` to the CLI, for the `status` step; #282 Add `crossturn doctor`, with integrity of the installed content; #279 Design the setup and usage journey for each harness.
- #296 [Epic] Documentation: #303 Write the team adoption guide.

**Assumptions to confirm**

1. The "one command" of step 2 is `status` or `doctor` in the project scope; #281 does not name it.
2. A teammate needs nothing of CrossTurn installed globally to work in the repository, only the harness and, to check the files, the CLI through `npx`.
3. A teammate's personal settings (UC-11) stay personal and optional.

**Owner's decision:** Pending.

### UC-04 Check the installation

- **Actor:** A1 Newcomer. Also A2 Upgrader, after the migration, and A3 Team, in the project scope.
- **Release:** 1.0.0.
- **Goal:** know what is installed, whether it is healthy, and what to do when it is not, without debugging by hand.
- **Starting point:** CrossTurn installed in the global scope, the project scope or both.

**Main steps**

1. The actor runs `crossturn status` and sees the version and the state of each installed item, with the scope each one belongs to.
2. The actor runs `crossturn doctor`.
3. `doctor` checks the prerequisites, each chosen harness (installed, logged in, able to load the roles), the installed items against their recorded checksums, and the permissions of the settings file.
4. `doctor` prints one line per item with `ok`, `warning` or `error` and what to do, and says where the log of the CLI is.
5. The actor follows the instructions by hand and runs `doctor` again.

**Alternatives**

- **An item edited by the actor.** It is reported as `modified` and preserved, never overwritten without a backup.
- **For tools.** `--json` gives the same result in a format a tool reads.
- **A failure of the CLI itself.** `--verbose` prints the log entries on the terminal; the log has the level, time, command, result and duration, with no configuration values, file contents or project paths.
- **Unknown command.** The CLI suggests the closest one; `help` and `--help` show the usage, the options and one example.

**What the actor sees at the end**

A list in which every line is `ok`, or the exact item that is not, with the action that fixes it. `doctor` changed nothing, printed no value of the settings file, and sent no telemetry and no project content.

**Delivered by**

- #276 [Epic] Distribution and DX: #324 Add `update`, `uninstall` and `status` to the CLI; #280 Build the `crossturn` CLI: base, `install` and `help`, for `help` and the unknown command; #282 Add `crossturn doctor`, with integrity of the installed content; #288 Write logs of the CLI; #281 Install CrossTurn inside a project; #278 Prototype the CLI.

**Assumptions to confirm**

1. Fixing a problem is always the actor's step: automatic repair is out of scope of #282, and is marked out of 1.0 in [G-4](#for-the-owner-to-decide).

**Owner's decision:** Pending.

### UC-05 Prepare a project

- **Actor:** A1 Newcomer. Also A3 Team, for the team's repository.
- **Release:** 1.0.0.
- **Goal:** make the agents know the project's stack, commands and conventions from the first task.
- **Starting point:** CrossTurn installed (UC-01 or UC-02) and a repository, with or without instruction files of its own.

**Main steps**

1. In the repository, the actor runs `crossturn init`.
2. `init` asks the minimum: the stack, the validation commands, the language, the branching model and whether evidence comments are on.
3. `init` shows what it will write before writing.
4. The actor confirms, and `init` creates the project instruction files for the chosen harnesses from the templates.
5. `init` offers to install CrossTurn inside the repository (UC-02).
6. The actor reviews the files and commits them. `init` commits nothing.

**Alternatives**

- **See before changing.** `--dry-run` shows the files and changes nothing.
- **Instruction files already exist.** `init` proposes only what is missing and never overwrites.
- **Without questions.** With `--yes`, `init` uses the detected values and the defaults, and lists what it assumed.
- **Nothing outside the repository.** `init` creates no issue, no board and no external service. A project board, when the team wants one, is created by a person.

**What the actor sees at the end**

The project instruction files in the repository, the list of what was written or assumed, and the next step: run a first task (UC-06).

**Delivered by**

- #276 [Epic] Distribution and DX: #283 Add `crossturn init` to set up a project; #284 Add `crossturn config` and the language setting; #279 Design the setup and usage journey for each harness; #278 Prototype the CLI.
- #232 [Epic] Foundation and architecture: #235 Adopt the `develop` and `release/x.y.z` branches, for the branching model a project declares.
- #296 [Epic] Documentation: #304 Create the guided example, whose files are what `init` generates.

**Assumptions to confirm**

1. `init` does not ask about issue templates or about the assignment of roles to harnesses; those are UC-13 and UC-08.

**Owner's decision:** Pending.

### UC-06 Run a task in the full mode

- **Actor:** A1 Newcomer, as a regular user. Also A3 Team.
- **Release:** 1.0.0.
- **Goal:** get a change designed, implemented, independently reviewed and tested by the team of agents, delivered as a pull request that a person can review from the issue alone.
- **Starting point:** a prepared project (UC-05), a harness session open in it, and a change to make, preferably described in an issue.

**Main steps**

1. The actor asks the main agent for the change, naming the issue when there is one.
2. The main agent starts the planning roles the request needs: `po` for a broad goal, `analyst` for requirements, `architect` and its reviewer for a technical decision, `ux` and `designer` for screens and identity.
3. The actor answers the blocking questions and confirms the acceptance criteria, the decision and the design.
4. `dev` implements on a task branch, test first, and runs the checks.
5. `dev-reviewer` reviews the diff, once per review that applies, and `qa` verifies against the acceptance criteria; findings go back to `dev` until none is material.
6. With the actor's delivery authorization, `dev` commits, pushes the task branch and opens the pull request to the branch the project's branching model names; without it, the commits are proposed and wait.
7. Within the same authorization, the main agent posts the development and the test evidence as comments on the issue (UC-09).
8. The main agent gives the final report: what changed, what was verified and what was only reported.
9. A person reviews and merges the pull request. Deploying, when there is something to deploy, is also a person's action.

**Alternatives**

- **First task of a newcomer.** The guided example shows the same flow on a small synthetic project, from the issue to the pull request; the quickstart aims at a first finished task in 30 minutes.
- **On each harness.** The same flow runs from Claude Code, Codex or Antigravity; what a harness enforces only by instruction is marked in the parity matrix.
- **Roles on other harnesses.** When roles are assigned to other harnesses (UC-08), the report says which harness ran each role.
- **No issue.** The same evidence goes into the pull request description.
- **Evidence turned off.** A project that turned evidence off by its line in the project's instructions gets no comments.
- **The actor is not available for a blocking question.** The questions are recorded, only the slices they do not block continue, and the report says so.
- **A change with an interface.** `qa` captures screenshots at a phone width and a desktop width for the UX review; they stay out of Git.
- **A small change.** It may run in the fast mode (UC-07).

**What the actor sees at the end**

An open pull request, the issue with the two evidence comments, the item on the board waiting for the human review, and a final report. Nothing was merged or deployed.

**Delivered by**

- #255 [Epic] Content review: #256 Map the full cycle: phases, roles, skills, artifacts and gaps; #257 Decide the continuity of every agent, skill, rule and engine; #258 Finish the role restructure; #259 Add the `backlog` skill with the issue templates; #260 Post development and test evidence on the issues; #262 Slim the always-loaded context and lock its size; #265 Capture interface screenshots on phone and desktop for the UX review.
- #270 [Epic] Harnesses: #273 Prove parity across the three harnesses.
- #232 [Epic] Foundation and architecture: #235 Adopt the `develop` and `release/x.y.z` branches.
- #276 [Epic] Distribution and DX: #279 Design the setup and usage journey for each harness.
- #296 [Epic] Documentation: #297 Define the information architecture of the documentation, for the quickstart; #304 Create the guided example.

**Assumptions to confirm**

1. The roles named are the ones the planning keeps as agents; the final list comes from #257 and #258.
2. The delivery authorization is given per task or by the project's adopted workflow, as today.
3. The studies of the Studies epic (#243 to #254) may change the phases or the roles; this use case is then updated in the same pull request.

**Owner's decision:** Pending.

### UC-07 Run a small change in the fast mode

- **Actor:** A1 Newcomer, as a regular user. Also A3 Team.
- **Release:** 1.0.0.
- **Goal:** deliver a simple fix with fewer agents, without giving up tests, independent review and `qa`.
- **Starting point:** a prepared project, a harness session open in it, and a change that alters at most 50 lines in at most 3 files and comes with a test.

**Main steps**

1. The actor asks the main agent for the change.
2. The main agent checks the criteria of the fast mode: the size, the test, and that the change touches none of the forbidden areas.
3. `dev` implements the change with its test.
4. One reviewer reviews the diff, and `qa` verifies it.
5. The delivery and the evidence comments follow as in the full mode (UC-06, steps 6 and 7).
6. The final report says "fast mode" and which criterion justified it.
7. A person reviews and merges the pull request.

**Alternatives**

- **Forbidden areas.** A change that touches authentication or authorization, secrets, personal data, schema or migrations, external contracts, user interface or dependencies runs in the full mode.
- **A criterion fails, or there is doubt.** The full mode applies.
- **The actor asks for the full mode.** That prevails.
- **The change grows.** When it passes the limits while being made, it continues in the full mode.

**What the actor sees at the end**

The same as in the full mode, with fewer roles in the report: no planning roles and no specialized reviews. `qa` ran, the tests, the changelog and the Git workflow were kept, and the report names the fast mode and its reason.

**Delivered by**

- #255 [Epic] Content review: #263 Define the fast mode for small changes; #260 Post development and test evidence on the issues; #262 Slim the always-loaded context and lock its size.

**Assumptions to confirm**

1. The main agent chooses the fast mode when every criterion holds; the actor may ask for it, but cannot force it when a criterion fails.
2. "The change grows" is not written in #263; it follows from "when a criterion fails or there is doubt, the full flow applies".

**Owner's decision:** Pending.

### UC-08 Assign roles to harnesses

- **Actor:** A1 Newcomer, as a regular user. Also A2 Upgrader, who had the second validation configured, and A3 Team, for the project's own assignment.
- **Release:** 1.0.0.
- **Goal:** choose which harness runs each role, for example `dev` on Claude Code, the reviewers on Codex and `qa` on Antigravity, so that a different AI checks the work.
- **Starting point:** CrossTurn installed for two or more harnesses, each installed and logged in.

**Main steps**

1. The actor confirms with `crossturn doctor` that each harness is installed, logged in and able to load the roles.
2. The actor writes the assignment in the personal settings: for each role or phase, one harness with an optional model and effort and, for the review and testing roles, an optional second harness that validates the result.
3. For each project whose content may go to another provider, the actor allows it by a line the actor writes.
4. The actor runs `crossturn config check`, which validates the assignment.
5. The actor runs a task (UC-06 or UC-07) from any of the three harnesses; the main agent runs each assigned role on its harness, without an interface, and receives the role's report in the same format.
6. The report of the task and the evidence comments say which harness ran each role.

**Alternatives**

- **No assignment.** Every role runs on the harness of the session.
- **A project's own assignment.** A team writes it in the project's instructions, and it prevails over the personal one.
- **The assigned harness is unavailable.** The task stops and asks the actor, saying which harness failed and why. One settings line makes this case run the role on the harness of the session instead, with a prominent note in the report.
- **A role hangs on another harness.** A time limit stops it, and the failure is reported, never treated as approval.
- **A wrong assignment.** A harness that is not enabled or an unknown role makes the settings check fail, with the line and the reason.
- **A read-only role.** It runs read-only on the other harness too, enforced by the tool where the tool allows it and declared as instruction-only where it does not.
- **A settings file of `v0.3.0`.** Its phase lines and second validation lines are still read as the equivalent assignment (UC-15).

**What the actor sees at the end**

A task whose report names the harness of each role, with the review or the tests done by a different AI from the one that implemented. No agent edited the settings file, and no content left a project the actor did not allow.

**Delivered by**

- #270 [Epic] Harnesses: #274 Assign a harness to each role; #275 Migrate the users of the current second validation; #272 Build the Antigravity adapter; #273 Prove parity across the three harnesses.
- #276 [Epic] Distribution and DX: #284 Add `crossturn config` and the language setting; #282 Add `crossturn doctor`, with integrity of the installed content.
- #296 [Epic] Documentation: #303 Write the team adoption guide.

**Assumptions to confirm**

1. The actor writes the assignment by hand, with `config edit` or with `config set`; the names of the settings are not defined yet.
2. When a role is assigned to another provider in a project that is not allowed, the task stops and asks, as for an unavailable harness. #274 says only that the content is not sent.

**Owner's decision:** Pending.

### UC-09 Read the evidence of a task

- **Actor:** A3 Team, whoever reviews a delivery. Also A1 Newcomer, as a regular user.
- **Release:** 1.0.0.
- **Goal:** review a delivery from the issue alone: what was built, what was tested and with what result.
- **Starting point:** a task with an issue, delivered as in UC-06 or UC-07, in a project with evidence on.

**Main steps**

1. The actor opens the issue of the task.
2. The actor reads the development evidence comment: what changed in one to three lines, the pull request and the commits, the acceptance criteria covered by number, the time spent in hours by `dev` and by each reviewer, and which harness ran each role.
3. The actor reads the test evidence comment: what ran and the result, the coverage when measured, pass or fail per acceptance criterion, each bug found with its type (`main`, `alternative`, `exception` or `scope`), severity and resolution, and the time spent in hours.
4. The actor follows the link to the pull request, reviews it and decides whether to merge. The merge is the actor's action.

**Alternatives**

- **No issue.** The same evidence is in the pull request description.
- **Evidence turned off.** The project turned it off by its line in the project's instructions, and there are no comments.
- **A comment is missing.** The definition of done of the story is not met without both comments.

**What the actor sees at the end**

Two comments in the same shape on every issue, enough to judge the delivery, with no secret, personal data, file content or text copied from the code.

**Delivered by**

- #255 [Epic] Content review: #260 Post development and test evidence on the issues; #259 Add the `backlog` skill with the issue templates, for the evidence template.
- #270 [Epic] Harnesses: #274 Assign a harness to each role, for the harness of each role in the evidence.

**Assumptions to confirm**

1. The comments are written in the language configured for the project (UC-12).

**Owner's decision:** Pending.

### UC-10 Read the metrics report

- **Actor:** A3 Team, whoever follows the process. Also A1 Newcomer, as a regular user.
- **Release:** 1.0.0.
- **Goal:** follow the process with three numbers, without maintaining a measurement instrument: the bugs `qa` found by type, the estimates and the time spent.
- **Starting point:** a project whose stories carry an estimate in hours in the issue and the evidence comments of UC-09.

**Main steps**

1. The actor exports the issues of the project. The export is run by the actor.
2. The actor runs one command over the export.
3. The command writes a report with: the bugs found by `qa` per type and severity; the estimated against the spent hours, per story and per role; and the stories with no estimate or no evidence, counted and listed.
4. The actor reads the report.

**Alternatives**

- **Evidence turned off.** The report is empty and says why.
- **A malformed evidence comment.** It is counted as invalid and listed, never guessed.
- **Comments from other accounts.** The report reads only the comments of the accounts the actor trusts.

**What the actor sees at the end**

A report with only numbers, categories and issue numbers, produced from the issues alone, with no network use beyond the export the actor ran. Nothing is published.

**Delivered by**

- #255 [Epic] Content review: #261 Reduce the process metrics to bugs by type, estimates and time spent; #260 Post development and test evidence on the issues; #259 Add the `backlog` skill with the issue templates.

**Assumptions to confirm**

1. The name of the command, and whether it is a command of the `crossturn` CLI, are not defined: the CLI prototype (#278) lists `install`, `update`, `uninstall`, `status`, `help`, `doctor`, `init` and `config` only.
2. How the export is made and how the trusted accounts are named are not defined in #261.

**Owner's decision:** Pending.

### UC-11 View and change the configuration

- **Actor:** A1 Newcomer, as a regular user. Also A2 Upgrader and A3 Team.
- **Release:** 1.0.0.
- **Goal:** see the configuration in effect, know where each value comes from, and change one setting safely.
- **Starting point:** CrossTurn installed; a personal settings file may or may not exist.

**Main steps**

1. The actor runs `crossturn config` and sees the effective configuration with the origin of each value: default, personal file or project instructions.
2. The actor runs `crossturn config get` to read one setting.
3. The actor runs `crossturn config set` to write one setting, with `--global` for the personal file or `--project` for the project, in the manner of `git config`.
4. The CLI validates the value before writing, keeps a backup of the previous file, keeps its permissions and leaves the rest of the file as it was.
5. The actor runs `crossturn config check`, which validates the configuration.

**Alternatives**

- **Edit by hand.** `config path` prints where the file is, and `config edit` opens it in the actor's editor.
- **An invalid value.** It is refused with the reason, and nothing is written.
- **An error in the file.** `config check` gives the line and the reason of each error.
- **The list of projects allowed to send content to another provider.** `config set` adds and removes a project, and asks for a confirmation in an interactive terminal.
- **An agent.** No role runs `config set`; the always-loaded instructions forbid it, and an agent run has no interactive terminal to confirm.
- **A project setting.** A value written with `--project` changes a file of the repository, which the actor commits.

**What the actor sees at the end**

The new value in `crossturn config`, with its origin, and a backup of the previous file. `config` printed nothing from outside the configuration.

**Delivered by**

- #276 [Epic] Distribution and DX: #284 Add `crossturn config` and the language setting; #279 Design the setup and usage journey for each harness, which defines the settings, where each lives and its default; #278 Prototype the CLI.
- #232 [Epic] Foundation and architecture: #239 Rebrand the toolkit to CrossTurn, for the name and the path of the settings file.

**Assumptions to confirm**

1. The list of settings, their names and their defaults come from the journey (#279); none is named here.

**Owner's decision:** Pending.

### UC-12 Choose the language the agents write in

- **Actor:** A1 Newcomer, as a regular user. Also A3 Team, for the project's value.
- **Release:** 1.0.0.
- **Goal:** have issues, comments, pull request descriptions and documents come out in the language of the actor or of the team.
- **Starting point:** CrossTurn installed; with no language set, the agents write in English.

**Main steps**

1. The actor sets the language in the personal file as the personal default, with `crossturn config set --global`.
2. A team sets the language of a project in the project's instructions, with `crossturn config set --project` or when `crossturn init` asks for it; the project's value prevails over the personal one.
3. The actor runs a task (UC-06 or UC-07).
4. The agents write the issues, the comments, the pull request descriptions and the documents in the configured language.

**Alternatives**

- **Neither is set.** The language is English.
- **Commit messages and code comments.** They follow the convention the project already has, and the CrossTurn default when the project has none; the language setting does not change them.
- **A language code the toolkit does not know.** It is accepted and passed to the agents as given, with a notice from `config check`.
- **Issue templates.** The templates keep their section names in the configured language when a translation exists, and in English otherwise.
- **The documentation of CrossTurn itself.** It stays in English; only the site is translated (UC-17).

**What the actor sees at the end**

The next issue, comment, pull request description and document written in the chosen language, and `crossturn config` showing the language with its origin.

**Delivered by**

- #276 [Epic] Distribution and DX: #284 Add `crossturn config` and the language setting; #283 Add `crossturn init` to set up a project.
- #255 [Epic] Content review: #259 Add the `backlog` skill with the issue templates.

**Assumptions to confirm**

1. 1.0 ships the issue templates with English section names only. No story says which translations exist: see [G-2](#for-the-owner-to-decide).

**Owner's decision:** Pending.

### UC-13 Override an issue template

- **Actor:** A3 Team.
- **Release:** 1.0.0.
- **Goal:** have every issue of the project written in the team's own format instead of the CrossTurn default.
- **Starting point:** a prepared project (UC-05). `po` writes epics, stories, bugs, tasks, spikes and evidence in the default templates of the `backlog` skill.

**Main steps**

1. The team writes its own template file for one type: epic, story, bug, task, spike or evidence.
2. The team names that file in a line of the project's instructions, and commits both.
3. The actor asks for stories or a backlog; `po` writes them in the team's template for that type.
4. The main agent creates the issues from them, with the actor's authorization.

**Alternatives**

- **Order of precedence.** The line in the project's instructions comes first, then the project's own issue forms, then the CrossTurn default.
- **One type at a time.** A template replaces the whole file of its type; the other types keep their source.
- **A story template without the essentials.** When the team's story template lacks the story sentence or the numbered acceptance criteria, `po` reports it and does not write.
- **Language.** The issues are written in the language configured for the project (UC-12).

**What the actor sees at the end**

New issues in the team's format for the overridden type, and in the default format for the others.

**Delivered by**

- #255 [Epic] Content review: #259 Add the `backlog` skill with the issue templates; #260 Post development and test evidence on the issues, for the evidence template.
- #296 [Epic] Documentation: #303 Write the team adoption guide, which shows how a team sets its own conventions.

**Assumptions to confirm**

1. The wording of the line in the project's instructions is not defined in #259.
2. A team that overrides the evidence template keeps what the metrics report needs (UC-10); a template that drops it makes the report list those comments as invalid.

**Owner's decision:** Pending.

### UC-14 Update CrossTurn

- **Actor:** A1 Newcomer, as a regular user. Also A3 Team, in the project scope.
- **Release:** 1.0.0.
- **Goal:** move an installation to the published version without losing what the actor changed.
- **Starting point:** CrossTurn installed by the CLI, in the global scope, the project scope or both, in a version older than the published one.

**Main steps**

1. The actor reads the Upgrade section of the changelog for the new version.
2. The actor runs `crossturn update --dry-run` and sees what would change.
3. The actor runs `crossturn update` for the scope to update.
4. The CLI brings the published version, keeps a backup of what it replaces, and says which scope each item belongs to.
5. The actor confirms the result with `crossturn status`.

**Alternatives**

- **An item the actor edited, global scope.** It is preserved and reported, never overwritten without a backup.
- **A managed file the team edited, project scope.** It is preserved, reported as modified, and the new version is written beside it for the team to merge.
- **Project scope.** The CLI updates the lock file and lists the files for the member to commit; the team reviews the update in a pull request and a person merges it.
- **Already up to date.** The command changes nothing and says so.
- **Coming from `v0.3.0`.** See UC-15.

**What the actor sees at the end**

The new version in `crossturn status`, the list of what changed and what was preserved, and where the backups are. The personal settings file was not touched.

**Delivered by**

- #276 [Epic] Distribution and DX: #324 Add `update`, `uninstall` and `status` to the CLI; #280 Build the `crossturn` CLI: base, `install` and `help`, for the base it shares; #281 Install CrossTurn inside a project; #286 Publish the package on npm with provenance; #278 Prototype the CLI.
- #296 [Epic] Documentation: #300 Standardize the changelog and keep it up to date by a check.

**Assumptions to confirm**

1. The actor learns that a new version exists from the changelog, the releases or the site. No story makes the CLI say so: see [G-3](#for-the-owner-to-decide).

**Owner's decision:** Pending.

### UC-15 Upgrade from `v0.3.0`

- **Actor:** A2 Upgrader.
- **Release:** 1.0.0.
- **Goal:** move from the installation by links to a checkout, under the old name, to the CLI, with one safe command, losing nothing and without ending with two installations.
- **Starting point:** a machine with `v0.3.0` installed by links to a checkout, a personal settings file at the path of the old name, possibly with phase lines and second validation lines.

**Main steps**

1. The actor reads the Upgrade notes of 1.0.0.
2. The actor runs the CLI; it detects the links to a checkout of the toolkit and offers the migration, with `--dry-run` to see it first.
3. The actor accepts. The CLI removes only the exact managed links, installs the new copies, keeps the backups and leaves the settings file where it is.
4. The toolkit finds the settings file at the old path until the actor moves it, and tells the actor what to do by hand.
5. The actor runs `crossturn config check`, which prints, for each old phase line and second validation line, the new line that replaces it.
6. The actor applies the new lines by hand or with `crossturn config set`.
7. The actor confirms the result with `crossturn status` and `crossturn doctor` (UC-04).

**Alternatives**

- **Items the actor changed.** They are preserved and reported.
- **A link that points somewhere else.** A link that does not point to a toolkit checkout is left untouched and reported.
- **The old settings format.** It keeps being read for the whole 1.x line, and the check says so; the migration never rewrites the settings file on its own.
- **Projects allowed for the second validation.** A project that was allowed stays allowed; one that was not is never allowed by the migration.
- **The retired Notifications section.** A settings file that still has it gets an error that says which lines to delete.
- **A project that set a process metrics mode.** The Upgrade note says what replaces it: evidence comments on by default, with one line to turn them off.
- **A version older than `v0.3.0`.** It is not supported by the migration; the actor updates to `v0.3.0` first.

**What the actor sees at the end**

One installation, made by the CLI, under the CrossTurn name: no link and copy side by side, the settings file where the actor left it, the list of what was migrated, preserved and left untouched, and the lines to change by hand.

**Delivered by**

- #276 [Epic] Distribution and DX: #285 Migrate installations made by symlink to the CLI; #289 Retire the shell installer and the legacy tolerances; #280 Build the `crossturn` CLI: base, `install` and `help`; #324 Add `update`, `uninstall` and `status` to the CLI, for the `status` step; #279 Design the setup and usage journey for each harness.
- #232 [Epic] Foundation and architecture: #233 Publish release 0.3.0, the last one under the old name; #239 Rebrand the toolkit to CrossTurn.
- #270 [Epic] Harnesses: #275 Migrate the users of the current second validation.
- #255 [Epic] Content review: #261 Reduce the process metrics to bugs by type, estimates and time spent; #258 Finish the role restructure, for the retired agents.

**Assumptions to confirm**

1. The migration is offered by `crossturn install`; the planned commands have no `migrate`, and #285 does not name the command.
2. The actor goes from `v0.3.0` straight to 1.0.0 through the CLI. #239 also describes a migration by the shell installer, for a machine that follows the repository before 1.0.0 is published; that path is not a use case of 1.0.
3. The actor's checkout of the repository is left as it is; deleting it afterwards is the actor's choice.

**Owner's decision:** Pending.

### UC-16 Remove CrossTurn

- **Actor:** A1 Newcomer, as a regular user. Also A3 Team, in the project scope.
- **Release:** 1.0.0.
- **Goal:** take CrossTurn off a machine or out of a repository, leaving everything else as it was.
- **Starting point:** CrossTurn installed by the CLI in the global scope, the project scope or both.

**Main steps**

1. The actor runs `crossturn uninstall --dry-run` for the scope to remove and sees what would be removed.
2. The actor runs `crossturn uninstall` for that scope.
3. The CLI removes only what the CLI installed, and says which scope each item belonged to.
4. The actor confirms the result with `crossturn status`.

**Alternatives**

- **Project scope.** The CLI lists the removed files for the member to commit; the team reviews the removal in a pull request and a person merges it.
- **Both scopes.** Removing one leaves the other in effect, and `status` says which.
- **The personal settings file.** It is never read, moved or rewritten by `uninstall`; it stays for the actor to delete.

**What the actor sees at the end**

The list of what was removed and what was left, and a harness that no longer loads CrossTurn's roles in that scope.

**Delivered by**

- #276 [Epic] Distribution and DX: #324 Add `update`, `uninstall` and `status` to the CLI; #280 Build the `crossturn` CLI: base, `install` and `help`, for the base it shares; #281 Install CrossTurn inside a project; #278 Prototype the CLI.

**Assumptions to confirm**

1. An installed item the actor edited is kept and reported, not removed, as `update` does.
2. The project instruction files created by `init` (UC-05) are the project's own and stay; the lock file is removed.
3. The backups kept by earlier commands stay where they are, for the actor to delete.
4. Removing one harness and keeping the others is not described in any story: see [G-1](#for-the-owner-to-decide).

**Owner's decision:** Pending.

### UC-17 Discover CrossTurn on the site

- **Actor:** A5 Visitor.
- **Release:** 1.0.0.
- **Goal:** understand in a minute what CrossTurn is and decide whether to try it, without reading a repository.
- **Starting point:** a browser, on a phone or a desktop, at `crossturn.ai`; `crossturn.dev` redirects to it, keeping the path.

**Main steps**

1. The visitor opens the home page and reads the tagline, "Independent review for AI-written code".
2. The visitor sees the flow of the team and the page that explains the team and its roles.
3. The visitor switches the language among English, Spanish and Portuguese, and stays on the same page.
4. The visitor copies the install command, or follows the link to the quickstart (UC-18).
5. The visitor follows the links to GitHub, the releases and the roadmap to see what 1.0 includes and what comes later.

**Alternatives**

- **First visit.** The site follows the browser's language, without forcing a redirect on a direct link.
- **Spanish or Portuguese.** The home page exists in the three languages; a page that exists only in English shows a notice in the visitor's language and stays reachable.
- **From the repository.** A visitor who starts at the README finds the same message and a link to the site.
- **Light or dark, reduced motion.** The site has both themes and respects reduced motion.
- **Later items.** The roadmap shows what is left for later, such as the integrations of 1.1.0, with one line of reason each.

**What the actor sees at the end**

What CrossTurn is, how the team works, the command that installs it and where the documentation starts, in the visitor's language on the home page; a page that exists only in English shows a notice in that language. The site set no cookie that needs consent and loaded no third-party tracker.

**Delivered by**

- #305 [Epic] Identity and site: #307 Prototype the site; #309 Build the site: base and home page; #310 Add Spanish and Portuguese to the site; #311 Publish the site at crossturn.ai; #306 Draw more logo options.
- #242 [Epic] Studies: #249 Study the game feel of varlock.dev for the site and the CLI.
- #296 [Epic] Documentation: #298 Turn the README into a showcase.
- #232 [Epic] Foundation and architecture: #238 Publish the 1.0 roadmap and milestone.

**Assumptions to confirm**

1. The site is published by a workflow only after the owner connected the hosting project, and the domain records are changed by the owner (#311); the visitor's use case starts when the site is live.
2. The page that explains the team and its roles (step 2) is built by #309 through the prototype accepted in #307; no criterion of #309 names the page itself. No story defines its translation: #310 does not list it among the translated pages, so as written it would show in English with a notice.

**Owner's decision:** Pending.

### UC-18 Find and read the documentation on the site

- **Actor:** A5 Visitor. Also A1 Newcomer, as a regular user who looks something up.
- **Release:** 1.0.0.
- **Goal:** find the page that answers a question about installing, using or configuring CrossTurn, and trust that it matches the installed version.
- **Starting point:** the site at `crossturn.ai`, from the home page or from a direct link.

**Main steps**

1. The visitor opens the documentation, whose first page is the quickstart.
2. The visitor follows the quickstart, or the guide of their harness.
3. The visitor searches the documentation for a command or a setting.
4. The visitor opens the page of a CLI command and reads its usage, options, examples and exit codes.
5. The visitor opens the configuration reference and finds a setting, its default and where it lives.
6. The visitor sees which version of CrossTurn the page documents.

**Alternatives**

- **Roles, skills and rules.** Each has a page, generated from the sources.
- **A team.** The guides for teams cover the installation in a project and the first task.
- **Something is wrong with an installation.** The troubleshooting page is built from what `doctor` reports (UC-04).
- **What changed.** The changelog is on the site.
- **Spanish or Portuguese.** The quickstart and the guide of each harness exist in the three languages; a page that exists only in English shows a notice in the visitor's language and stays reachable. Commands, file names and code are never translated.
- **A question the documentation does not answer.** The visitor asks in the repository's Discussions.

**What the actor sees at the end**

The page that answers the question, with the version it documents, the same content the repository has, and a way to ask when it is missing.

**Delivered by**

- #305 [Epic] Identity and site: #307 Prototype the site; #309 Build the site: base and home page; #325 Add the documentation section to the site; #326 Generate the reference pages of the site; #310 Add Spanish and Portuguese to the site; #311 Publish the site at crossturn.ai.
- #296 [Epic] Documentation: #297 Define the information architecture of the documentation; #301 Document every flow with UML diagrams; #302 Generate the reference of roles, skills, rules and commands; #303 Write the team adoption guide; #299 Standardize the contribution guide and the community files, for Discussions; #300 Standardize the changelog and keep it up to date by a check.
- #276 [Epic] Distribution and DX: #279 Design the setup and usage journey for each harness.

**Assumptions to confirm**

1. The site documents the latest published version only; no story asks for a version selector.

**Owner's decision:** Pending.

### UC-19 Contribute a change to CrossTurn

- **Actor:** A4 Contributor.
- **Release:** 1.0.0.
- **Goal:** propose a change to CrossTurn and have it accepted, without a first pull request rejected for a rule the contributor could not have known.
- **Starting point:** a person with a GitHub account and an idea, a fix or a question; CrossTurn may or may not be installed on their machine.

**Main steps**

1. The contributor reads the contribution guide: how to set up, the branching model, the validation, the quality gate, the language rule, the dependency policy and what a pull request needs to be merged.
2. The contributor opens an issue with the issue forms, or picks an existing one.
3. The contributor creates a task branch from `develop` and makes the change with its tests.
4. The contributor runs the validation and the quality gate locally, with the same commands CI runs.
5. The contributor adds a changelog entry under Unreleased when the change is visible to users.
6. The contributor opens a pull request to `develop` with the pull request template: the linked issue, the validation run, the changelog and the evidence.
7. CI runs the checks of the pull request.
8. A maintainer, a person, reviews and merges it.

**Alternatives**

- **No user-visible change.** The contributor declares it in the template, and the changelog check accepts it for the paths listed as not user-visible.
- **A contribution made with an AI agent.** The guide says how it is treated.
- **Without CrossTurn installed.** The contribution is welcome all the same.
- **A question.** It goes to Discussions; the issue forms point there.
- **A vulnerability.** It is reported through GitHub's private vulnerability reporting, as the security policy says, never in a public issue.
- **The quality gate fails.** Its summary shows which check failed and where.

**What the actor sees at the end**

A merged pull request in `develop`, the entry in the changelog, and the change in the next scheduled release, which the owner publishes.

**Delivered by**

- #296 [Epic] Documentation: #299 Standardize the contribution guide and the community files; #300 Standardize the changelog and keep it up to date by a check.
- #232 [Epic] Foundation and architecture: #235 Adopt the `develop` and `release/x.y.z` branches; #240 Restructure the repository to match the target architecture.
- #290 [Epic] CI and quality: #292 Build the quality gate with coverage and the independent checks; #293 Make the test suite fast and stable.
- #255 [Epic] Content review: #259 Add the `backlog` skill with the issue templates, for the issue forms of this repository.
- #266 [Epic] Security: #267 Write the security policy and the threat model.

**Assumptions to confirm**

1. A contributor from outside works from a fork; the guide (#299) says how.

**Owner's decision:** Pending.

### UC-20 Use CrossTurn inside Orca

> **Release 1.1.0. This use case is not part of 1.0.** It is written here because the owner uses Orca from the start and asked for it to be visible; the whole Integrations epic ships after 1.0.0 (decision of 2026-12-25).

- **Actor:** A1 Newcomer, as a regular user who also uses Orca.
- **Release:** 1.1.0.
- **Goal:** run several tasks in parallel in Orca, each with the team's flow, without writing the same session prompt each time.
- **Starting point:** CrossTurn 1.x installed, Orca installed, and a project with issues to work on.

**Main steps**

1. The actor asks, with one command or one request to the main agent, for a task to start in Orca.
2. CrossTurn starts the task in a new Orca worktree with the standard context: the issue, the common rules, the authorizations and the machine rules.
3. The task runs with the team's flow (UC-06 or UC-07).
4. A role assigned to another harness (UC-08) runs as an Orca worker, and its report returns in the same format as any other role.
5. The actor follows each task to its pull request, and a person merges it.

**Alternatives**

- **Orca is not installed.** Nothing of the integration loads, and CrossTurn behaves exactly as without it.
- **A version of Orca the integration does not understand.** It fails with a clear message that names the version it was verified with.
- **Permissions.** A worker never receives more permissions than its role has, and the integration never changes Orca's own configuration, automations or hooks.

**What the actor sees at the end**

One Orca worktree per task, each with its pull request and its evidence, started without a prompt assembled by hand.

**Delivered by**

- #317 [Epic] Integrations (milestone 1.1.0): #318 Evaluate the integration with Orca; #319 Build the integration with Orca.
- Depends on #274 Assign a harness to each role, #280 Build the `crossturn` CLI: base, `install` and `help` and #324 Add `update`, `uninstall` and `status` to the CLI, all of 1.0.0.

**Assumptions to confirm**

1. Every step is provisional: the form of the integration comes from the spike (#318), and the criteria of #319 are detailed from it and confirmed by the owner before the work starts.
2. The two other tools of the Integrations epic (#320, #321, #322) get their use cases when they are chosen.

**Owner's decision:** Pending.

## For the owner to decide

A use case, or a step of one, that no existing story delivers is listed here. Each item is either a proposed story or a mark "out of 1.0"; the owner decides, and no issue is created or changed before that.

| Id | Where | What no story delivers | Proposal | Owner's decision |
| --- | --- | --- | --- | --- |
| G-1 | UC-01, UC-03, UC-16 | Adding one harness to an existing installation, or removing one and keeping the others. #280 installs "for the harnesses the user chooses" and #324 removes "only what the CLI installed"; neither says anything about changing the set afterwards. | **Proposed story:** "Add or remove one harness in an existing installation". As a user, I want to add or remove one harness without reinstalling the others, so that my installation follows the tools I use. Why: a person who starts on one harness and adopts a second one is the case the Harnesses epic exists for. It may instead become criteria of #280, #324 and #281. | Pending |
| G-2 | UC-12 | Which translations of the issue templates' section names ship. #284 says the templates use the configured language "when a translation exists"; no story writes one. | **Proposed story:** "Ship the issue templates in Portuguese and Spanish". As a team that writes in Portuguese or Spanish, I want the section names of the issue templates in my language, so that the whole issue is in one language. Why: the site ships in these two languages. Otherwise **out of 1.0**: English section names only, and a team translates by overriding the template (UC-13). | Pending |
| G-3 | UC-14 | Telling the user that a newer version is published. `status` (#324) shows the installed version only. | **Out of 1.0**, recommended: it adds a network call to the package registry to a read-only command, needs a defined behavior when the user is offline, and adds scope to 1.0. Otherwise a **proposed story:** "Say when a newer version is published". As a user, I want `status` to tell me a newer version exists, so that I do not stay behind without knowing. | Pending |
| G-4 | UC-04 | Repairing an installation automatically. | **Out of 1.0:** already out of scope of #282; `doctor` says what to do and the user does it. | Pending |
| G-5 | UC-01 | Installing on native Windows. | **Out of 1.0:** already decided (2026-12-15); Windows is supported through WSL, and the CLI refuses native Windows with a clear message. | Pending |

## Not written as use cases

These are part of the 1.0 plan and are deliberately not use cases of this document. The owner may ask for any of them to be written.

- **Releasing and publishing CrossTurn** (#286 Publish the package on npm with provenance, #287 Automate versioned releases with notes, #311 Publish the site at crossturn.ai). They are actions of the owner as maintainer, not uses of the product: the owner creates the tag, approves each publication and changes the provider's settings; no agent does.
- **The launch and its announcements** (#312 [Epic] Promotion): the agents prepare, the owner publishes.
- **Using CrossTurn inside the two other tools of the Integrations epic** (#320 to #322): 1.1.0, written when the tools are chosen.
- **Internal work with no step for a user:** the studies (#242), the architecture decision (#236), the restructure (#240, #241), the security work (#268, #269) and the CI work (#291, #294, #295).

## Keeping this document up to date

- When a study of the Studies epic (#243 to #254) or a prototype (#278, #307) changes a use case, this document is updated in the same pull request as the study or the prototype.
- The same holds for the architecture decision (#236), the journey of each harness (#279) and any story whose accepted text changes a step, a command or an option written here.
- A use case changed after the owner accepted it goes back to "Pending" for that use case, and a new line in the decision log records the owner's new decision.
- A new use case takes the next free id; ids are never reused or renumbered, and a rejected use case keeps its id and its text, marked as rejected.
- The diagram of the actors and their use cases is updated in the same pull request as the overview table.

## Owner's decisions

Only the owner decides. Each use case is accepted, changed or rejected, and the result is recorded with its date in two places: the "Owner's decision" line of the use case, which holds the current state, and one new line in the log below, which keeps the history. Lines of the log are added, never edited.

How to record: replace "Pending" in the use case with `Accepted (YYYY-MM-DD)`, `Changed (YYYY-MM-DD): <what changed>` or `Rejected (YYYY-MM-DD): <reason>`, and add the line to the log. The items of [For the owner to decide](#for-the-owner-to-decide) are recorded in their own column and in the log, by their id.

### Decision log

| Use case | Decision | Date | Note |
| --- | --- | --- | --- |
| | | | |

No decision is recorded yet.
