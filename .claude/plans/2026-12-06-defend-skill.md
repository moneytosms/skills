# Plan: defend-skill
Date: 2026-12-06

## Goal
Build `skills/defend/`, a manual `/defend [cram|standard|deep] [output dir]` skill that reads the current project (transcripts if present, else code/docs/ADRs/git history) with parallel Haiku scouts, verifies docs vs code and the startup commands, and writes one complete offline multipage HTML course that teaches the project top to bottom, so the user can run, navigate and defend it. Spec: `docs/superpowers/specs/2026-12-06-defend-design.md` (approved).

## Constraints
- Self-contained: borrowed rules (teach, grilling, domain-modeling, codebase-design, research) and recall's transcript path/text extraction copied into `skills/defend/`, not referenced.
- Match sibling conventions: `SKILL.md` + `roles/` + `scripts/` + `*-FORMAT.md`/templates; `disable-model-invocation: true`.
- Python 3 stdlib only for scripts; no new deps. Mermaid vendored, pinned version, in the skill's `assets/`.
- Output opens from `file://`, no network, no server.
- macOS, Linux, Windows Git Bash.
- Never edit project docs or `.gitignore` unasked; never quote transcripts; strip secret-shaped text.
- Writing style: short hard rules, "Done when" per phase, no padding (Matt Pocock style).

## Acceptance Criteria
- [ ] `skills/defend/SKILL.md` states inputs, phases, outputs, scope limits, intensity levels.
- [ ] Scout role file(s) define read-only Haiku briefs + structured note format; transcript miner measures hands-off-ness per area and never quotes.
- [ ] Page template + shared `assets/` (style.css, app.js: tabs, expanders, quiz, reveal answers, intensity switch, copy buttons, "where is X?" search; mermaid.min.js) exist; reduced-motion respected; print stylesheet.
- [ ] `scripts/check.py` statically validates an output dir: HTML parses, internal links/assets resolve, map covers given file list; exits non-zero on failure. Has a self-test.
- [ ] `scripts/transcripts.py` finds this project's sessions and emits secret-scrubbed text for the miner. Has a self-test.
- [ ] Dry run on this repo (`/defend cram` → scratch dir) produces pages that pass `check.py` and open in a browser with zero console errors (chrome-devtools MCP).
- [ ] Generated course includes run page with verified/unverified badges, decisions with alternatives, components high+low level, docs-vs-code page.
- [ ] Registered: `.claude-plugin/plugin.json`, `marketplace.json` description, README section, site `index.astro` entry. `cd site && npm run build && npm test` pass.

## Unresolved Questions
- [ ] 

## Tasks
1. Skeleton: `skills/defend/SKILL.md` (hard rules, phases 0-6 w/ Done when, intensity table, close step). Verify: read-through vs spec checklist.
2. `roles/scout.md`: shared rules block + briefs (run-build, structure-map, component-reader, docs-inventory, transcript-miner, stack-researcher, design-reader) + note format. Verify: each brief names output file + fields.
3. `PAGE-FORMAT.md` (page order, per-page content by level, decision card = ADR shape, quiz rules, level tags) + `assets/` template (style.css, app.js, page.html skeleton) + vendored mermaid. Verify: open skeleton page in browser, all widgets work, no console errors.
4. `scripts/transcripts.py` (copy recall path rule + text_of, scrub secrets, per-session user-message stats for hands-off measure) + self-test. Verify: run self-test; run on this repo.
5. `scripts/check.py` + self-test. Verify: passes on good fixture, fails on broken link fixture.
6. Dry run on this repo at `cram` into scratchpad. Verify: check.py + browser console clean. Fix skill text from what the run exposed.
7. Register in plugin.json, marketplace.json, README, site index.astro. Verify: `npm run build && npm test` in site.
8. Commit per task; push branch; `/checkpoint` after dry run.

## Progress
- 2026-12-06: tasks 1-7 done, pushed feat/defend-skill. Dry run (cram, this repo) -> scratchpad/learn: check.py ok, Playwright 8 pages 0 console errors, mermaid rendered, no overflow 1280/390. Site build/verify/smoke pass.
- Open: landing-page stop for defend (needs new Oz mascot); mermaid.min.js 5.5MB committed; hands-off ignores Bash edits (shortcut noted in transcripts.py).
