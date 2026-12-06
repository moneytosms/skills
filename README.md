<p>
  <a href="https://moneytosms.github.io/skills/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/skills-dark.svg">
      <source media="(prefers-color-scheme: light)" srcset="./assets/readme/skills-light.svg">
      <img alt="/skills: general skills, odd bits and bobs" src="./assets/readme/skills-light.svg" width="100%">
    </picture>
  </a>
</p>

# General Skills, Odd Bits And Bobs

[![skills.sh](https://skills.sh/b/moneytosms/skills)](https://skills.sh/moneytosms/skills)

A grab bag of small Claude Code skills, collected and built from here and there. Some are useful, some are weird, all of them started as "I keep doing this by hand."

Every one is manual. You type the slash command, nothing fires on its own. They're short, readable and easy to bend. Fork them, steal the bits you like.

**[Website](https://moneytosms.github.io/skills/)** · **[Guide](https://moneytosms.github.io/skills/guide/)**

## Install

Pick whichever road suits you. There's no place like `~/.claude`.

<details open>
<summary><strong>Claude Code plugin</strong> (updates itself)</summary>

```
/plugin install moneytosms-skills --marketplace moneytosms/skills
```

Or from your shell:

```bash
claude plugin marketplace add moneytosms/skills
claude plugin install moneytosms-skills@moneytosms
```

</details>

<details open>
<summary><strong>Any other agent, or editable files</strong> (manual updates)</summary>

```bash
npx skills add moneytosms/skills
```

One skill only: `npx skills add moneytosms/skills --skill offload`

</details>

<details open>
<summary><strong>By hand</strong></summary>

```bash
git clone https://github.com/moneytosms/skills
ln -s "$PWD/skills/skills/offload" ~/.claude/skills/offload
```

</details>

What each skill needs besides Claude Code: `/offload` the backends it calls (`codex` logged in, `agy` or `opencode`); `/recall` and `/defend` Python 3; `/study-notes-builder` Typst; `/windows-cleanup` PowerShell 7; `/project-showcase` Node 24 for the site it builds. `/tuneup` needs nothing else.

## The Bag

### `/offload`: when the chores pile up

Summaries, greps and log explanations don't need your main model or a bite of your usage. `/offload` hands one low-judgment task to a model that isn't Claude: Codex on `gpt-6-luna`, Antigravity on Gemini Flash, or a free opencode model for public repos. Claude writes the prompt, reads a short answer back and spot-checks the `file:line` refs.

```
/offload codex summarize desktop/.config/hypr/hyprland.lua
offload codex (gpt-6-luna) DONE in 50s. Full answer: .../answer.md
```

It refuses prompts that look like they hold a secret, free models on repos it can't confirm are public, and edits on a dirty tree.

### `/recall`: when the agent keeps repeating itself

Same failed command, same retry loop, same correction typed last week. `/recall` mines past sessions for failed and blocked tool calls, retry loops, heavy sessions and your corrections. Scripts count, Haiku reads, Claude judges. You get a ranked report with evidence, and it writes only the fixes you approve.

### `/defend`: when you built it with AI and can't explain it

Interview tomorrow, hackathon judges in an hour, and you can't say how your own project starts, where a module lives, or why it's fast. `/defend` sends Haiku scouts through the code, docs, git history and your past sessions, checks the docs against the code, runs the startup commands, then builds one offline multipage course: run it, architecture, folder map, components, the stack itself, system design, every decision with its alternatives, and the questions a judge will ask. Pick `cram`, `standard` or `deep`.

### `/tuneup`: when the machine is slow and nobody knows why

A swarm of read-only Haiku agents audits hardware, firmware, crash logs, disk, software and services on Linux, macOS or Windows. You get a ranked report with safety tiers, then only the fixes you approve, each previewed and measured.

### The Rest

- [`/project-showcase`](./skills/project-showcase/SKILL.md): turns a repo into a landing page, a searchable guide, a redesigned README and repo metadata. [This site](https://moneytosms.github.io/skills/) is its output.
- [`/study-notes-builder`](./skills/study-notes-builder/SKILL.md): builds one polished PDF of study notes from lecture slides, notes or a topic list, with Typst.
- [`/windows-cleanup`](./skills/windows-cleanup/SKILL.md): in-place Windows debloat that keeps your games, saves and configs. Read-only scans, an interview about what stays, then a phased PowerShell plan you run yourself.

## License

[MIT](./LICENSE). Timings quoted are single runs on one laptop.
