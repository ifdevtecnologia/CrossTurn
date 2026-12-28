# Distribution model for CrossTurn 1.0

- **Status:** Recommendation. The owner chose this model on 2026-12-27. The study becomes final when the pull request that adds it is merged, and #236 records the decision.
- **Date:** written on 2026-12-27; sources read again on 2026-12-28
- **Issue:** [#277](https://github.com/ifdevtecnologia/CrossTurn/issues/277), epic [#276](https://github.com/ifdevtecnologia/CrossTurn/issues/276). Input of [#236](https://github.com/ifdevtecnologia/CrossTurn/issues/236), the target architecture of 1.0.
- **Scope:** how CrossTurn 1.0 is packaged and delivered for Claude Code, Codex and Antigravity. This study builds nothing: nothing was published, registered or bought.
- **Labels:** **[V]** verified by an experiment or command on 2026-12-27; **[C]** checked by command on 2026-12-28; **[D]** documented in an official source, read on 2026-12-28; **[A]** assumption.

Measurements ran on one machine (Ubuntu 26.04, x86_64), with synthetic packages, a temporary home and the system path only (`/bin:/usr/bin`) where the text says "baseline". The experiment files were not kept in the repository, so this document is their only record.

## Recommendation

Keep the CLI and the engines in Python, and deliver without a registry in 1.0. Each release is an immutable GitHub Release with a build attestation, carrying a self-installing archive.

| | |
|---|---|
| Package name | `crossturn`, on any registry used later |
| CLI name | `crossturn` |
| Language | Python for the CLI and the engines, standard library only |
| Channel | GitHub Releases of `ifdevtecnologia/CrossTurn` |
| Release assets | `crossturn.pyz` and `SHA256SUMS` |
| Install | `curl -fsSLO https://github.com/ifdevtecnologia/CrossTurn/releases/latest/download/crossturn.pyz && python3 -I -S -B crossturn.pyz install --global` |
| Update | `crossturn update` |
| npm, PyPI, crates.io, Homebrew, plugins | None in 1.0 |

The install address works only from `v1.0.0`: until then `/releases/latest` names `v0.3.0`, which has no assets, and the download returns 404 [C]. Documentation of a release candidate uses the address of its tag.

**Why.** Against PyPI, the runner-up, the choice is one trade: nothing to install beyond `curl` and `python3`, against owning the update code.

1. The one machine measured, on Linux, has `curl` and `python3` and has neither uv nor pipx, one of which PyPI needs first [C].
2. The code the project takes on is bounded: [nine rules](#self-update-and-uninstall), an estimated 300 to 600 lines.
3. Smaller reasons, none decisive: the CLI and the engines share one interpreter, there is no registry account, a release candidate is never served by default, and the channel survives a change of language.

### Owner's decisions of 2026-12-27

1. Python for the CLI and the engines, after evaluating an installer without a registry and Rust.
2. No registry in 1.0. The project owns the self-install and the self-update; PyPI can come later.
3. A pre-release CLI does not migrate a `v0.3.0` installation without explicit confirmation.

**macOS is not one of those decisions.** #280 criterion 4 already lists macOS as supported, so this study keeps it in 1.0 on that basis. What stays open for #236 is the system `python3` of a clean Mac: it sets the Python floor, and a missing or old one is what would reopen a native CLI (see [macOS](#macos)).

### Alternatives not chosen

| Alternative | Why not |
|---|---|
| PyPI only (runner-up) | It gives install, update and version resolution for free and claims the name on one registry, but every user first needs uv or pipx. Smaller costs: a second interpreter, an account and a trusted publisher, and candidates served by default until `1.0.0`. It can be added in 1.x. |
| npm only | With Python engines, every user needs Node only to start Python, and the project gains a second toolchain. It fits only a port to Node. |
| npm and PyPI | Two accounts, two publishers, a version check and a release that can fail halfway. |
| crates.io | Builds from source, so it needs a Rust toolchain; it applies only after a port. |
| Homebrew | Core requires public interest the project does not have yet; a tap needs Homebrew and conflicts with self-update. A tap is a possible later complement. |
| Native plugins | They have no component for the always-loaded instructions on Claude Code and Codex, and cannot hold the migration, the lock file or `config`. |
| Shell installer plus versions | The smallest change, but it keeps the checkout, so it misses the outcome of #276. |
| The same releases with an install script piped to a shell | One more part to write and secure, for a shorter command. It can be added later around the same archive. |
| Rust CLI and engines | Real gains that rest on a need not yet measured, added to an already large release (see [Rust](#rust-and-its-migration)). |
| Rust CLI over Python engines | It could install and diagnose without Python; that matters only if a supported platform lacks it. |
| Node CLI and engines | The port cost of Rust without removing a runtime. |
| Node CLI over Python engines | Keeps `python3`, adds Node, gains nothing. |

## The six questions

### 1. Names

`crossturn` is unregistered on [npm](https://registry.npmjs.org/crossturn), [PyPI](https://pypi.org/pypi/crossturn/json) and [crates.io](https://crates.io/api/v1/crates/crossturn): each address returns 404 [C]. So do `cross-turn`, `cross_turn`, `crossturn-cli`, `crossturn-core`, `crossturns`, `crosturn` and `xturn` on the three [C].

**Names that could confuse users.** None is a product in the same space.

- [`crossterm`](https://crates.io/crates/crossterm) on crates.io, a widely used terminal library, is the strongest look-alike; npm has an unrelated `crossterm` too [C].
- `turn` exists on the three registries and `crosstown` on PyPI [C].

**A free name is not a guaranteed or a held one.**

- npm refuses a name that differs from an existing one [only in punctuation](https://blog.npmjs.org/post/168978377570/new-package-moniker-rules) and [looks for typosquats](https://docs.npmjs.com/threats-and-mitigations) [D].
- PyPI refuses names that are [too similar or prohibited](https://docs.pypi.org/project-management/choosing-a-name/) [D].
- crates.io allocates names [first come, first served](https://doc.rust-lang.org/cargo/reference/publishing.html) [D].
- No registry accepts a publication that only reserves a name: see the [npm terms](https://docs.npmjs.com/policies/open-source-terms), [PEP 541](https://peps.python.org/pep-0541/) and the [crates.io policies](https://raw.githubusercontent.com/rust-lang/crates.io/main/svelte/src/routes/policies/+page.svelte) [D]. A PyPI pending publisher ["does not create a project or reserve a project's name"](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/) [D].

**Organization names.**

| Registry | Result |
|---|---|
| npm | The scopes `ifdev` and `if-dev` exist, inferred from control lookups; `ifdevtecnologia` and `crossturn` were not found [C] |
| PyPI | The organization pages `ifdev` and `crossturn` return 404 [C]; user names could not be read by command [C] |
| crates.io | Accounts log in [with GitHub](https://doc.rust-lang.org/cargo/reference/publishing.html), so there is no separate name to claim [D] |

An organization is optional: a personal account can publish an [unscoped npm package](https://docs.npmjs.com/creating-and-publishing-unscoped-public-packages) or [create a PyPI project](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/) [D]. PyPI organizations are [paid for commercial entities and free for community projects](https://docs.pypi.org/organization-accounts/org-acc-faq/) [D]. The recommended model needs no account on either registry.

### 2. What a published artifact changes

| Aspect | Today: links to a checkout | Published, on any channel |
|---|---|---|
| On disk | Links into a checkout that must stay; the Codex agents are copies with a recorded checksum | Copies with recorded checksums, no checkout |
| Version | `git describe`; a `git pull` changes the content silently | One immutable version per release |
| Update | `git pull`, then rerun the installer | Get the new CLI, which rewrites the copies |
| Integrity | Only what git gives | A checksum per artifact |
| Provenance | None | A signed statement that ties the artifact to a GitHub Actions workflow |
| Removal | Only exact links to this checkout | Only copies that still match their checksum |
| What gets worse | Not applicable | No live editing from a checkout (#236 defines a development mode), and installed copies can drift from the CLI version |

### 3. Plugin and marketplace systems

| System | What a plugin carries [D] | What is missing for CrossTurn |
|---|---|---|
| [Claude Code](https://code.claude.com/docs/en/plugins/components) | Skills, agents, hooks, MCP servers, executables | A `CLAUDE.md` at the plugin root is not loaded and there is no rules component; plugin agents lose `permissionMode` and `hooks`. Each text a hook injects is [capped at 10,000 characters](https://code.claude.com/docs/en/hooks), so the 44,818 bytes of instructions and rules [C] would have to be split over several |
| [Codex](https://learn.chatgpt.com/docs/plugins.md) | Skills, MCP servers, hooks that the user must trust | `AGENTS.md` and custom agents are not among the listed components |
| [Antigravity](https://antigravity.google/docs/plugins.md) | Skills, MCP servers, agents, rules, hooks | [Limits](https://antigravity.google/docs/rules.md) of 24,000 bytes per rule file and 20,000 tokens of always-on rules; the generated `AGENTS.md` has 45,199 bytes [C] and would need splitting |
| [Agent Plugins specification](https://agent-plugins.org/specification) 1.1.0 | Skills, MCP servers, hooks | Agents and rules |

**Replace the published artifact: no.** On Claude Code and Codex a plugin has no component for the always-loaded instructions, and no plugin can hold the lock file or migrate `v0.3.0`.

**Complement it: later.** [Claude Code](https://code.claude.com/docs/en/plugins/install) and Antigravity install plugins from a git repository [D], so a later plugin does not depend on this decision.

### 4. What the user's machine needs, and the cost to maintain

The baseline has `python3` 3.14.4, `bash`, `curl` and `git`, and has no `node`, `npm`, `pip`, `pipx`, `uv` or `cargo`; its Python is marked as externally managed, so a system-wide `pip install` is refused [C]. This is one Linux machine: a clean Mac and a fresh WSL image were not measured.

| Channel | Needed before the first CrossTurn command | What the project maintains besides the CLI |
|---|---|---|
| GitHub Releases | Nothing beyond `curl` and `python3` | Self-install, self-update, self-uninstall and their tests |
| PyPI | uv, or pipx | Package metadata, a build backend, an account, a trusted publisher |
| npm | Node | Package metadata, an account, a trusted publisher; a Node toolchain |
| Both registries | One of the above | All of the above and a version check |
| crates.io | A Rust toolchain (810 MB measured [V]) | An account; applies only to Rust |
| Homebrew tap | Homebrew | A formula in its own repository |

A release with checksums and its workflow are required on every channel (#268 criterion 3), so they are not a cost of any of them.

**The harnesses are installed without a registry too.** Their documentation gives a script piped to a shell as the first method: [Claude Code](https://code.claude.com/docs/en/setup), [Codex](https://learn.chatgpt.com/docs/codex/cli.md) and [Antigravity](https://antigravity.google/docs/getting-started.md), as does [uv](https://docs.astral.sh/uv/getting-started/installation/) [D].

**PyPI was run, not only read** [V]. A synthetic package copied an engine into the home and started it under the engines' own rule, which refuses a virtual environment:

| Step (uv 0.14.0, pipx 1.22.0) | Result |
|---|---|
| CLI started by `uvx`, `uv tool install` or `pipx` | Works, always inside a virtual environment |
| Engine started with the CLI's own interpreter | Refused in every mode |
| Engine started with the `python3` of `PATH` | Refused under `uvx`, which puts its environment first; works after `uv tool install` |
| Engine started with `command -p -v python3` | Works in every mode |
| `pipx run` (after the first run) and `pipx install` below group-writable directories (mode 775) | Fail: pipx rejects the permissions. Both work after removing the group write permission |

So a PyPI package always involves two interpreters, and the CLI must find the system one with `command -p -v python3`. `uv tool install` and `pipx install` also depend on `~/.local/bin` being on `PATH`, as the recommended model does. Whether a real home with umask 002 triggers the pipx refusal was not tested.

### 5. Coexistence with the shell installer

- **One owner per machine.** The CLI's `install` detects links to a checkout, stops and offers the migration (#285). `scripts/install.sh` should refuse when the CLI's state exists, which is a new requirement for #285.
- **One case is detected, not prevented.** A `v0.3.0` checkout left on disk has no such refusal: running its installer again would back up the CLI's copies and put links in their place. `status` and `doctor` must report links where the CLI recorded copies, and the CLI's `install` then offers the migration again. The migration tells the user not to run the old installer again.
- **Ownership stays distinguishable:** the shell installer owns exact links into a checkout and the Codex copies it recorded; the CLI owns the copies it recorded.
- **Neither changes `config.md`,** and both take the same lock while they coexist.
- **The shell installer stays the contributor's path** until #289 retires it.

**Release candidates need care on every channel.**

| Channel | What a user gets by default while only candidates of 1.0 exist |
|---|---|
| PyPI | The candidate. Pre-releases are excluded ["unless … if the only available version that satisfies the version specifier is a pre-release"](https://packaging.python.org/en/latest/specifications/version-specifiers/), and [uv](https://docs.astral.sh/uv/concepts/resolution/) follows the same idea [D]. With a local index holding only `1.0.0rc1`, both `uvx` and `pip` chose it; with `0.9.0` added, both chose `0.9.0` [V] |
| npm | A publication sets the `latest` tag [unless `--tag` is used](https://docs.npmjs.com/cli/v11/commands/npm-dist-tag) [D]. What `npx` does when the first and only publication used `--tag` was not verified |
| GitHub Releases | Never the candidate: the latest release is ["the most recent non-prerelease, non-draft release"](https://docs.github.com/en/rest/releases/releases) [D]. This holds while the pre-release flag stays set, and the flag [can be edited](#security-position) |

The confirmation the owner requires before a pre-release CLI migrates a `v0.3.0` installation applies on every channel.

### 6. Comparison

The language decides what runs on the machine; the channel decides how it gets there.

#### Languages

| | Python CLI and engines | Node CLI and engines | Node CLI, Python engines | Rust CLI and engines | Rust CLI, Python engines |
|---|---|---|---|---|---|
| Runtime for the CLI | `python3` | Node | Node | None | None |
| Runtime for the engines | System `python3` | Node | System `python3` | None | System `python3` |
| Installed engines (6,290 lines) | Reused | Ported | Reused | Ported | Reused |
| Engine tests to rework | None | 12,998 lines, 652 tests | None | 12,998 lines, 652 tests | None |
| Languages in the repository | Python | Node, Python | Node, Python | Rust, Python | Rust, Python |
| Third-party code shipped | None | To be decided | To be decided | 38 packages for a minimal CLI [V] | The same |
| Artifacts per release | One file | One package | One package | Four binaries | Four binaries and the Python files |
| Interpreter trust rule | Kept | A new rule to design | Kept, plus Node | Simpler | Kept |
| Adapter contract (record 0008) | Unchanged | Changes | Unchanged | Changes | Unchanged |
| Start-up [V] | 12 to 39 ms | 42 ms | 42 ms | 0.5 to 1.1 ms | 0.5 to 1.1 ms |

- The installer (1,610 lines of Bash and 558 of Python) is rewritten in every option.
- Python stays in the repository in every option: `process-metrics/`, `benchmark/` and the development tools (12,233 lines) never reach a user's machine.
- **The interpreter trust rule** is that the engines run only as `python3 -I -S -B`, outside a virtual environment and outside the repository under review. Node has no equivalent of those checks, and `command -p -v node` finds nothing on the baseline [C].

#### Channels

| | npm | PyPI | GitHub Releases | crates.io | Homebrew tap |
|---|---|---|---|---|---|
| Install | `npx crossturn install --global` | `uvx crossturn install --global`, or `pipx run` | [Download and run the archive](#recommendation) | `cargo install --locked crossturn` | `brew install <org>/<tap>/crossturn` |
| Update of the CLI | `npx crossturn@latest` | `uv tool upgrade`, `pipx upgrade` | The CLI's own code | `cargo install` again | `brew upgrade` |
| First publication | By hand, or [staged](https://docs.npmjs.com/staged-publishing) with a public `0.0.0-stage` placeholder [D] | From CI, with a [pending publisher](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/) [D] | The release itself | [By hand, with an API token](https://raw.githubusercontent.com/rust-lang/crates.io/main/svelte/src/routes/docs/trusted-publishing/+page.svelte) [D] | A repository named [`homebrew-<name>`](https://docs.brew.sh/Taps) [D] |
| Owner's approval | GitHub environment, and `npm stage approve` with 2FA [D] | GitHub environment; no approval step found on the registry [A] | GitHub environment | GitHub environment, after the first | GitHub environment |
| Provenance | [npm provenance](https://docs.npmjs.com/trusted-publishers) [D] | [PEP 740 attestations](https://docs.pypi.org/attestations/) [D] | Build attestation, and a release attestation when [immutable](https://docs.github.com/en/code-security/concepts/supply-chain-security/immutable-releases) [D] | None found | None of its own |
| How a user verifies | [`npm audit signatures`](https://docs.npmjs.com/verifying-registry-signatures) [D] | [`pypi-attestations`](https://docs.pypi.org/attestations/consuming-attestations/) [D] | [`gh attestation verify`](https://cli.github.com/manual/gh_attestation_verify) and [`gh release verify-asset`](https://docs.github.com/en/code-security/how-tos/secure-your-supply-chain/secure-your-dependencies/verify-release-integrity) [D] | Not evaluated | Checksum in the formula |
| Immutable versions | [By the registry](https://docs.npmjs.com/policies/unpublish) [D] | [By the registry](https://docs.pypi.org/publishing/troubleshooting/), which never accepts a file name twice [D] | A repository setting [D] | [By the registry](https://doc.rust-lang.org/cargo/reference/publishing.html) [D] | The tap's git history |
| Registry accounts | One | One | None | One | None |
| Fits | Node; Rust as one package per platform | Python; Rust as one wheel per platform | Every language | Rust | Every language |

Publishing costs no fee on any of these channels for a public project [A]; the cost is the work in the table of [question 4](#4-what-the-users-machine-needs-and-the-cost-to-maintain).

**With both registries,** PyPI would be the main package and npm a launcher carrying the same files, which is coherent only with Python engines. One workflow would build both from the tag and stop before publishing when the tag, the changelog or a package's metadata disagree. PyPI would publish first, and a partial failure would be repaired by a new patch version on both.

## The installer without a registry

### Shape

The release carries `crossturn.pyz`, a Python zip application with the CLI, the content and the engines. `install` copies the archive into the home and writes a launcher in `~/.local/bin` that starts it on the system `python3` with `-I -S -B`. A synthetic archive did this [V]: the launcher ran, a truncated download did not run, and with no `python3` the shell reported it and exited 127.

The alternative is an install script piped to a shell, the way the harnesses do it:

| Reason | Favors | Weight |
|---|---|---|
| No shell script to write, test and secure (150 to 300 lines, judging by the 261 and 244 of the Claude Code and Antigravity scripts [C]) | Archive | Decisive |
| Install and update are one code path, in Python | Archive | Decisive |
| The file can be checked before it runs, and nothing is piped to a shell | Archive | Real, not decisive |
| One short command, in the form the harnesses use | Script | Real, not decisive |
| A clearer message when `python3` is missing or old | Script | Real, not decisive; it weighs more if a clean Mac has none |
| The downloaded file stays in the current directory | Script | Real, not decisive; `install` says it can be deleted |

`~/.local/bin` holds the binaries of the three harnesses on the measured machine [C]. When it is not on `PATH`, the CLI prints the line to add and never edits a shell profile.

### Self-update and uninstall

1. **Find the newest version without the API.** Read the tag from the redirect of `https://github.com/ifdevtecnologia/CrossTurn/releases/latest`, which today names `v0.3.0` [C], then download from the address of that tag.
2. **Never downgrade.** Act only on a tag higher than the CLI's own version. `install` also refuses an archive older than the installed content.
3. **Never move from a stable version to a pre-release** unless the user runs `update --version <tag>` and confirms. The version in the tag decides whether it is a pre-release.
4. **Hold one lock,** the one `install` takes, from before the versions are compared until the content is rewritten. The process the user started holds it: it starts the new CLI as a child, which does not take the lock again, and waits for it. The lock is the directory the shell installer uses, so a killed run leaves it behind. The CLI then stops, names the directory and says to remove it if no other run is active; it never guesses.
5. **Use HTTPS only,** through `curl --proto '=https' --proto-redir '=https' --tlsv1.2 -fsSL` against the fixed host and repository. This form follows GitHub's redirect to the asset [V]. No option disables the certificate check.
6. **Check before use:** the SHA-256 matches the `SHA256SUMS` of the same release, and the version inside the archive equals the tag.
7. **Survive an interruption.** Each version has its own directory. The download goes to a `.partial` file, is verified and renamed; the launcher is then replaced by an atomic rename. The previous version is removed only after the content is rewritten.
8. **Then update the content, and finish an interrupted rewrite.** The new CLI rewrites the installed copies and records the content version last. Every `update` first compares that record with its own version and, when they differ, finishes the rewrite, even with no newer release. A copy equal to the content of the new version counts as the CLI's own, even when its checksum was not recorded yet, so a rewrite killed halfway does not make the next `update` or `uninstall` treat it as edited by the user.
9. **`uninstall` removes,** under the same lock, the copies that still match their checksum or count as the CLI's own by rule 8, the engines, the CLI's state, every CLI version, any `.partial` file and the launcher it wrote. It never removes `config.md`, its directory or the backups.

By rules 2 and 3, a candidate finds nothing newer until `v1.0.0`: moving from one candidate to the next takes `update --version <tag>`.

**There is no rollback command.** The CLI and the content always move together, and only forward: a defective release is repaired by a higher patch version, which the install command brings even when the installed CLI does not start.

**Size:** 300 to 600 lines of Python and 600 to 1,200 of tests. This is a judgment, anchored on `scripts/lib/seed_settings.py`, which takes 286 lines to create one file safely. It includes finishing an interrupted rewrite and no rollback.

### Security position

- The first install relies on TLS to `github.com`; its command does not compare the file with `SHA256SUMS`, which a user can do before running it. The update adds that comparison. The checksum comes from the same release, so it detects a damaged download and nothing else.
- Neither checks provenance: **a compromised release or account is not detected.**
- Verifying provenance is a documented manual step that needs `gh`; `doctor` may run it when `gh` is present. Every channel needs a tool for this.
- [Immutable releases](https://docs.github.com/en/code-security/concepts/supply-chain-security/immutable-releases) prevent an asset from being changed after publication [D]. They are not enabled today [C]. Even then, whether a release is a pre-release and which one is "latest" stay editable [D]: clearing the flag of a candidate could serve it to first installs. An installed stable CLI does not move to it, because [rule 3](#self-update-and-uninstall) reads the version in the tag and not the flag.
- `crossturn` stays unclaimed on every registry, so someone else could publish under it. A single registry would leave the same gap on the others. The documentation names the one official source.

## macOS

macOS is in 1.0 because #280 criterion 4 lists it. Two checks are different:

- **Automated tests do not need a Mac.** GitHub hosts [macOS runners](https://docs.github.com/en/actions/reference/runners/github-hosted-runners) for public repositories [D]. CI runs only on Linux today [C], so 1.0 needs a macOS job.
- **The default state of a clean Mac does need one, once.** The [macOS 26 runner image](https://raw.githubusercontent.com/actions/runner-images/main/images/macos/macos-26-arm64-Readme.md) lists Python 3.15.3 and the Xcode Command Line Tools [D], so CI does not show what a user has before installing anything.

The assumption is that `/usr/bin/python3` of a clean Mac only offers to install the Command Line Tools [A]. If so, finding the file is not enough: the prerequisite check of #280 must also run it.

| What a clean Mac turns out to have | Consequence |
|---|---|
| A `python3` at or above the floor | Nothing changes |
| An older `python3` | #236 weighs the floor against this platform. Python 3.9, today's floor, [reached end of life on 2025-10-31](https://devguide.python.org/versions/) [D] |
| A `python3` only from Homebrew or another place outside the system path | The archive starts, but the launcher and the engines do not find it, because `command -p` searches only the system's default path [A]. The prerequisite is not met, and the same consequence as below applies |
| None, or only the offer to install the tools | The user has a step before the first command. #236 accepts and documents it, or reopens a native CLI |

## Rust and its migration

**Verdict:** not justified for 1.0. It removes the `python3` prerequisite and part of the security-sensitive code, but the first gain rests on a need nobody has measured. The channel does not change if it happens later.

### What Rust would give this project

| Property | Need here | Verdict |
|---|---|---|
| No runtime on the machine | The engines need a system `python3`; the measured Linux machine has it | Real if a supported platform lacks it or has an old one |
| A binary has no import path | Part of `second_ai.py` and `sa_gate.py` exists only to defend an interpreted runtime: flags, module finder, checks per source file, virtual environments | Real: less security-sensitive code |
| One artifact for the CLI and the engines | Two interpreters, but only with PyPI | Already obtained by the recommended model |
| Start-up of 0.5 ms against 12 to 39 ms | The engines start AI commands that run for minutes | No such need |
| Memory safety, speed, concurrency | The engines parse text and supervise processes | No such need |
| Compile-time types | No reported defect class that a compiler would have caught | Not shown |
| Native Windows | Out of scope of 1.0 | No such need |

### Measurements

Taken with `rustc` 1.101.0 on x86_64 [V]:

| Measure | Result |
|---|---|
| Toolchain on disk, with the static Linux target | 810 MB |
| Synthetic CLI, static | 0.6 MB with the standard library; 1.2 MB with argument parsing, JSON and SHA-256 |
| Third-party packages for those three needs | 38 |
| Cold release build with dependencies | 16 s |
| Start-up | 0.5 ms static, 1.1 ms with glibc; `python3 -I -S -B` 12 ms, 39 ms with common imports; Node 42 ms |
| Starting the installed Python engine through `command -p -v python3` | Works |

### Platforms, signing and channels

- Four targets: macOS and Linux (static, musl), each on arm64 and x86_64. Rust [supports the four](https://doc.rust-lang.org/nightly/rustc/platform-support.html) and GitHub has a [hosted runner](https://docs.github.com/en/actions/reference/runners/github-hosted-runners) for each [D]. Only Linux x86_64 was built.
- On Apple silicon every executable [must be signed](https://developer.apple.com/documentation/macos-release-notes/macos-big-sur-11_0_1-universal-apps-release-notes); an ad-hoc signature, which the linker makes, is enough [D]. That a Rust release build ends validly signed, and that a binary downloaded with `curl` runs without a prompt, were not verified [A].
- [Notarization](https://developer.apple.com/documentation/security/notarizing-macos-software-before-distribution) needs a Developer ID, which comes with a [membership of 99 US dollars a year](https://developer.apple.com/programs/) [D] and puts a long-lived credential in CI.
- The natural channel is the recommended one. npm and PyPI can carry binaries, as [Claude Code does on npm](https://code.claude.com/docs/en/setup) and [maturin](https://www.maturin.rs/bindings.html) does for PyPI, but the user would need Node, uv or pipx only to download a file. Homebrew core asks for [75 stars, or 225 for a self-submission](https://docs.brew.sh/Package-Acceptance-Policy), or similar evidence, and [self-updating software conflicts with it](https://docs.brew.sh/Acceptable-Formulae) [D].

### What would move

| Part | Lines [C] | In a full port |
|---|---|---|
| `install.sh`, `uninstall.sh`, `status.sh`, `common.sh` | 1,610 | Replaced by the CLI, as in every option |
| `seed_settings.py`, `claude_hooks.py` | 558 | Ported; the second can instead be dropped at #289 |
| `settings/`, `second-ai/` | 6,290 | Ported |
| `process-metrics/`, `benchmark/bench/`, development tools | 12,233 | Stay in Python |

The tests are 49,630 lines [C]:

| Test group | Lines | Tests | In a port |
|---|---|---|---|
| Second validation and settings, run inside the test process | 12,643 | 652 | Reworked as a black-box suite or as Rust unit tests |
| Their support module | 355 | 0 | Rewritten |
| Settings command, black box | 165 | 4 | Survive |
| Content tests that import engine constants (ten files) | 3,676 | 149 | Pointed at another source |
| Installer and settings seeder | 5,702 | 247 | Reworked in every option |
| Everything else | 27,089 | 1,459 | Untouched, except that `validate.py` reads its role list from the engine |

Counts are by file, so they are approximate.

**Other costs:**

- The adapter contract of record 0008, where adding an AI is adding a module, becomes compiling it in, and each adapter's isolation must be verified again.
- Third-party code reaches users for the first time.
- Editing gains a build step, and familiarity with Rust among contributors is unknown.

**Behavior at risk:** process groups, signals and output limits; `flock`; ownership checks through the user and group databases, which a static binary may read differently [A]; the exact messages of the settings parser; paths that are not valid UTF-8 [A]; anything on macOS.

### Order of a later port

Each slice leaves `main` installable, from a release and from a checkout.

| Slice | Content |
|---|---|
| R0 | Turn the engine and settings tests into a black-box suite, still against Python. Useful even without a port |
| R1 | Rust workspace, CI on the four targets, lint and dependency audit. Nothing installed changes |
| R2 | The settings command in Rust, tested in CI beside the Python one, not installed |
| R3 | The engine's `plan`, `run` and `apply` the same way, one per slice |
| R4 | Deliver the binary: the release carries the four and `install` places the right one; a checkout builds it. Nothing calls it yet |
| R5 | Switch the skills and the CLI to the binary, first in a pre-release |
| R6 | One release later, remove the Python engines and the `python3` prerequisite, and revise record 0008 |

**Effort.** There is no basis in hours. R2 to R6 are judged at half to one and a half times the original authoring of those parts, which took from 2026-12-01 to 2026-12-14, in 43 commits, 3 of them merges [C].

**After 1.0 is the cheaper moment:** the CLI contract will be fixed and the three harnesses settled, and 1.0 already replaces the installer, adds a harness and migrates every installation.

## Inputs for #236

Module boundaries and the data model belong to #236. This is what the study gives each criterion:

| Criterion of #236 | Input |
|---|---|
| 2, languages | The [language table](#languages), the trust rule and [Rust](#rust-and-its-migration) |
| 3, publication | The [channel table](#channels) and the [recommendation](#recommendation); no registry in 1.0, PyPI as a possible addition |
| 4, paths and names | [Names and paths](#names-and-paths) and the [installed engines](#installed-engines) |
| 5, migration | The [pre-release confirmation](#cli-behavior), and one owner per machine |
| 6, slices | R0 as an independent slice; R1 to R6 only for a later port |
| 9, what does not change | The guarantees of [installation.md](../installation.md#what-the-installer-guarantees); `config.md` belongs to the user |
| 11, issues that assume npm | [Proposed changes](#proposed-changes-to-open-issues) |

### Relation to earlier records

- [0002](../decisions/0002-plugin-distribution.md) and [0005](../decisions/0005-plugin-and-setup.md), both proposed: their capability facts still hold. For 1.0 the hybrid of 0002 is not pursued and the plugin of 0005 stays deferred, with its own revisit triggers.
- [0008](../decisions/0008-second-ai.md) and [0009](../decisions/0009-toolkit-settings.md), both accepted, stand. Three things would amend them:
  - the way the `process-metrics` skill finds the settings command, which decision 4 of 0009 fixes and copies break, whatever the paths are called (see [Installed engines](#installed-engines));
  - a new installed path, if #236 renames it;
  - a command that writes settings, which `config set` needs and `toolkit_settings.py` does not have.

### Names and paths

Proposed defaults:

| Item | Path |
|---|---|
| CLI | `~/.local/share/crossturn/cli/<version>/crossturn.pyz`; one version remains after a completed update |
| Launcher | `~/.local/bin/crossturn` |
| Engines | `~/.local/share/crossturn/runtime/` |
| Settings file | `~/.config/ifdev-agent-team/config.md`, unchanged until the owner decides otherwise |

The engines are at `~/.local/share/ifdev-agent-team/` today. That path is written in the `second-ai` skill, `config.example.md`, the documentation, records 0008 and 0009, the installer and tests, and the `process-metrics` skill will name it too, so renaming it is work for the migration (#285), which must report that the old path is gone.

The state directory, `~/.ifdev-ai-tools` today, holds the lock, the backups and the checksum records. This study proposes no new path for it; criterion 4 of #236 asks for one.

### Installed engines

`second_ai.py` expects three sibling directories, and refuses links and files that others can write [C]:

```
<runtime>/
  second-ai/   the engine and its adapters
  settings/    the settings command
  core/        role and reviewer definitions, rules and skills
```

- Today these are links, so the engine finds `core/` in the checkout. With copies, `core/` must be installed beside the other two: 69 files, 286,834 bytes [C].
- The three are one version and are replaced together, under the lock.
- The `check` commands of the engine and of the settings ran from a copied tree without a code change [V]. `plan`, `run` and `apply` were not run there [A].
- **The `process-metrics` skill must call the settings command by its installed path,** as the `second-ai` skill calls the engine. Today it runs `<skill directory>/../../../settings/toolkit_settings.py`, which works only because the skill's directory is a link into the checkout [C]. From a copy in the home that path is `~/settings/toolkit_settings.py`, which does not exist; the skill reads the failure as "no local directory", stops saving the local file and falls back to the final report. From a copy in a project it would be a file of that repository. The installed path already exists today, as a link, so this change can come before the copies.
- **The `second-ai` skill needs new wording, not a new path.** It asks before running an engine whose checkout has changes, a check that has no meaning for copies and stays only for the development mode of #236. No other installed file depends on a link into the checkout [C]; the notification hook that 0009 names is retired.
- **The engines stay in the home in both scopes.** A second validation must not run code from the repository it reviews, so a project installation (#281) puts only the content in the repository.

### CLI behavior

- **Skills call the engines by path,** with `python3 -I -S -B`, and never depend on the CLI being on `PATH`. A later port would replace this command line.
- **The CLI reads settings by running the installed settings command** and mapping its exit codes. Inside an archive that command cannot be imported (`NotADirectoryError`), and importing its modules directly would bypass its checks or create a second copy [V]. So `config` and `doctor` need an installation; `install` does not need the parser.
- **The launcher** finds the interpreter with `command -p -v python3`. The entry point of the archive stays parseable by old interpreters, so it can state the Python floor, and restarts under the system interpreter when it was started another way.
- **Pre-release confirmation:** a pre-release CLI stops before changing a `v0.3.0` installation and continues only with explicit confirmation. A dry run is always allowed.
- **Logs (#288)** record the versions of the CLI, engines and content, the interpreter, each download address and the checksum result.

### Publication

One workflow does all of it, because publishing the GitHub Release is the publication:

1. Started by the tag, on a GitHub-hosted runner, it fails unless the tag is signed (#268 criterion 8) and the tag, the changelog and the package version agree (#268 criterion 8, #287 criterion 4).
2. It waits for the owner in a protected environment. It stores no credential.
3. It creates a draft release with the notes, builds the archive, writes `SHA256SUMS`, attests, attaches the files and publishes.
4. Candidates carry the pre-release flag.
5. It sets `make_latest` explicitly, true only for the highest stable version. The [default is true](https://docs.github.com/en/rest/releases/releases) for a newly published release [D], so a patch to an older line would become the latest.
6. It then checks that `/releases/latest` names the highest stable tag, and fails otherwise.

### Tests the model needs

- First install from a local release fixture in a temporary home: fresh, repeated, and with the launcher's directory off `PATH`.
- Self-update: newer, equal, lower and pre-release tags; an older archive; a wrong checksum; an interruption at each step, including between the launcher and the content, after which the next `update` finishes the rewrite; a rewrite killed halfway, after which neither `update` nor `uninstall` treats the new copies as edited by the user; a held lock and one left by a killed run.
- `uninstall`: a copy the user modified, `config.md` and the backups stay.
- The settings command started from the built archive, with every exit code mapped.
- The engines from a copied tree, `plan` included.
- The settings command that the installed `process-metrics` skill names, run from copies: it exists and prints `metrics.dir`.
- The pre-release confirmation, and the upgrade from `v0.3.0`.
- The `v0.3.0` installer run over the CLI's copies: `status` and `doctor` report it and `install` offers the migration. The current `scripts/install.sh` refuses when the CLI's state exists.
- A dry run of the release workflow on pull requests that change the packaging, covering the `make_latest` rule and the refusal of an unsigned tag or a version that disagrees.

## Risks and revisit triggers

| Risk | Response |
|---|---|
| The system `python3` is missing or too old on a supported platform | The CLI explains it before any change. **This reopens the native CLI** |
| A defect in the self-update leaves a broken CLI | The archive is checked before an atomic switch of the launcher; the install command repairs, with a higher patch version when the release itself is defective |
| An update stops between the new CLI and its content | `status` shows the difference and the next `update` finishes the rewrite; after a killed run the user first removes the lock |
| A patch to an older line becomes the latest release | `make_latest` is explicit and checked; installed CLIs refuse a lower version |
| Someone publishes `crossturn` on a registry | Check the three registries from time to time; the documentation names the official source; the owner may publish a genuine package |
| Users find the two-part command awkward | Add an install script around the same archive, or PyPI, in 1.x |
| GitHub is unreachable from a user's network | Add a registry in 1.x |
| The engines are installed without `core/` beside them | The engine refuses to run; covered by a test |

**Revisit the channel** if the first command fails often in practice or a registry presence becomes a requirement; before adding PyPI, test pipx in a home with umask 002. **Revisit the language** on the first risk above, or if a harness must run where no Python can be assumed. **Revisit plugins** when Claude Code or Codex accept global instructions from one.

**Not verified:** anything on macOS or WSL; the engines' `plan`, `run` and `apply` from copies; the first npm publication with `--tag`; whether a registry would refuse the name; Rust builds other than Linux x86_64.

## Owner's actions

No agent does any of these:

1. Enable immutable releases on the repository, before the first 1.0 pre-release.
2. Create the protected environment and approve each publication in it.
3. Check the system `python3` of a clean Mac, or ask someone who has one, before #236 sets the Python floor.
4. Decide whether to publish a genuine `crossturn` package on a registry to hold the name. The recommended model does not need it, nor an IF Dev account on any registry.

## Proposed changes to open issues

Nothing was changed. Each line is a proposal for the owner:

| Issue | Change |
|---|---|
| #277, #276 | Add "or no registry" to the wording "npm, PyPI or both", and record the decisions of 2026-12-27. In #276, the IF Dev npm account is no longer needed for 1.0 |
| #236 | "Takes input from #187" becomes #277. Criteria 2 and 3 also cover Rust and no registry; criterion 11 covers no registry. Review the estimate, which predates both |
| #280 | Criterion 1 uses the new install command. Criterion 8 names `curl` and a system `python3` that runs at the floor. CI gains a macOS job. The `process-metrics` skill calls the settings command by its installed path, and the `second-ai` skill stops assuming a checkout |
| #324 | `update` and `uninstall` follow the nine rules, the CLI itself included; `status` compares the CLI and content versions and reports links where copies were recorded |
| #281 | The engines stay in the home; the command of criterion 5 also checks them, and `status` shows a version difference |
| #282 | Prerequisites are `curl` and the system `python3`; `doctor` reads settings through the installed command and reports links where copies were recorded |
| #285 | Add the pre-release confirmation, the refusal of `scripts/install.sh` when the CLI's state exists, the move of the engines from links to copies, and the warning not to run the old installer again |
| #286 | Retitle to publishing the release with provenance. It completes the workflow of #287, so its dependency on #287 stays: it adds the owner's approval before the release job, the archive and checksums, the attestation, the publication with `make_latest` and the check of the redirect. Attestation and immutable release replace npm provenance; a pre-release is a GitHub pre-release; the owner's actions are the ones above |
| #268 | Criteria 1 and 3 drop the npm package and npm provenance; criterion 5 gives the two `gh` commands; criterion 8 is the first step of the workflow of #287 |
| #287 | It owns the single workflow and never publishes. Criterion 1 becomes: on the tag, the workflow makes the checks of criterion 4 and creates a draft GitHub Release with the notes; the files, the approval and the publication are added to the same workflow by #286, so nothing is triggered |
| #278, #279 | The journey and the screens use the two-part command, the `PATH` hint and the leftover file, and the tagged address for candidates |
| #298 | The version badge points to the GitHub Release |
| #232, #235, #266 | Replace "npm" with the decided channel |
| New | Measure the system `python3` of a clean Mac and of a fresh WSL image |
| New | Black-box suite for the engine and settings commands (R0) |
| New | Reconsider a Rust port after 1.0, on the triggers above |
