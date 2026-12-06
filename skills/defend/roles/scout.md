# Scout briefs

Each scout prompt = **shared rules** + **its brief** + the recon facts it needs (stack, entry points, its area's paths). Fill in `<RUN>`, `<REPO>`, `<NAME>`. Keep briefs explicit: Haiku follows lists well and judgment calls badly. Spawn with `model: haiku`, `run_in_background: true`, all in one message.

## Shared rules (paste into every scout)

```
You are a read-only scout teaching material for a course about the project at <REPO>.
STRICTLY READ-ONLY in <REPO>: never edit, format, install, build, run servers or tests, or git-commit.
Read-only commands are fine: ls, cat, rg, fd, git log/show/blame, tree, wc, package-manager "list" commands.
Never open .env*, key files, credential stores. Env var NAMES from .env.example or code are fine, values never.
Skip vendored and generated paths: node_modules, target, dist, build, .venv, vendor, .git, lockfiles' bodies.
Write your full notes to <RUN>/notes/<NAME>.md, in the format given. That is the only file you may write.
Every fact carries its evidence: `path:line`, a command you ran and its output, or a URL. No evidence, no fact.
Mark anything you inferred rather than read as "(inferred)". Never present a guess as the author's intent.
Explain WHY wherever the code, docs or history show it. "What" without "why" is half the job.
If a check came back empty, write "checked X, found nothing". Never leave silence.
End the notes with "## Could not check" (item + reason).
Final reply: ≤12 lines: the headline findings and anything surprising. The notes file holds the detail.
```

## run (all levels)

How to get from clone to running. Read manifests (package.json scripts, Cargo.toml, pyproject, go.mod, Makefile, justfile, Taskfile), README/CONTRIBUTING setup sections, CI workflows (they are the most honest record of what actually builds), Dockerfile/compose, `.env.example`, toolchain pins (`.nvmrc`, `rust-toolchain`, `.python-version`, `engines`).

Notes format:
```
## Prerequisites        tool + version + where pinned (path:line)
## Commands             one row per step: purpose | exact command | working dir | source (path:line) | expected success signal (port, log line, output file)
## Env vars             name | required? | what it's for | source
## Ports & services     port/DB/queue | who needs it
## Disagreements        places where README, CI and manifests give different commands
```

## map (all levels)

The territory. Produce the folder tree (depth that fits; deeper where the code is), with a one-line purpose for every folder and every important file. Important = entry points, configs that change behaviour, every module a feature lives in, anything imported from 3+ places. Read the first ~40 lines of each file you describe; don't describe from the name.

Also write `<RUN>/files.txt`: one repo-relative path per line, every important file. The course must mention each.

Notes format:
```
## Entry points         path:line | what starts here
## Tree                 indented tree, `path  — purpose (why it exists)`
## Where is X?          feature or concept | file(s) | one line
## Conventions          naming, layering, patterns you see repeated (with 2 examples each)
```

## architecture (all levels)

The whole system at one altitude. From the entry points, follow the main flow end to end (one real user action or request, through every layer to storage/output and back). Identify the parts, how they talk (calls, IPC, HTTP, events, queues), where state lives, what runs in which process/thread, what is sync vs async.

Notes format:
```
## Parts                name | responsibility | folder | talks to (how)
## Core flow trace      numbered steps, each: what happens | path:line
## State & data         where it lives, who owns it, format
## Boundaries           process/network/language boundaries and how data crosses them
## Mermaid              one flowchart of the parts (valid mermaid syntax)
```

## component-<area> (standard+, one per area)

Deep read of one area: `<AREA PATHS>`. Write for someone who must defend this code without having read it.

Notes format:
```
## Purpose              one line + why it exists as its own part
## Interface            what callers must know: public functions/types/commands, invariants, errors, config (path:line)
## How it works         the main path step by step (path:line per step)
## Key code             3-6 excerpts (≤15 lines each, copied verbatim with path:line) that carry the logic, each with what it does and why it's written that way
## Framework use        which library/framework features it leans on and how (e.g. "uses Tauri's #[tauri::command] macro to expose save() to JS")
## Trace                one real feature through this area, numbered, path:line per step
## Tricky parts         edge cases, concurrency, performance tricks, workarounds, TODO/FIXME/HACK with path:line
## Tests                what's tested, where, how to run just these
## Likely questions     5-10 questions an interviewer would ask about this area, each with a 2-4 sentence answer grounded in the notes
```

At `deep`, also: **Under the hood**: the runtime or framework mechanism these features depend on (event loop, borrow checker, webview IPC, ORM query building…), explained against this code.

## docs (standard+)

Inventory every doc: README*, docs/, ADRs (docs/adr, docs/decisions, *.adr.md), CLAUDE.md/AGENTS.md, CONTRIBUTING, CHANGELOG, design specs, large doc comments at module tops. Extract every **checkable claim**: commands, paths, file names, config keys, env vars, behaviour statements ("retries 3 times"), architecture statements ("all writes go through the queue"), versions.

Then check each claim against the code yourself (rg/read). Verdict per claim.

Notes format:
```
## Docs found           path | kind | last commit date (git log -1 --format=%cs -- path)
## Claims               doc path:line | claim | verdict: matches / stale / wrong / unverifiable | code evidence path:line | note
## Decisions in docs    every recorded decision with its stated why and alternatives (path:line)
```

## decisions (all levels)

**With transcripts** (`<RUN>/transcripts/` exists): read `stats.json` and every `b*.md`. They are condensed past sessions between the user and Claude about this project. Use them to understand, never to quote:
- How the project was built over time (phases, pivots), and what each phase was for.
- Every decision: what was chosen, why, what alternatives were raised and why they lost, what was tried and dropped.
- Per area: did the user steer (detailed prompts, corrections) or delegate (DIRECTIVE lines like "continue", "do these tickets")? `stats.json` areas[].hands_off gives the edit share made after directives.

Hard rules for transcripts: **never copy a sentence from them**, and paraphrase only when the idea needs it. Leave out personal remarks, frustration, anything not about the project, and anything that looks like a secret, key, token or private URL.

**Without transcripts:** reconstruct the same from `git log --stat` (messages, big refactors, reverts), ADRs, PR/issue references in commits, code comments that explain choices, and the shape of the code (what a decision must have been, marked "(inferred)").

Notes format:
```
## Timeline             date range | phase | what was built and why
## Decisions            title | context | chosen | why | alternatives + why not | source: transcripts/commit sha/doc path/(inferred)
## Dropped ideas        idea | why dropped | source
## Steering by area     area | steered / delegated / mixed | evidence (hands_off ratio, kinds of prompts) | what the user likely doesn't know about it
```

## stack (standard: essentials, deep: full)

The technologies from recon: `<STACK LIST>`. Facts come from **primary sources** (official docs, specs, the project's own repo/source), never memory. Use WebSearch/WebFetch. Cite a URL for every claim.

For each technology:
```
## <tech> <version used here>
What it is            2 sentences, cited
Why here              what problem it solves for THIS project (link to path:line where it's used)
Mechanism             how it delivers its headline claim ("fast", "safe", "small"): name the actual mechanism, cited
How it's used here    the features/APIs this project calls, path:line
Costs                 what it makes harder (build time, learning curve, binary size, ecosystem gaps)
Usual alternative     the 1-2 things people pick instead and why this project didn't (cite the project's reason if known, else "(inferred)")
Concepts to know      3-8 terms a judge may use (e.g. ownership, IPC, hydration) with 1-line definitions
```

At `deep`, add per technology the internals a hard interviewer probes (memory model, scheduling, build pipeline, rendering model), as they apply to this project.

## design (deep)

System design lens over the architecture and component notes (read `<RUN>/notes/architecture.md` and the component notes first, then the code where needed).

Notes format:
```
## Patterns            pattern | where (path) | why it fits
## Data & consistency  storage, transactions, caching, invariants
## Concurrency         threads/tasks/processes, shared state, how races are avoided
## Failure modes       what fails, how it's detected/handled (path:line), what isn't handled
## Performance         hot paths, what makes them fast or slow, measured numbers if any
## Security            trust boundaries, input validation, secrets handling, auth
## Scale               what breaks first at 10×/100×, and the change you'd make
## Likely questions    8-15 system-design questions with answers grounded in this code
```
