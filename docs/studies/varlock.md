# Study: the game feel of varlock.dev

- **Issue:** [#249](https://github.com/ifdevtecnologia/CrossTurn/issues/249), epic [#242](https://github.com/ifdevtecnologia/CrossTurn/issues/242)
- **Version studied:** varlock 1.26.0, repository commit `19073f6` (2026-12-22), and the site as served on 2026-12-28
- **Sources read on:** 2026-12-28, for every link in this report
- **Method:** we opened the site in a desktop browser without a window, at 1280 and 390 pixels wide, in dark and light themes and with reduced motion requested. Observations marked **(seen)** come from there; the others come from the source code or the documentation. Varlock was not installed or run, so what we say about its CLI is what its code prints, not what we watched.

**In short.** Varlock puts the game where it presents itself (home, blog, sponsors, 404) and in one working tool, a prompt builder where the visitor picks items from an inventory. The documentation stays sober, and the CLI is an ordinary CLI with a banner and some emoji. That split is the main lesson. Its weak points are also clear: sprites that never stop, even for people who ask for less motion, and red text with low contrast. CrossTurn has a hook of its own: its name and its process are already about *taking turns*. We describe three directions and **recommend B, sober with game accents**. The choice is the owner's.

## Choose a direction

| | A. Sober | B. Sober with game accents | C. Full game |
| --- | --- | --- | --- |
| **Idea** | A serious tool, no game | A board game: whose turn it is, and what was handed over | A role-playing game: each role has a character beside its real name |
| **Site** | Text, code and diagrams | The same, plus a "turn track" that shows the cycle; pixel type only in a few short titles | Pixel art, a character per role, scenes, themed titles |
| **CLI** | Words and one accent color | The same, plus a step track and the symbol in `help` | A themed frame and opening line around the same facts; banner in `help` |
| **Logo** | Concept 1 as a clean geometric mark | Concept 1 on a visible grid, readable as a move on a board | A pixel emblem or a mascot |
| **Accessibility risk** | Low | Low to medium: the track must also exist as text | Medium: more art, contrast and motion to get right and to test |
| **First-time risk** | Clear, but easy to forget | Low if roles keep their real names | Medium: it may look like a game before it looks like a tool |
| **Art to make and license** | Logo only | Logo and one small set of shapes | Fourteen characters, scenes and animations |
| **Page weight** | Lowest | Close to A | Highest |

The accessibility and weight rows compare the directions with each other; nothing was built or measured for CrossTurn.

> **Recommendation, not a decision: B.** The turn is what CrossTurn really does, so the accent explains the product instead of decorating it. It gives #306 a clear gamified line, works in a terminal as plain text, and can be removed without rewriting anything. A is the safe fallback. C, done well, is a valid choice: varlock's prompt builder shows that a game look and a usable tool can live together, and it would be the most memorable. We still prefer B because C asks for much more art, now and at each change of the team, and that art gives personality but does not explain independent review better than the track does.

If B is chosen, the first public version needs only the symbol, the accent color, the turn track on two pages and the CLI step track. Motion and any illustration can wait.

Four rules apply **whatever the direction**:

1. Roles and commands keep their real names (`dev-reviewer`, `install`). A game word never replaces one.
2. Errors, warnings, security text and the documentation body are always sober.
3. The CLI has a plain mode with the same information in words, used automatically in CI and without color support, or when asked.
4. Motion stops by itself or can be paused, and respects the reduced-motion preference.

The logo row is a brief for #306, not an opinion on concept 1 ("Passagem em degrau"): its files are not in the repository, so we did not see its shape.

### A. Sober

- **Site:** system or neutral typeface, one accent color, real command output, the existing flow diagram. No decorative motion.
- **CLI:** short lines, each state written as a word (`ok`, `changed`, `failed`), color only as an extra.
- **Logo:** the step and the hand-off as simple geometry. The gamified options of #306 would be drawn only for comparison.
- **Accessibility risks:** the usual ones. Contrast of the accent color and states shown only by color.
- **First-time risks:** nothing confuses, but nothing explains the cycle at a glance either; fourteen roles in a table are hard to picture, and the site can look like many others.

### B. Sober with game accents

- **Site:** as in A, plus one recurring element, the *turn track*: a row of spaces, one per role in the cycle, with a marker on the role that has the turn. It appears on the home page and on the page about the team. Pixel or grid type only in short display titles. If the marker moves, it moves once.
- **CLI:** as in A, plus a numbered step track for long commands and the small symbol in `help`. Most commands have no roles or turns to show, so the metaphor stays small there.
- **Logo:** concept 1 drawn on a grid, so that the step also reads as a move from one space to the next. It must work in one color and at favicon size.
- **Accessibility risks:** the track is an image of a sequence, so it needs a real ordered list behind it; the current role cannot be marked by color alone; pixel type is hard to read when small; the pixel typeface must have the accents of Spanish and Portuguese.
- **First-time risks:** "turn" already has another meaning in AI tools ([3.3](#33-how-could-roles-and-turns-be-a-game-and-where-would-it-confuse)); a track suggests that every role always plays, while many are optional; without discipline, accents grow into C.

### C. Full game

Within the same four rules:

- **Site:** pixel illustrations, a character beside the real name of each role, an illustrated home and 404 page, themed titles. The documentation stays sober.
- **CLI:** a banner in `help`, and a frame with a themed opening line around long commands. States, errors and next steps are the same words as in A.
- **Logo:** a pixel emblem or a mascot. This moves away from concept 1, and small sizes need a simpler drawing.
- **Accessibility risks:** every scene needs its contrast checked in two themes, a text alternative or a decorative mark, and a still version; frames and banners must disappear in plain mode.
- **First-time risks:** it may look like a game, or less serious to whoever approves tools in a company; characters can suggest permanent agents, when each role starts from zero.
- **Cost that remains:** art for fourteen roles, updated when the team changes; two versions of each themed message; jokes that work in three languages; a heavier site.

### What the CLI would look like

The same `doctor` result in each direction: one changed file, one next step. These are our own sketches, with invented data; #278 draws the real screens.

```text
A   CrossTurn doctor
    Files      ok
    Roles      changed   dev.md is not the installed version
    Settings   ok
    Next: run "crossturn update"

B   CrossTurn doctor
    [1 Files: ok] > [2 Roles: changed] > [3 Settings: ok]
    Roles      dev.md is not the installed version
    Next: run "crossturn update"

B, plain mode
    CrossTurn doctor
    Step 1 of 3, Files: ok
    Step 2 of 3, Roles: changed. dev.md is not the installed version
    Step 3 of 3, Settings: ok
    Next: run "crossturn update"

C   +-- CrossTurn doctor ----------------------------------+
    | The party checks its gear before the next turn.      |
    |                                                      |
    | Files      ok                                        |
    | Roles      changed   dev.md is not the installed     |
    |                      version                         |
    | Settings   ok                                        |
    | Next: run "crossturn update"                         |
    +------------------------------------------------------+
```

All of them say what changed and what to do. C adds mood, and pays for it with an extra line to write and translate, a frame that must fit the width, and a second version without both. B's track carries information (the steps and their order), so plain mode only writes it another way.

## 1. What it is

Varlock helps a project describe its environment variables in a schema file, checks them and protects the secret ones, also from AI agents. It is open source, used from the command line or as a library ([About][about]).

| Fact | Value | Source | Read |
| --- | --- | --- | --- |
| Maintainer | DMNO Inc. | [About][about] | 2026-12-28 |
| License | MIT, copyright 2026 DMNO Inc. | [LICENSE][license] | 2026-12-28 |
| Repository created | 2025-04-11 | [GitHub API][api-repo] | 2026-12-28 |
| Popularity | 5,688 stars, 182 forks | [GitHub API][api-repo] | 2026-12-28 |
| Latest CLI release | 1.26.0, on 2026-12-09 | [Release][release] | 2026-12-28 |
| Activity | 129 commits on `main` since 2026-09-29 | GitHub API: 100 on the [first page][api-commits], 29 on the [second][api-commits-2] | 2026-12-28 |

## 2. How it works

- **Concept:** a `.env.schema` file declares each variable with its type and marks the secret ones; values come from local files or from secret providers ([About][about]).
- **Files it creates:** `init` creates `.env.schema`, may update `.gitignore` and, in JavaScript projects, adds the dependency ([`init` source][cli-init]).
- **Commands:** among others, `init`, `load`, `run`, `encrypt`, `scan` and `proxy` ([overview for agents][llms]).
- **AI tools:** the documentation has guides for Aider, Antigravity, Claude, Codex, Crush, Goose, Kimi and OpenCode ([AI tools][ai-tools]).

## 3. Answers

### 3.1 Which elements create the game feel?

| Element | What we observed | Where |
| --- | --- | --- |
| Type | A pixel typeface (Fusion Pixel) for page titles, the brand name and menu labels; ordinary Inter for text and JetBrains Mono for code **(seen)** | Every page |
| Color | Strong red over dark grey, or over warm beige in the light theme **(seen)** | Every page |
| Illustration | Two hooded warlock sprites beside the title; animated potions and flames next to section titles; integrations shown as items in a wooden cupboard, like an inventory **(seen)**. A scene of warlocks around a table on the [sponsors page][sponsors], and pixel covers on the [blog][blog] **(seen)** | Home, sponsors, blog |
| Decoration | Dotted borders, small corner marks and hard shadows without blur around code **(seen)** | Every page with code |
| Motion | Looping sprites, a glow on the title and on the star counter, a very slow turn of the theme icon **(seen)** | Mostly home |
| Interaction | The most game-like one is the [prompt builder][builder]: the visitor picks AI tools, languages and services as inventory slots, inside a framed panel, and gets a prompt to copy **(seen)**. Names stay real, though long ones are cut | Prompt builder |
| Small interactions | A button border that changes pattern on hover ([styles][site-css]); a sun and moon that flip to change the theme ([source][site-theme]) | Every page |
| Wording | A 404 page set in a dungeon, with a joke about the lost page **(seen)**; the [blog][blog] calls its side projects "SideQuest"; elsewhere the text is plain | 404, blog |

Three conclusions:

- **The words are serious.** We searched the full documentation text for fantasy terms (warlock, wizard, magic, spell, potion) and found only ordinary uses, such as "setup wizard" ([full text][llms-full]). The game is in the images and the controls, not in the explanations.
- **The dose changes by page.** Home and 404 are full game. The prompt builder shows that a game look can also work in a real tool, with real names. The introduction and the CLI reference keep the title typeface, the borders and the top bar, with its icons and its glowing star **(seen)**. We searched the markup of the 138 pages in the [sitemap][sitemap]: the inventory appears only on home and in the prompt builder, and no documentation page has it.
- **The theme seems to come from the name.** Varlock sounds like *variable*, *lock* and *warlock*. This is our reading; we found no official explanation.

**What it costs them**

| Check | Result | Reference |
| --- | --- | --- |
| Contrast of red text and links | 3.46:1 on the dark background, 3.48:1 on the light one; normal text needs 4.5:1 | [WCAG 1.4.3][wcag-contrast], AA |
| Contrast of button text | 4.25:1 in dark, 4.17:1 in light, at 16 pixels; the same 4.5:1 applies | [WCAG 1.4.3][wcag-contrast], AA |
| Motion that does not stop | The sprites loop forever and we found no pause control **(seen)** | [WCAG 2.2.2][wcag-pause], A |
| Reduced motion | With the preference on, the sprites and the glows kept moving **(seen)** | [`prefers-reduced-motion`][mdn-motion] |
| Theme switch | Not reachable with the keyboard **(seen)**; it is a plain element with a click action ([source][site-theme]) | [WCAG 2.1.1][wcag-keyboard], A |
| Text banner | Exposed to assistive technology as raw block characters, with no text alternative **(seen)** | [WCAG 1.1.1][wcag-nontext], A |
| Phone width | At 390 pixels the home page is laid out 441 pixels wide; the introduction page fits **(seen)** | |
| Weight of the home page | About 2.4 MB before scrolling, 1.7 MB of it animated GIFs | |
| Other hosts | Art, typeface, analytics and badges load from other hosts; our prototype cannot use outside fonts or scripts (#307) | [Home][home] |

Contrast was computed with the WCAG formula from the colors the browser reported. Weight is one load at 1280 pixels with an empty cache. These are spot checks, not an audit.

### 3.2 Which elements work in a terminal?

| Element | Works? | Why, and what to do |
| --- | --- | --- |
| Typeface | No | The user's terminal chooses it. Pixel type can only be imitated with block characters |
| Large text banner | Only in `help`, if at all | Varlock's is 62 columns wide, printed without checking the width ([banner][cli-banner], [use][cli-entry]). It shows only in the general help, a good limit. WCAG counts text art as [non-text content][wcag-dfn], so it needs an alternative |
| Brand color | As an accent | Terminals differ in color support, and the program does not know the background. GitHub CLI has been aligning its palettes with the 16 basic colors, which users can adjust ([GitHub][gh-a11y-color]); its accessible colors are still a preview setting ([manual][gh-env]) |
| Color for states | Only with a word | Color cannot be the [only signal][wcag-color], and it disappears with [`NO_COLOR`][no-color] |
| Animation, spinners | Avoid | Screen readers handle redrawn lines badly; GitHub CLI offers a text message instead ([GitHub][gh-a11y-prompt]). Never animate when the output is not a terminal ([CLI guidelines][clig-output]) |
| Symbols and emoji | A few, with a word | Non-alphanumeric cues can be [hard to interpret as speech][gh-a11y-prompt]. Varlock puts three siren emoji on each side of its "invalid configuration" title, which already says it in words ([source][cli-errors]). Its interactive questions fall back to simple characters when Unicode is missing ([source][cli-prompts]) |
| Position, order, steps | Yes | "Step 2 of 3" is text: it needs no color, little width, and reads well aloud |
| Wording | Yes, with care | It works everywhere, but a themed error is slower to understand. Varlock greets with a wizard emoji in `init` and then gives plain instructions ([source][cli-init]) |

**What plain mode should do.** Follow [`NO_COLOR`][no-color] and the usual conditions: output that is not a terminal, `TERM=dumb`, or a `--no-color` option ([CLI guidelines][clig-output]). GitHub CLI also has separate settings for simpler questions and for replacing the spinner with text ([environment variables][gh-env]), which shows that color is not the only thing to turn off. We suggest that our plain mode remove color, symbols, the banner and redrawing together, and that no line depend on more than 80 columns. The 80 is our proposal, to test in #278.

There is no complete accessibility standard for terminals; GitHub says so ([GitHub][gh-a11y-landscape]), and the W3C gives only [guidance][wcag2ict]. A test with a real screen reader is worth more than a checklist here.

### 3.3 How could roles and turns be a game, and where would it confuse?

The match is close, because the [process](../team.md) is already turn-based:

| In CrossTurn | In a board game | Fits? |
| --- | --- | --- |
| A role acts, then hands over | A player takes a turn | Yes, the strongest link |
| Each role starts in a fresh context | A player sees only the board, not the others' thoughts | Yes, and it explains *independent review* well |
| Hand-off with objective and criteria | What is left on the board | Yes |
| Findings go back to the `dev` | The marker moves back | Yes, but it can look like a punishment |
| Optional roles | Spaces that are skipped | Partly; the track must show them as optional |
| The user answers questions and merges | The one who ends the game | Partly; the user must not look like a spectator |

**Where it would confuse a new user**

- **"Turn"** also means one step of the agent loop: Claude Code has a [`--max-turns`][cc-turns] option. Write "the reviewer's turn", never "3 turns".
- **"Skill"**, "agent" and "role" are real terms here. In a role-playing game a skill is a power, so in C the same word could be read in two ways.
- **"Class", "level", "points", "score"** suggest progress and grades that do not exist. CrossTurn does not rate the code or the user.
- **"Win", "lose", "enemy"** make the reviewer an opponent of the `dev`. A review with findings is a good result, not a defeat.
- **"Player"** suggests a person. Roles are AI agents; the person is the user.
- **Three languages.** "Turn" does not translate into a single word with the same play in Portuguese and Spanish (*vez*, *turno*). The idea must survive without the pun.

## 4. Adopt, adapt, discard

| # | Verdict | Idea | Reason | Epic (story) |
| --- | --- | --- | --- | --- |
| 1 | Adopt | Change the dose by page: expressive where the product presents itself, sober in the documentation | Varlock shows a strong personality without getting in the way of someone looking for an answer | #305 (#307, #309, #325) |
| 2 | Adopt | Keep the explanations free of theme words | A new user learns one vocabulary, not two | #305 (#307), #296 |
| 3 | Adopt | Show a banner or symbol only in the general `help` | Commands used every day, and in CI, stay clean | #276 (#278, #280) |
| 4 | Adapt | A theme taken from the name: turns, not fantasy | Ours describes the product; a borrowed theme would not | #305 (#306, #307) |
| 5 | Adapt | Pixel or grid type in short titles only | Strong identity at low cost, if the font is served by our site and has all accents | #305 (#306, #307) |
| 6 | Adapt | Code blocks with a recognizable frame | Cheap identity made with styles, without images | #305 (#307) |
| 7 | Adapt | Characters that fall back when Unicode is missing | Extend it to a full plain mode, in words | #276 (#278, #280, #324) |
| 8 | Adapt | A 404 page with humor and useful links | A safe place for a joke: nobody is learning there | #305 (#309) |
| 9 | Adapt | Choosing tools by picking tiles, as in the prompt builder | Good for "which harness do you use?", ending in the right install command. Use plain tiles with full names and ordinary form controls, without the inventory art | #305 (#307) |
| 10 | Discard | Sprites that loop without a pause | Distracting, heavy and against WCAG 2.2.2. Any motion of ours stops by itself and respects the reduced-motion preference | #305 (#307) |
| 11 | Discard | One bright color for text, links and buttons | It fails contrast in both themes. Choose the accent by measuring it | #305 (#306, #307) |
| 12 | Discard | Emoji repeated around errors ([3.2](#32-which-elements-work-in-a-terminal)) | They add no information to the words between them | #276 (#278) |
| 13 | Discard | Art, fonts and scripts from other hosts | #307 already forbids outside fonts and scripts; art should follow the same rule | #305 (#307, #309) |
| 14 | Discard | A character for each role, unless the owner chooses C | Fourteen drawings to make and maintain, for roles that may change | #305 (#306) |

## 5. Risks

- **Copying.** Nothing from varlock.dev is in this report except observations. A hooded pixel wizard, red over dark grey or a dripping text banner would look like an imitation even if drawn from zero; #306 should avoid all three.
- **License of their art.** The repository is under MIT, but potions and flames come from [another address][art-host] and we found no license or author for them. Treat them as not licensed for us. We need none of it.
- **License of ours.** A and B need only a logo, simple shapes and perhaps a font. C needs commissioned or generated art, with written rights and an agreed style for later additions. Fusion Pixel, the typeface seen there, declares its fonts under the SIL Open Font License 1.1 ([README][font]); any other choice needs the same check.
- **Naming and trademark.** The two names are not similar. We did not find a trademark notice in the repository's license or README, and did not search trademark registers.
- **Lock-in.** None: we would not depend on varlock. The risk is internal: the more a direction enters the texts, the harder it is to leave. B stays in one component and one symbol.

## Open questions for the owner

1. **Which direction: A, B or C?** The answer guides #306, #278 and #307.
2. If B: is the turn track the accent you want, or only the typeface and the logo?
3. Where is the file of concept 1? #306 needs it to draw the options that evolve it.

[about]: https://varlock.dev/about/
[home]: https://varlock.dev/
[blog]: https://varlock.dev/blog/
[builder]: https://varlock.dev/prompt-builder/
[sponsors]: https://varlock.dev/sponsors/
[sitemap]: https://varlock.dev/sitemap-0.xml
[llms]: https://varlock.dev/llms.txt
[llms-full]: https://varlock.dev/llms-full.txt
[ai-tools]: https://varlock.dev/guides/ai-tools/
[license]: https://github.com/dmno-dev/varlock/blob/19073f6becd25a7395dcd83a295b1f7a84980aa6/LICENSE
[release]: https://github.com/dmno-dev/varlock/releases/tag/varlock%401.26.0
[api-repo]: https://api.github.com/repos/dmno-dev/varlock
[api-commits]: https://api.github.com/repos/dmno-dev/varlock/commits?since=2026-09-29T00:00:00Z&per_page=100
[api-commits-2]: https://api.github.com/repos/dmno-dev/varlock/commits?since=2026-09-29T00:00:00Z&per_page=100&page=2
[site-css]: https://github.com/dmno-dev/varlock/blob/19073f6becd25a7395dcd83a295b1f7a84980aa6/packages/varlock-website/src/styles/global.css
[site-theme]: https://github.com/dmno-dev/varlock/blob/19073f6becd25a7395dcd83a295b1f7a84980aa6/packages/varlock-website/src/components/ThemeSelect.astro
[cli-init]: https://github.com/dmno-dev/varlock/blob/19073f6becd25a7395dcd83a295b1f7a84980aa6/packages/varlock/src/cli/commands/init.command.ts
[cli-banner]: https://github.com/dmno-dev/varlock/blob/19073f6becd25a7395dcd83a295b1f7a84980aa6/packages/varlock/src/lib/ascii-art.ts
[cli-entry]: https://github.com/dmno-dev/varlock/blob/19073f6becd25a7395dcd83a295b1f7a84980aa6/packages/varlock/src/cli/cli-executable.ts
[cli-errors]: https://github.com/dmno-dev/varlock/blob/19073f6becd25a7395dcd83a295b1f7a84980aa6/packages/varlock/src/cli/helpers/error-checks.ts#L207
[cli-prompts]: https://github.com/dmno-dev/varlock/blob/19073f6becd25a7395dcd83a295b1f7a84980aa6/packages/varlock/src/cli/helpers/prompts.ts
[art-host]: https://varlock-pixel-art.dmno.workers.dev/effects/fire.gif
[font]: https://github.com/TakWolf/fusion-pixel-font#readme
[wcag-contrast]: https://www.w3.org/TR/WCAG22/#contrast-minimum
[wcag-pause]: https://www.w3.org/TR/WCAG22/#pause-stop-hide
[wcag-keyboard]: https://www.w3.org/TR/WCAG22/#keyboard
[wcag-nontext]: https://www.w3.org/TR/WCAG22/#non-text-content
[wcag-color]: https://www.w3.org/TR/WCAG22/#use-of-color
[wcag-dfn]: https://www.w3.org/TR/WCAG22/#dfn-non-text-content
[wcag2ict]: https://www.w3.org/TR/wcag2ict-22/
[mdn-motion]: https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion
[no-color]: https://no-color.org/
[clig-output]: https://clig.dev/#output
[gh-env]: https://cli.github.com/manual/gh_help_environment
[gh-a11y-landscape]: https://github.blog/engineering/user-experience/building-a-more-accessible-github-cli/#understanding-the-terminal-landscape
[gh-a11y-prompt]: https://github.blog/engineering/user-experience/building-a-more-accessible-github-cli/#rethinking-prompts-and-progress-for-screen-readers
[gh-a11y-color]: https://github.blog/engineering/user-experience/building-a-more-accessible-github-cli/#color-contrast-and-customization
[cc-turns]: https://code.claude.com/docs/en/cli-reference
