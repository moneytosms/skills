#!/usr/bin/env python3
"""check.py OUT_DIR [--files LIST] | --self-test

Static check of a generated /defend course. Exits 1 on any problem, printing each one.
  - assets present: style.css, app.js, course.js (mermaid.min.js optional)
  - assets/course.js is `window.DEFEND = <strict JSON>;` with title, built, pages, index
  - every page in course.js exists; every index entry's link resolves
  - every internal href/src resolves, including #anchors
  - tags balance; no leftover {{placeholders}}
  - every quiz's data-answer points at a real option
  - LIST (one repo path per line): each path is mentioned somewhere in the course
"""
import argparse, json, re, sys, tempfile
from html.parser import HTMLParser
from pathlib import Path

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
ASSETS = ["style.css", "app.js", "course.js"]  # mermaid.min.js optional: app.js falls back to the CDN
LEVELS = {"cram", "standard", "deep"}


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids, self.links, self.stack, self.errors, self.text = set(), [], [], [], []
        self.quizzes, self._quiz = [], None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.add(a["id"])
        for k in ("href", "src"):
            if a.get(k):
                self.links.append(a[k])
        if "class" in a and "quiz" in a["class"].split():
            self._quiz = [a.get("data-answer"), 0, len(self.stack)]
            self.quizzes.append(self._quiz)
        if tag == "button" and self._quiz and any(t == "div" for t in self.stack[self._quiz[2]:]):
            self._quiz[1] += 1
        if a.get("data-level") and a["data-level"] not in LEVELS:
            self.errors.append(f"bad data-level {a['data-level']!r}")
        if tag not in VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID and self.stack and self.stack[-1] == tag:
            self.stack.pop()

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if tag in self.stack:
            while self.stack and self.stack.pop() != tag:
                pass
            if self._quiz and len(self.stack) <= self._quiz[2]:
                self._quiz = None
        else:
            self.errors.append(f"stray </{tag}>")

    def handle_data(self, data):
        self.text.append(data)


def check(out: Path, files: list[str]) -> list[str]:
    probs = []
    for a in ASSETS:
        if not (out / "assets" / a).is_file():
            probs.append(f"missing assets/{a}")
    course = {}
    cj = out / "assets" / "course.js"
    if cj.is_file():
        m = re.fullmatch(r"\s*window\.DEFEND\s*=\s*(.*?);?\s*", cj.read_text(), re.S)
        try:
            course = json.loads(m.group(1)) if m else {}
        except ValueError as e:
            probs.append(f"course.js is not strict JSON: {e}")
        for k in ("title", "built", "pages", "index"):
            if course and k not in course:
                probs.append(f"course.js missing {k!r}")
        if course.get("built") and course["built"] not in LEVELS:
            probs.append(f"course.js built={course['built']!r}")

    pages = {}
    for f in sorted(out.rglob("*.html")):
        p = Page()
        raw = f.read_text(encoding="utf-8", errors="replace")
        p.feed(raw)
        p.close()
        pages[f.resolve()] = p
        rel = f.relative_to(out).as_posix()
        probs += [f"{rel}: {e}" for e in p.errors]
        open_tags = [t for t in p.stack if t not in ("html", "body", "head", "p", "li")]
        if open_tags:
            probs.append(f"{rel}: unclosed {open_tags[-3:]}")
        if "{{" in raw:
            probs.append(f"{rel}: leftover {{{{placeholder}}}}")
        for ans, n, _ in p.quizzes:
            if ans is None or not ans.isdigit() or int(ans) >= n:
                probs.append(f"{rel}: quiz data-answer={ans!r} but {n} options")

    def resolves(base: Path, link: str) -> str | None:
        if re.match(r"^(https?:|mailto:|data:|javascript:|#?$)", link):
            return None
        path, _, anchor = link.partition("#")
        target = (base.parent / path).resolve() if path else base.resolve()
        if not target.exists():
            return f"broken link {link}"
        if anchor and target in pages and anchor not in pages[target].ids:
            return f"missing anchor {link}"
        return None

    for f, p in pages.items():
        rel = f.relative_to(out.resolve()).as_posix()
        for link in p.links:
            err = resolves(f, link)
            if err:
                probs.append(f"{rel}: {err}")
    idx = out / "index.html"
    for pg in course.get("pages", []):
        err = resolves(idx, pg.get("href", ""))
        if err or not pg.get("href"):
            probs.append(f"course.js page: {err or 'no href'}")
    for it in course.get("index", []):
        err = resolves(idx, it.get("p", ""))
        if err:
            probs.append(f"course.js index {it.get('t')!r}: {err}")

    alltext = "\n".join("".join(p.text) for p in pages.values())
    missing = [x for x in files if x and x not in alltext]
    if missing:
        probs.append(f"{len(missing)} listed files never mentioned: " + ", ".join(missing[:20]) +
                     (f" (+{len(missing) - 20} more)" if len(missing) > 20 else ""))
    if not pages:
        probs.append("no .html pages")
    return probs


def self_test():
    with tempfile.TemporaryDirectory() as td:
        out = Path(td)
        (out / "assets").mkdir()
        for a in ASSETS[:2]:
            (out / "assets" / a).write_text("")
        (out / "assets" / "course.js").write_text(json.dumps(
            {"title": "T", "built": "cram", "pages": [{"href": "index.html", "title": "Start"}, {"href": "01-run.html", "title": "Run"}],
             "index": [{"t": "main", "f": "src/main.rs", "p": "01-run.html#start", "d": "entry"}]}).join(["window.DEFEND = ", ";\n"]))
        (out / "index.html").write_text('<html><body><main><a href="01-run.html#start">go</a><p>src/main.rs</p>'
                                        '<div class="quiz" data-answer="1"><div class="opts"><button>a</button><button>b</button></div></div></main></body></html>')
        (out / "01-run.html").write_text('<html><body><h2 id="start">Run</h2><img src="assets/style.css"></body></html>')
        assert check(out, ["src/main.rs"]) == [], check(out, ["src/main.rs"])
        (out / "01-run.html").write_text('<html><body><h2 id="x">Run</h2><a href="nope.html">x</a></div>{{T}}</body></html>')
        probs = check(out, ["src/main.rs", "src/gone.rs"])
        want = ["broken link nope.html", "missing anchor 01-run.html#start", "stray </div>", "leftover", "src/gone.rs"]
        for w in want:
            assert any(w in p for p in probs), (w, probs)
        (out / "index.html").write_text('<div class="quiz" data-answer="2"><div class="opts"><button>a</button><button>b</button></div></div>')
        assert any("quiz data-answer" in p for p in check(out, [])), check(out, [])
    print("self-test ok")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out", nargs="?")
    ap.add_argument("--files")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        self_test()
        sys.exit(0)
    if not a.out:
        ap.error("OUT_DIR required")
    files = Path(a.files).read_text().split("\n") if a.files else []
    probs = check(Path(a.out), [f.strip() for f in files])
    for p in probs:
        print("FAIL", p)
    print(f"check: {len(probs)} problem(s)" if probs else "check: ok")
    sys.exit(1 if probs else 0)
