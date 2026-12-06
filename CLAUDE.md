# skills

> Manual Claude Code skills (`skills/<name>/`) plus an Astro site (`site/`) that renders their docs as a guide.

## Stack

- **Runtime:** Node (site/), Python 3 + bash (skills/*/scripts)
- **Framework:** Astro (site/), skills = markdown SKILL.md + scripts
- **Key deps:** gsap, pagefind, @playwright/test

Skills repo. Commands below are for the **website only** (`site/`). Each skill under `skills/` has its own test suite (or none); check that skill's folder, e.g. `bash skills/offload/scripts/offload.test.sh`.

- **Test (site):** `cd site && npm test` (smoke); `npm run verify`
- **Lint (site):** `cd site && npm run check` (astro check)
- **Format:** none configured
- **Build (site):** `cd site && npm run build`
- **Deploy:** push to `main`; `.github/workflows/pages.yml` builds and publishes to GitHub Pages

## Tooling

- **ctx7**: `npx ctx7 library <name> <query>` before touching any external API. Never rely on training data for library APIs.

## Context rules

- Flag before any phase that risks one context window.
- Running low → `/checkpoint`, then stop. SessionStart hook will surface it.
- All commands must work headless.

## Error protocol

- **Minor** (typo, wrong flag): note inline, continue.
- **Major** (wrong architecture, repeated mistake):
  1. Append to `.claude/errors.md`
  2. If pattern → create `.claude/skills/<name>/SKILL.md`
  3. If approach changes → append to **Learned rules** below

## Crew

Plugin `crew`: `/crew:run`, `/crew:status`, `/crew:ask`, `/crew:send`, `/crew:land`, `/crew:board`, `/crew:offload`, `/crew:ship`, `/crew:commit`, `/crew:checkpoint`. Routing: `.crew/dispatch.json` (copy from the plugin's `templates/dispatch.json` to override).
Agents: `crew:scout` and `crew:verifier` (haiku), `crew:reviewer` (sonnet). Tickets via mattpocock-skills (`/to-spec`, `/to-tickets`, `/triage`).

## Folder map

Append the reference to each major folder here and what it contains. Each major dir has a `CLAUDE.md`. Follow the route to find the sections you need.

- `skills/<name>/`: SKILL.md + roles/ (agent briefs) + scripts/ + references/. Self-contained: never import across skills.
- `site/`: Astro landing page + guide; guide sources in `site/site.config.mjs`. New skill → also add a stop in `site/src/pages/index.astro`, `.claude-plugin/plugin.json`, README, banner SVGs.
- `docs/superpowers/specs/`: design docs.

## Scoped rules

`.claude/rules/` files load by glob match. Add per-project.

<!-- api.md → src/api/** | db.md → src/db/** -->

## Learned rules

<!-- Claude appends here on major errors. Do not delete. -->
