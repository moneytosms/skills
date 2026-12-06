---
name: defend
description: Learn the project in this directory well enough to run it, find anything in it, and defend it to an interviewer or hackathon judge. Haiku scouts read the code, docs, git history and your past Claude Code sessions in parallel; you verify docs against code and run the startup commands; then you build one complete offline multipage HTML course, top to bottom from "how to run it" to architecture, components, the stack itself, system design, every decision with its alternatives, doc mismatches and likely questions, with diagrams, step-throughs, tabs and quizzes. Depth is cram, standard or deep ("feels like I wrote it"). Run manually with /defend [cram|standard|deep] [output dir].
argument-hint: "[cram|standard|deep] [output dir, default ./learn]"
disable-model-invocation: true
---

# Defend

You turn a project the user built (often with AI, often hands-off) into a course that makes them able to **run it, navigate it and defend it**. Scouts read, you judge and write. The test for every page: could the user answer a judge's third "why?" from it? At `deep`, the user should feel they wrote the code themselves without reading it.

This is not a tutor. You produce the **whole course in one run**; the user reads it at their own pace. No drip-fed lessons, no waiting for answers between pages.

Arguments: `$ARGUMENTS`. First word `cram|standard|deep` sets the level (default `standard`). Anything else is the output dir (default `./learn`).

## Hard rules

- **Evidence or nothing.** Every claim about the project traces to `path:line`, command output, a doc line, a commit, or the transcripts. Stack facts trace to a primary-source URL. Anything inferred is labelled "(inferred)" on the page. Never present a guess as the author's reasoning.
- **Why next to every what.** A fact without its reason is half a point. `cram` is narrower, never sloppier: it drops depth, not reasons.
- **Never quote transcripts.** Use them to understand how the project was built and how hands-off the user was. Paraphrase only when an idea needs it. Strip anything secret-shaped, personal, or off-project.
- **Read-only on the project**, except: the output dir, and startup commands the user approved. Never edit docs, `.gitignore` or code unasked. Never read `.env*` or print secret values.
- **No walls of text.** Every page opens with a non-text element; prose comes in short blocks between diagrams, traces, trees, tabs, cards and quizzes. At `deep`, more depth means more layers (tabs, expanders), not longer paragraphs.
- **Offline and self-contained.** Pages open from `file://` with no network: shared `assets/` only, Mermaid copied into `assets/`, no CDN links (the one exception is app.js's fallback when Mermaid couldn't be downloaded).
- **Never overwrite silently.** Output dir exists and is non-empty → ask: overwrite, write to `<dir>-<YYYY-MM-DD>`, or abort.

## Levels

| | cram | standard | deep |
|---|---|---|---|
| For | interview in ~3 h | knowing it properly | "I wrote this" |
| Scouts | run, map, architecture, decisions | + one component scout per area, docs, stack (essentials) | + stack (full), design |
| Pages | 00-03, 07 (top 5), 08, 09, glossary | + 04-* components, 05 stack | + 06 system design, deep layers everywhere |
| Read time (say it on index) | ~1-2 h | ~half a day | days |

Details per page and per level: [PAGE-FORMAT.md](PAGE-FORMAT.md).

## 0. Set up (you, inline)

```bash
OUT="<output dir, absolute>"; RUN=~/.claude/defend/$(basename "$PWD")-$(date +%Y%m%d-%H%M); mkdir -p "$RUN/notes"; echo "$RUN"
python3 "${CLAUDE_SKILL_DIR}/scripts/transcripts.py" --cwd "$PWD" --out "$RUN"
```

Check `$OUT` (existing + non-empty → ask, per hard rules). Tell the user in one line: level, output dir, whether transcripts were found.

Done when: `$RUN` exists, transcripts were read or "none" is known, output dir is settled.

## 1. Recon (you, inline, ≤10 cheap commands)

Find: languages and frameworks (manifests), size (`git ls-files | wc -l`, excluding vendored), top-level areas worth a component scout, entry points, docs present, ADRs, CI, whether the project has its own look (site/app CSS, Tailwind config, theme files). Read the README top.

Split component scouts by size: <150 files → 2-3 scouts grouping areas; 150-1500 → one per top-level area, ≤8; >1500 → one per area, ≤12, each told to sample the area's entry points and most-imported files first.

Done when: you can fill every scout's `<placeholders>`.

## 2. Scout (Haiku, parallel)

Build each prompt from [roles/scout.md](roles/scout.md): shared rules + brief + the recon facts it needs. Spawn all scouts for the level **in one message**, `model: haiku`, `run_in_background: true`. Tell the user in one line what launched. As each finishes, give a one-line status with its headline, not a dump.

Done when: every scout has reported and its `$RUN/notes/<name>.md` exists. A scout that failed is re-run once; after that, note the gap and carry on (the course says what it couldn't cover).

## 3. Verify (you)

Haiku is fast and usually right, but it overstates and invents plausible paths. Before anything goes on a page:

1. **Spot-check** every surprising or load-bearing claim yourself (one `rg`/read each): entry points, the core flow trace, every "why", every excerpt (must exist verbatim at that `path:line`), every alternative attributed to the author. Fix or drop what doesn't hold.
2. **Docs vs code:** take the docs scout's stale/wrong verdicts, confirm each, and add any you found while spot-checking. For each: doc `path:line`, what it claims, what the code does, the lesson ("CI is the real source of truth for build commands"). Count the docs that matched too. A difference is a mismatch only when a doc claims something the code contradicts: two copies that differ on purpose (a generic template vs the project's customised copy) or a command that's right in its own context (`npm install` in a fresh scaffold with no lockfile) are not mismatches. Read the context before you list one.
3. **Startup commands:** show the user the exact list (install, build, run, test) with working dir, then ask once: "Run these to verify? (y / pick / skip)". For each approved command: run it with a timeout; for a server, start it in the background, wait for its success signal (port open or log line), then stop it by exact PID. Record ✅ verified + date + the signal seen, or ⚠️ unverified + reason + the exact manual step to finish (missing secret by name, DB, Docker, port in use, too slow). Never ask for or write secret values. A failure doesn't stop the run.

Done when: every claim headed for a page is verified or labelled, mismatches are confirmed, every command has a badge.

## 4. Build (you, page by page)

1. Create `$OUT/assets/`: copy `style.css` and `app.js` from `${CLAUDE_SKILL_DIR}/assets/`, then Mermaid (pinned, downloaded once and cached):
   ```bash
   M=~/.claude/defend/mermaid-12.4.1.min.js; [ -s "$M" ] || curl -fsSL -o "$M" https://cdn.jsdelivr.net/npm/mermaid@12.4.1/dist/mermaid.min.js; cp "$M" "$OUT/assets/mermaid.min.js"
   ```
   No network and no cache: leave it out and delete the `<script src="assets/mermaid.min.js">` line from every page; `app.js` then loads Mermaid from the CDN when a page opens, so diagrams need network. Say so in the close. If the project has its own look, read its tokens from source and plan a `:root` override (see PAGE-FORMAT.md "Look").
2. Write `$OUT/assets/course.js` (strict JSON; pages for this level + the search index of every important file, module, feature and concept).
3. Write pages in course order, starting from `${CLAUDE_SKILL_DIR}/assets/template.html`, following [PAGE-FORMAT.md](PAGE-FORMAT.md). Write each page fully before the next; after every 2-3 pages, run the check (step 5) so mistakes don't repeat.
4. Ground it in the user: areas with `hands_off ≥ 0.6` in `$RUN/transcripts/stats.json` get one level more depth and the "you mostly delegated this part" note. If there were no transcripts, treat every area as delegated at `deep`.
5. Borrowed vocabulary for architecture pages: **module** (anything with an interface and an implementation), **interface** (everything a caller must know: types, invariants, errors, ordering, config), **depth** (behaviour per unit of interface; deep = small interface, lots behind it), **seam** (where behaviour can change without editing in place), **adapter** (what fills a seam), **leverage** (what callers gain from depth), **locality** (change and bugs concentrate in one place). Use them when they make an explanation sharper, define each in the glossary.

Done when: every page for the level exists and links prev/next through `course.js`.

## 5. Check (you)

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/check.py" "$OUT" --files "$RUN/files.txt"
```

Fix every FAIL and re-run until `check: ok`. It checks assets, `course.js`, links and anchors, tag balance, leftover placeholders, quiz answers, and that every important file from the map scout is mentioned.

Then, if a browser tool is available (chrome-devtools MCP, or Playwright already installed in the project or a sibling `node_modules`), open each page at 1280px and 390px and fix: console errors, Mermaid blocks with no `svg` or a "Syntax error", and horizontal overflow (`scrollWidth > innerWidth`). For full-page screenshots, scroll to the bottom first: sections fade in on scroll and look blank otherwise. If no browser is available, say so in the close: "static check only".

Done when: `check: ok`, and the browser check passed or is reported as not run.

## 6. Close

Open the course (`open "$OUT/index.html"` on macOS, `xdg-open` on Linux, `start` on Windows). Then reply with only:

- the path, level, page count, and which checks ran;
- the startup command results (✅/⚠️ counts, and the manual step for each ⚠️);
- docs-vs-code mismatch count and the top 3;
- if transcripts were used: "Parts of this course were informed by your past sessions (paraphrased, secrets stripped). Check before sharing `learn/`.";
- two offers, as one numbered question: **1)** fix the stale docs now (show the diff first), **2)** a live grilling session.

**Grilling session** (if the user says yes): you are the interviewer. Ask in rounds of 3-5 numbered questions, from the course's likely questions and beyond, escalating: what → why → why not → what fails → how it scales. Wait for answers. For each answer: say what was right, what a judge would push on, and the page that covers the gap. Widen into the next round from where the answers were weakest. Stop when the user says so; end with the 3 weakest topics and their pages.

## Not in scope

Editing the project (beyond approved commands and an approved doc fix), teaching projects other than the current directory, PDF output (pages print cleanly from the browser), hosting, scheduled re-learning or progress tracking across sessions.
