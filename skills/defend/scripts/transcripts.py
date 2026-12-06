#!/usr/bin/env python3
"""transcripts.py --cwd DIR --out RUN [--max-sessions N] | --self-test

Reads this project's Claude Code transcripts (~/.claude/projects/<cwd slug>/*.jsonl), no model calls.
Writes:
  RUN/transcripts/stats.json   sessions, date span, hands-off ratio per area
  RUN/transcripts/b*.md        condensed, secret-scrubbed session excerpts for the Haiku miner
Prints one summary line. No transcripts -> writes nothing, prints "transcripts: none".

Hands-off: a user prompt is a "directive" when it is short ("continue", "do these tickets").
Each edit Claude made is weighed by the last NON-directive prompt before it in that session: under
STEER_WORDS words (or none) = hands-off, so "continue" after a detailed spec still counts as steered.
An area's hands_off is the share of its edits that were hands-off. High = explain it more.
shortcut: edits made through Bash (sed, heredocs) are not seen; upgrade if courses misjudge areas.
"""
import argparse, collections, json, re, sys, tempfile
from pathlib import Path

PROJECTS = Path.home() / ".claude" / "projects"
BATCH_CHARS = 60_000
MAX_BATCHES = 6
STEER_WORDS = 25
EDIT_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
NESTED = {"src", "app", "lib", "packages", "crates", "apps", "internal", "pkg", "cmd", "skills"}
SKIP_PROMPT = re.compile(r"^\s*(<|\[Request interrupted|Base directory for this skill|Caveat:)")
DIRECTIVE = re.compile(r"^(continue|go|go on|go ahead|yes|yep|ok|okay|sure|proceed|next|do it|ship it|keep going|"
                       r"lgtm|looks good|fix it|do (these|the|all|that)\b.*|run it|try again|retry)\W*$", re.I)
SECRETS = [
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----", re.S),
    re.compile(r"\b(sk|pk|rk)-[A-Za-z0-9_\-]{16,}"),
    re.compile(r"\b(ghp|gho|ghs|ghu|github_pat)_[A-Za-z0-9_]{20,}"),
    re.compile(r"\bxox[abprs]-[A-Za-z0-9\-]{10,}"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\beyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}"),
    re.compile(r"(?i)\b(api[_-]?key|secret|token|password|passwd|auth)\b(\s*[:=]\s*|\s+)['\"]?[^\s'\"]{8,}"),
    re.compile(r"\b[A-Fa-f0-9]{32,}\b"),
    re.compile(r"\b[A-Za-z0-9+/]{40,}={0,2}"),
]


def project_dir(cwd: str) -> Path:  # same rule as recall/scripts/collect.py
    return PROJECTS / re.sub(r"[^A-Za-z0-9]", "-", cwd)


def text_of(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(b.get("text", "") if isinstance(b, dict) else str(b) for b in content
                         if not isinstance(b, dict) or b.get("type") in ("text", None))
    return ""


def scrub(s: str) -> str:
    for rx in SECRETS:
        s = rx.sub("[REDACTED]", s)
    return s


def is_directive(prompt: str) -> bool:
    p = prompt.strip()
    return bool(DIRECTIVE.match(p)) or len(p.split()) <= 3


def area(path: str, cwd: str) -> str | None:
    try:
        rel = Path(path).resolve().relative_to(Path(cwd).resolve())
    except (ValueError, OSError):
        return None
    parts = rel.parts
    if len(parts) == 1:
        return "(root)"
    if parts[0] in NESTED and len(parts) > 2:
        return f"{parts[0]}/{parts[1]}"
    return parts[0]


def parse_session(path: Path, cwd: str):
    s = {"id": path.stem, "title": "", "start": "", "end": "", "prompts": [], "replies": [], "edits": []}
    steer = 0  # words in the last non-directive prompt
    try:
        lines = path.open(encoding="utf-8", errors="replace")
    except OSError:
        return None
    for line in lines:
        try:
            o = json.loads(line)
        except ValueError:
            continue
        t = o.get("type")
        if t == "ai-title":
            s["title"] = o.get("aiTitle", "")
        if t not in ("user", "assistant"):
            continue
        ts = o.get("timestamp", "")
        s["start"] = s["start"] or ts
        s["end"] = ts or s["end"]
        content = (o.get("message") or {}).get("content")
        if t == "assistant":
            for b in content if isinstance(content, list) else []:
                if not isinstance(b, dict):
                    continue
                if b.get("type") == "tool_use" and b.get("name") in EDIT_TOOLS:
                    fp = (b.get("input") or {}).get("file_path") or (b.get("input") or {}).get("notebook_path")
                    a = area(fp, cwd) if fp else None
                    if a:
                        s["edits"].append((a, steer < STEER_WORDS, fp))
                elif b.get("type") == "text" and b.get("text", "").strip():
                    s["replies"].append(b["text"].strip())
            continue
        if isinstance(content, list) and any(isinstance(b, dict) and b.get("type") == "tool_result" for b in content):
            continue
        if o.get("isMeta"):
            continue
        text = text_of(content).strip()
        if text and not SKIP_PROMPT.match(text):
            s["prompts"].append(text)
            if not is_directive(text):
                steer = len(text.split())
    return s


def excerpt(s, cwd: str) -> str:
    parts = [f"## session {s['id']} · {s['title'] or 'untitled'} · {s['start'][:10]}"]
    for p in s["prompts"][:30]:
        tag = "DIRECTIVE" if is_directive(p) else "USER"
        parts.append(f"{tag}: {scrub(p[:600])}")
    files = collections.Counter(Path(fp).resolve().relative_to(Path(cwd).resolve()).as_posix()
                                for _, _, fp in s["edits"] if area(fp, cwd))
    if files:
        parts.append("FILES EDITED: " + "; ".join(f"{f} ×{n}" for f, n in files.most_common(25)))
    # replies explain the why; keep the longest few, they carry the reasoning
    for r in sorted(s["replies"], key=len, reverse=True)[:6]:
        parts.append(f"CLAUDE: {scrub(r[:700])}")
    return "\n".join(parts) + "\n"


def run(cwd: str, out: Path, max_sessions: int, pdir: Path | None = None) -> dict:
    pdir = pdir or project_dir(cwd)
    files = sorted(pdir.glob("*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True)[:max_sessions] if pdir.is_dir() else []
    sessions = [s for s in (parse_session(f, cwd) for f in files) if s and (s["prompts"] or s["edits"])]
    if not sessions:
        print("transcripts: none")
        return {}
    tdir = out / "transcripts"
    tdir.mkdir(parents=True, exist_ok=True)
    per = collections.defaultdict(lambda: [0, 0])
    prompts = directives = 0
    for s in sessions:
        prompts += len(s["prompts"])
        directives += sum(map(is_directive, s["prompts"]))
        for a, d, _ in s["edits"]:
            per[a][0] += 1
            per[a][1] += d
    areas = sorted(({"area": a, "edits": e, "hands_off": round(d / e, 2)} for a, (e, d) in per.items()),
                   key=lambda x: (-x["hands_off"], -x["edits"]))
    stats = {"sessions": len(sessions), "first": min(s["start"] for s in sessions)[:10],
             "last": max(s["end"] for s in sessions)[:10], "prompts": prompts,
             "directive_share": round(directives / prompts, 2) if prompts else 0, "areas": areas}
    (tdir / "stats.json").write_text(json.dumps(stats, indent=1))
    batches, cur = [], ""
    for s in sorted(sessions, key=lambda s: s["start"]):
        e = excerpt(s, cwd)
        if cur and len(cur) + len(e) > BATCH_CHARS:
            batches.append(cur)
            cur = ""
        cur += e + "\n"
    if cur:
        batches.append(cur)
    batches = batches[-MAX_BATCHES:]  # keep the newest when over budget
    for i, b in enumerate(batches, 1):
        (tdir / f"b{i}.md").write_text(b)
    print(f"transcripts: {len(sessions)} sessions {stats['first']}..{stats['last']}, "
          f"{len(batches)} batches, directive share {stats['directive_share']}")
    return stats


def self_test():
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        proj, pdir, out = td / "proj", td / "pdir", td / "out"
        (proj / "src" / "core").mkdir(parents=True)
        pdir.mkdir()
        rows = [
            {"type": "user", "timestamp": "2026-01-01T00:00:00Z", "message": {"content": "Build the parser in src/core. Keep it streaming because input files are huge, "
                                                                                  "emit tokens lazily, never load a whole file, and test it on a 2 GB fixture first please"}},
            {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Edit", "input": {"file_path": str(proj / "src/core/parse.py")}},
                                                          {"type": "text", "text": "Streaming parser done. key=sk-abcdefghijklmnopqrstuv"}]}},
            {"type": "user", "timestamp": "2026-01-02T00:00:00Z", "message": {"content": "continue"}},
            {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Edit", "input": {"file_path": str(proj / "src/core/lex.py")}}]}},
            {"type": "user", "message": {"content": "now add a ui for it"}},
            {"type": "user", "message": {"content": "go"}},
            {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Write", "input": {"file_path": str(proj / "ui/app.tsx")}}]}},
            {"type": "user", "message": {"content": [{"type": "tool_result", "content": "ok"}]}},
        ]
        (pdir / "s1.jsonl").write_text("\n".join(json.dumps(r) for r in rows))
        stats = run(str(proj), out, 10, pdir)
        by = {a["area"]: a["hands_off"] for a in stats["areas"]}
        assert by == {"ui": 1.0, "src/core": 0.0}, by
        assert stats["sessions"] == 1 and stats["prompts"] == 4 and stats["directive_share"] == 0.5, stats
        b = (out / "transcripts" / "b1.md").read_text()
        assert "sk-abc" not in b and "[REDACTED]" in b, b
        assert "DIRECTIVE: continue" in b and "src/core/parse.py" in b, b
        assert run(str(proj), td / "empty", 10, td / "nope") == {}
    print("self-test ok")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--cwd")
    ap.add_argument("--out")
    ap.add_argument("--max-sessions", type=int, default=60)
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        self_test()
    elif a.cwd and a.out:
        run(a.cwd, Path(a.out), a.max_sessions)
    else:
        ap.error("--cwd and --out required")
