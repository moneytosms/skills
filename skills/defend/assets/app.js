// defend course runtime. No dependencies; works from file://.
// Reads window.DEFEND (from assets/course.js): { title, built, pages: [{href, title}], index: [{t, f, p, d}] }
(() => {
  const D = window.DEFEND || { title: "Course", built: "deep", pages: [], index: [] };
  const LEVELS = ["cram", "standard", "deep"];
  const here = location.pathname.split("/").pop() || "index.html";
  const store = { get: k => { try { return localStorage.getItem("defend:" + D.title + ":" + k); } catch { return null; } },
                  set: (k, v) => { try { localStorage.setItem("defend:" + D.title + ":" + k, v); } catch {} } };

  // sidebar + pager from the page list, so every page shares one nav
  const side = document.getElementById("side");
  if (side) {
    const read = JSON.parse(store.get("read") || "[]");
    side.innerHTML = `<p class="brand"><a href="index.html">${D.title}</a></p><ol>` + D.pages.map((p, i) =>
      `<li><a href="${p.href}"${p.href === here ? ' aria-current="page"' : ""}${read.includes(p.href) ? ' class="read"' : ""}>` +
      `<span class="num">${String(i).padStart(2, "0")}</span>${p.title}</a></li>`).join("") + "</ol>";
    if (!read.includes(here)) { read.push(here); store.set("read", JSON.stringify(read)); }
  }
  const pager = document.querySelector(".pager");
  const at = D.pages.findIndex(p => p.href === here);
  if (pager && at >= 0) {
    const prev = D.pages[at - 1], next = D.pages[at + 1];
    pager.innerHTML = (prev ? `<a href="${prev.href}"><small>← previous</small>${prev.title}</a>` : "<span></span>") +
                      (next ? `<a href="${next.href}"><small>next →</small>${next.title}</a>` : "<span></span>");
  }

  // intensity switch: hides blocks deeper than the chosen level; can't go past what was built
  const built = LEVELS.indexOf(D.built);
  const setLevel = lv => {
    document.body.dataset.show = lv;
    store.set("level", lv);
    document.querySelectorAll(".levels button").forEach(b => b.setAttribute("aria-pressed", b.dataset.lv === lv));
  };
  document.querySelectorAll(".levels").forEach(box => {
    box.innerHTML = LEVELS.map((lv, i) => `<button type="button" data-lv="${lv}"${i > built ? " disabled title=\"not built at this level\"" : ""}>${lv}</button>`).join("");
    box.addEventListener("click", e => { const b = e.target.closest("button"); if (b && !b.disabled) setLevel(b.dataset.lv); });
    if (built < 2) box.insertAdjacentHTML("afterend", `<span class="levels-note">Built at ${D.built}. For more depth, run <code>/defend ${LEVELS.slice(built + 1).join("</code> or <code>/defend ")}</code>.</span>`);
  });
  const saved = store.get("level");
  setLevel(saved && LEVELS.indexOf(saved) <= built ? saved : D.built);

  // "where is X?" search over the static index
  document.querySelectorAll(".search").forEach(box => {
    const input = box.querySelector("input"), list = document.createElement("ul");
    list.hidden = true; box.append(list);
    input.addEventListener("input", () => {
      const q = input.value.trim().toLowerCase();
      const hits = q ? D.index.filter(x => (x.t + " " + x.f + " " + x.d).toLowerCase().includes(q)).slice(0, 12) : [];
      list.innerHTML = hits.map(x => `<li><a href="${x.p}">${x.t}<small>${x.f}</small></a></li>`).join("") ||
                       (q ? "<li><a>no match</a></li>" : "");
      list.hidden = !q;
    });
    input.addEventListener("keydown", e => { if (e.key === "Escape") { input.value = ""; list.hidden = true; } });
    document.addEventListener("click", e => { if (!box.contains(e.target)) list.hidden = true; });
  });
  document.addEventListener("keydown", e => {
    if (e.key === "/" && document.activeElement.tagName !== "INPUT") { const i = document.querySelector(".search input"); if (i) { e.preventDefault(); i.focus(); } }
  });

  // tabs
  document.querySelectorAll(".tabs").forEach(t => {
    const tabs = [...t.querySelectorAll('[role="tab"]')], panels = [...t.querySelectorAll('[role="tabpanel"]')];
    const pick = i => tabs.forEach((b, j) => { b.setAttribute("aria-selected", i === j); panels[j].hidden = i !== j; });
    tabs.forEach((b, i) => b.addEventListener("click", () => pick(i)));
    pick(0);
  });

  // step-through trace: one step lit at a time
  document.querySelectorAll(".trace").forEach(t => {
    const steps = [...t.querySelectorAll("li")];
    let i = 0;
    const ctl = document.createElement("div");
    ctl.className = "controls";
    ctl.innerHTML = '<button class="btn" data-d="-1">← back</button><button class="btn primary" data-d="1">next step →</button><button class="btn" data-d="0">all</button>';
    t.append(ctl);
    const show = () => steps.forEach((s, j) => { s.classList.toggle("on", j === i); s.classList.toggle("seen", j < i); });
    ctl.addEventListener("click", e => {
      const d = +e.target.dataset.d;
      if (e.target.dataset.d === "0") { steps.forEach(s => s.classList.add("on")); return; }
      if (!isNaN(d)) { i = Math.max(0, Math.min(steps.length - 1, i + d)); show(); }
    });
    show();
  });

  // quiz: data-answer = index of the right option
  document.querySelectorAll(".quiz").forEach(q => {
    const right = +q.dataset.answer, opts = [...q.querySelectorAll(".opts button")];
    opts.forEach((b, i) => b.addEventListener("click", () => {
      b.classList.add(i === right ? "right" : "wrong");
      if (i === right) { opts.forEach(o => (o.disabled = true)); q.classList.add("done"); }
    }));
  });

  // copy buttons
  document.querySelectorAll("pre").forEach(pre => {
    const b = document.createElement("button");
    b.className = "copy"; b.type = "button"; b.textContent = "copy";
    b.addEventListener("click", () => {
      const text = (pre.querySelector("code") || pre).innerText;
      (navigator.clipboard ? navigator.clipboard.writeText(text) : Promise.reject()).then(
        () => (b.textContent = "copied"), () => (b.textContent = "select + copy"));
      setTimeout(() => (b.textContent = "copy"), 1500);
    });
    pre.append(b);
  });

  // reveal on scroll
  const io = "IntersectionObserver" in window && new IntersectionObserver(es => es.forEach(e => {
    if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); }
  }), { rootMargin: "0px 0px -8% 0px" });
  document.querySelectorAll("main > h2, main > .card, main > .grid, main > .decision, main > .mermaid, main > .quiz, main > .trace")
    .forEach(el => { if (io) { el.classList.add("reveal"); io.observe(el); } });

  // diagrams: nodes may link to pages via `click Node href "page.html"`
  const draw = () => {
    const dark = matchMedia("(prefers-color-scheme: dark)").matches;
    mermaid.initialize({ startOnLoad: false, securityLevel: "loose", theme: dark ? "dark" : "neutral", fontFamily: "inherit" });
    mermaid.run({ querySelector: ".mermaid" });
  };
  if (document.querySelector(".mermaid")) {
    if (window.mermaid) draw();
    else { // no local copy: fall back to the pinned CDN build
      const s = document.createElement("script");
      s.src = "https://cdn.jsdelivr.net/npm/mermaid@12.4.1/dist/mermaid.min.js";
      s.onload = draw; document.head.append(s);
    }
  }
})();
