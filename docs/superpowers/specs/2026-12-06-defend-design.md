# /defend: design

## Intent

The user builds projects with AI and ends up unable to explain them: can't start them, can't find a module, can't say *why* the stack was chosen (e.g. knew a Tauri app was "fast" but not what makes it fast). `/defend` reads one project and writes a complete, offline, multipage course that teaches it top to bottom, so the user can run it, navigate it, and defend it to an interviewer or hackathon judge who keeps digging.

North star at the deepest level: **"I feel like I wrote this code myself, without reading the code."**

Two real uses, same skill:
- **Cram:** interview in ~3 hours.
- **Deep:** a week of genuinely learning the project.

## Goals

- One run produces the whole course. Not a drip-fed teacher: every page exists when the run ends; the user reads it in their own order and pace.
- Top-to-bottom order: run it → architecture → folder/module map → components (high + low level) → stack & tools → system design → decisions → docs vs code → defend.
- Teach the stack itself, not only the repo: language, frameworks, tools, system-design concepts, each tied back to where this project relies on it.
- Every architectural decision: why, alternatives considered, why this one won.
- Every important folder and file covered; any module locatable from the guide.
- Startup commands actually run and marked verified on the page.
- Doc-vs-code mismatches listed on their own page.
- Fast on mid-to-large codebases (parallel Haiku scouts; main model reads summaries, not the repo).
- Not walls of text: diagrams, tabs, expanders, quizzes, copyable commands, small animations.

## Non-goals (v1)

- PDF output. Pages have a print stylesheet; browser print-to-PDF is enough.
- Step-by-step tutoring, learning records, spaced-repetition scheduling (that is `teach`'s job).
- Editing project docs unasked.
- Teaching projects other than the one in the current directory.
- A hosted site or server.

## Anti-goals (failure even if it "works")

- Pages that describe files ("`utils.ts` contains utilities") instead of teaching intent.
- Stack claims from model memory that are wrong or vague ("Rust is fast"). Stack facts come from primary sources, cited.
- Short mode that is brisk and cut off. `cram` is *narrower*, never *sloppier*: every point still carries its why.
- Commands on the page that don't work, or are marked verified without being run.
- Walls of text at `deep`.
- Ugly or inconsistent pages. One shared stylesheet; looks like one course.

## Decisions (user-approved)

1. **Name:** `/defend`. Manual only (`disable-model-invocation: true`, like every skill in this repo). Argument hint: `[cram|standard|deep] [output dir]`.
2. **Intensity:** three levels chosen at generation time.
   - `cram`: run it, the map, key decisions, likely questions with answers.
   - `standard`: plus components high + low level, stack essentials, docs vs code.
   - `deep`: plus full stack teaching, system design, every decision's alternatives in depth, low-level walkthroughs of key features. Target: "wrote it myself".
   - Pages also carry an in-page switch that hides layers deeper than the reader wants, so a `deep` build can be read as `cram`. Each content block is tagged with its level.
3. **Output:** a folder of static HTML pages that open from `file://`, no server. Path is an argument, default `<project>/learn/`. The skill never edits `.gitignore`; tracking is the user's choice.
4. **Verify startup:** show the exact install/build/run/test commands, run them only after the user confirms, and mark each on the page ✅ verified (date) or ⚠️ unverified (reason). Long-running servers: start, confirm they come up (port/log line), stop by exact PID.
5. **Docs vs code:** always reported on a dedicated page (file, what the doc claims, what the code does, lesson learned). At the end, ask whether to fix docs now. Never edit unasked.
6. **PDF:** out of v1.
7. **Diagrams offline:** Mermaid vendored once as `assets/mermaid.min.js` in the output folder.
8. **Defend:** every page ends with recall quizzes (equal-length options, correct position varies, no formatting tells; rule from `teach`) and a "likely questions" list with reveal-on-click model answers. After the run, offer a live `grilling` session in the terminal where Claude plays interviewer using the course as source.
9. **Transcripts:** if `~/.claude/projects/<cwd with non-alphanumerics → ->/` has sessions, a Haiku scout mines decisions and rejected alternatives from them (reuse `recall`'s path rule and text extraction). Otherwise fall back to code, docs, ADRs, commit history.
10. **Look:** match the project's existing aesthetic if it has one (its site/app CSS, colors, fonts, read from source, never guessed); otherwise the most readable default.

## Builder's calls (settled after review; user may override)

- **Level = what gets generated.** `cram` runs fewer scouts and writes fewer pages (no stack researcher, no per-component pages, no system-design page). The in-page switch only hides layers *up to the built level*. No level given → `standard`.
- **Self-contained.** Rules borrowed from `teach`, `grilling`, `domain-modeling`, `codebase-design`, `research` are written into `defend`'s own files, not referenced at runtime. `recall`'s path rule + text extraction is copied into `defend/scripts/` (skills install individually). Post-run grilling uses `defend`'s own copy of the rules.
- **Page check.** A Python static check always runs: HTML parses, every internal link and asset resolves, JS passes `node --check` if node exists, every important file appears in the map. If a browser tool is available (chrome-devtools MCP), it also loads each page and reports console errors. The close step states which checks ran.
- **Unverifiable commands.** Missing secrets, DB, Docker, busy port, very long install: mark ⚠️ with the reason and the exact manual step to finish. Never ask for or write secret values. Don't stop the run.
- **Transcripts (user-decided).** Never quoted, rarely even paraphrased. They are read for *understanding*: what was built when, which ideas were tried and dropped, why choices were made. They also measure **how hands-off the user was** per area. Where the user mostly said "continue" / "do these tickets", the course explains that area in more depth (the user never formed a mental model of it); where the user steered in detail, it can be lighter. Anything secret-shaped is stripped. The close step warns that parts of the course were informed by past sessions.
- **Output folder exists and is non-empty.** Ask: overwrite, write to `<dir>-<YYYY-MM-DD>`, or abort. Never silently overwrite.

## Borrowed from Matt Pocock's skills

Inspiration for structure and writing style, not for the stepwise format:

- **`teach`:** mission grounding (cram vs deep is the mission), one shared stylesheet + reusable widgets in `assets/` so pages look like one course, retrieval-practice quizzes and their fairness rules, glossary as canonical language, pages that link to each other, "never trust parametric knowledge".
- **`grilling`:** the post-run defend session; questions in rounds with recommended answers, frontier widening.
- **`domain-modeling`:** cross-reference claims with code (drives docs-vs-code); ADR shape (context, decision, why, optional considered options) for decision cards.
- **`codebase-design`:** precise vocabulary for the architecture pages (module, interface, depth, seam, adapter, leverage, locality).
- **`research`:** stack facts from primary sources (official docs, source), each cited.
- **Writing style for SKILL.md itself:** short imperative sections, hard rules up top, each phase ends with a "Done when" line, formats in separate `*-FORMAT.md` / role files, no padding.

## Shape of the flow (single run)

1. **Recon (inline, cheap):** detect stack, size, entry points, docs, ADRs, transcripts, existing aesthetic. Pick scout split by size.
2. **Scouts (Haiku, parallel, read-only):** e.g. run-and-build, structure/module map, per-area component readers (split by top-level dirs for big repos), docs inventory, transcript/decision miner, stack researcher (primary sources). Each writes structured notes to a run dir; the main model reads notes, not the repo.
3. **Verify (main model):** spot-check surprising or load-bearing scout claims; compare docs vs code; confirm then run startup commands.
4. **Build (main model, incremental):** write `assets/` first (stylesheet, quiz, tabs, expanders, intensity switch, mermaid), then pages one by one in top-to-bottom order, each linking prev/next and to the index.
5. **Check:** every page opens without console errors; links resolve; every important file appears in the module map; intensity switch hides/shows blocks.
6. **Close:** report path + open command; offer docs fix; offer grilling session.

## Output shape (guide, builder may adjust)

```
learn/
  index.html          # overview, reading order, intensity switch, time estimate
  01-run.html         # exact commands, verified badges, prerequisites
  02-architecture.html
  03-map.html         # folder tree, every important file, "where is X?" search
  04-components/…     # one page per major component, high → low level
  05-stack.html       # language/framework/tools, why chosen, how this project uses them
  06-system-design.html
  07-decisions.html   # ADR-style cards: why, alternatives, why this won
  08-docs-vs-code.html
  09-defend.html      # all likely questions, mixed quiz
  glossary.html
  assets/ (style.css, app.js, mermaid.min.js)
```

## Constraints

- Lives in this repo as `skills/defend/` matching sibling conventions (`SKILL.md`, `roles/`, `scripts/`, templates/formats as separate files).
- Works on macOS, Linux, Windows Git Bash (sibling skills do).
- No new runtime dependencies beyond what Claude Code already has plus Python 3 for scripts; vendored Mermaid copied from a pinned version.
- Output must open with no network.

## Left to the builder

- Exact scout roster and size thresholds for splitting.
- Page template markup, widget implementation, animation choices (keep them small, respect `prefers-reduced-motion`).
- Where the vendored Mermaid lives in the skill and how it's fetched/pinned.
- How the "where is X?" search works (static index in JS is fine).
- Exact time estimates per intensity.
