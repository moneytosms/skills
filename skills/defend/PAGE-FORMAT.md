# Page format

Every page starts from `assets/template.html`, links the shared `assets/` and nothing else. The widget catalog in the template is the whole toolbox; copy what a page needs, delete the rest. A new widget a second page would reuse goes into `assets/app.js` + `assets/style.css`, never inline.

## Course order

Pages are numbered in reading order. `index.html` is page 00. Levels are cumulative: `standard` has everything in `cram`, `deep` has everything in `standard`.

| # | File | Built at | Answers |
|---|------|----------|---------|
| 00 | `index.html` | all | What is this, in 3 sentences? Who is it for? The one diagram. How to read this course + time estimate. "If you only have 10 minutes" list. |
| 01 | `01-run.html` | all | Prerequisites, exact install/build/run/test commands, each with a ✅/⚠️ badge, what you should see when it works, the 3 most likely errors and fixes. |
| 02 | `02-architecture.html` | all | The system in one picture: parts, how they talk, where data lives, what runs where. One end-to-end `trace` of the core flow. |
| 03 | `03-map.html` | all | Folder tree (`.tree`) with a one-line purpose for every important folder and file; a "where is X?" table mapping features to files. |
| 04 | `04-<component>.html` | standard+ | One page per major component (see Component page). |
| 05 | `05-stack.html` | standard+ (deep: full) | Each language/framework/tool: what it is, why this project picked it, how it's used here (`file:line`), what it costs. |
| 06 | `06-system-design.html` | deep | Patterns in use, data flow, concurrency, failure modes, performance, security, what breaks at 10× and what you'd change. |
| 07 | `07-decisions.html` | all (cram: top 5) | One decision card per architectural decision. |
| 08 | `08-docs-vs-code.html` | standard+ | Every mismatch: doc file, what it claims, what the code does, lesson. Plus "docs that are right" count so silence isn't ambiguous. |
| 09 | `09-defend.html` | all | All likely questions grouped by theme with model answers, plus a mixed quiz across the course. |
| — | `glossary.html` | all | Every project-specific and stack term used in the course, one-to-two-sentence definitions, aliases to avoid. |

At `cram`, components fold into `02-architecture.html` and `03-map.html` (one card each, no own page). Renumber nothing: a skipped number is fine.

## What every page has

- Kicker, `h1`, a lede saying what the page lets you answer.
- At least one non-text element in the first screen (diagram, trace, tree, table, cards).
- Every claim's **why** right next to it. A fact without its reason is half a point.
- Concrete anchors: `file:line`, real excerpts (≤15 lines, from the code, never invented), real command output.
- Links to related pages and glossary terms on first use.
- 2-5 quiz questions at the end (fewer at cram), then 3-8 "likely questions" with model answers in `details.more`.
- The "ask Claude" line and the pager.

## Depth by level

The level changes *how far down* each topic goes, never *whether the why is there*.

- **cram:** what and why, the one-line version of how. Enough to answer the first question and the first follow-up.
- **standard:** plus how it works: the mechanism, the main code path, the key types/functions, how the framework is used.
- **deep:** plus under the hood: the framework/runtime internals the project relies on, line-level walkthroughs of the important features, edge cases, performance characteristics, what you'd say when the interviewer asks a third and fourth "why". Target: the reader feels they wrote it.

Tag blocks with `data-level="standard"` or `data-level="deep"` so the reader can switch down. Untagged = cram. Prefer tabs (`What it does / How it works / Under the hood`) when the same topic has three depths.

**Hands-off areas** (from transcript stats, `hands_off ≥ 0.6`): the user never steered these. Go one level deeper than the build level there, within reason, and say so in a small note ("you mostly delegated this part, so it's covered in more depth").

## Component page

1. One-line purpose + where it lives (folder, entry file).
2. Diagram of its insides and its neighbours; nodes link to other component pages with `click X href "04-y.html"`.
3. Tabs: **What it does** (inputs, outputs, who calls it) · **How it works** (main path, key functions with `file:line`) · **Under the hood** (`deep`: the tricky parts line by line, framework internals it relies on).
4. A `trace` of one real request/feature through it.
5. Why it's shaped this way (link to the decision card), what it would cost to change.
6. Quiz + likely questions.

## Decision card

ADR shape: **Context** (the problem and forces), **Decision**, **Why**, **Alternatives** (2-4 `.alt` boxes, chosen one marked `.chosen`, each with its real cost), **Trade-off accepted**, **Would revisit if**, **Source** (transcripts / doc / commit / inferred). When the source is "inferred from code", say so: never present a guess as the author's reasoning.

## Stack section

For each technology: what it is (2 sentences, cited to its official docs), why it fits *this* project, how this project uses it (`file:line`), what it costs, the usual alternative and why not. Claims like "X is fast" must name the mechanism ("Tauri uses the OS webview instead of bundling Chromium, so the binary is ~10 MB and startup skips a browser boot"), with a primary-source link.

## Quiz rules

- 3-4 options, all the same length in words (and roughly in characters).
- Vary which position is correct across questions on a page.
- No tells: no "all of the above", no odd one out in tone or detail, wrong options plausible to someone who skimmed.
- Test understanding and recall ("what happens if…", "why not…"), not trivia (line numbers, file sizes).
- The `.explain` says why the right answer is right and links to where it's taught.

## Likely questions

Write what an interviewer or judge actually asks, escalating: "What does it do?" → "Why X?" → "Why not Y?" → "What happens when Z fails?" → "How would you scale it?". Model answers are 2-5 sentences, first person ("I chose…" / "We use…"), the way the user would say it out loud.

## course.js

`assets/course.js` is one line of strict JSON after `window.DEFEND = `:

```js
window.DEFEND = {"title": "<project>", "built": "standard",
 "pages": [{"href": "index.html", "title": "Start here"}, {"href": "01-run.html", "title": "Run it"}],
 "index": [{"t": "Router", "f": "src/server/router.ts", "p": "04-server.html#router", "d": "maps URLs to handlers"}]};
```

`pages` drives the sidebar and pager. `index` drives "Where is…?" search: one entry per important file, module, feature and concept, each pointing at the page anchor that explains it.

## Look

- Project has a look (its own site/app CSS, Tailwind config, theme file): read its colors, fonts, radius from source and override the `:root` tokens in a `<style>` block in the template. Never type a palette from memory.
- No look: keep the default tokens.
- Readability beats brand: keep body text ≥16px and contrast ≥4.5:1 whatever the project uses.
- Motion stays small and functional (reveal on scroll, trace steps); `prefers-reduced-motion` already disables it.
