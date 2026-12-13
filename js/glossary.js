/* 📖 용어 사전: 문제 · 해설 속 수학 · 물리 용어(역함수, 극값, 단열 과정 …)를 누르면 뜻 · 공식 · 예시가 떠요
 *   STORY.addTerms([{ t, alias, subj, easy, f, ex, tip, see }])   용어 넣기 (data/glossary.js)
 *     t     : 용어 이름 (화면에 보이는 글자 그대로 찾아요)
 *     alias : 같은 뜻으로 찾을 다른 글자들 (예: "극댓값" → 극값 설명)
 *     subj  : 이 용어에 밑줄을 그을 과목 id 들 (math · geometry · physics …)
 *     easy  : 쉬운 말 뜻 (html, $수식$ 가능)   f : 공식 (html)   ex : 짧은 예시   tip : 헷갈리는 점
 *     see   : 함께 보면 좋은 용어 이름들
 *   STORY.linkTerms(el)   el 안 글자에서 용어를 찾아 점선 밑줄 (app.js typeset 이 부름)
 *   STORY.openTerm(이름)  뜻 창 열기     STORY.openTerms()  용어 전체 보기 (검색)
 */
(function () {
  "use strict";
  const S = window.STORY;
  const TERMS = [];          // 등록 순서 그대로 (전체 보기 순서)
  const BY = new Map();      // 이름 · 다른 이름 → 용어
  let re = null;             // 모든 이름을 긴 것부터 묶은 정규식

  S.addTerms = function (list) {
    list.forEach((x) => {
      if (BY.has(x.t)) return;
      TERMS.push(x);
      [x.t].concat(x.alias || []).forEach((n) => { if (!BY.has(n)) BY.set(n, x); });
    });
    re = null;
  };
  S.terms = () => TERMS.slice();

  function regex() {
    if (re) return re;
    const names = Array.from(BY.keys()).sort((a, b) => b.length - a.length)
      .map((n) => n.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"));
    re = names.length ? new RegExp(names.join("|"), "g") : null;
    return re;
  }

  function el(tag, attrs = {}, ...kids) {
    const e = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (v == null || v === false) continue;
      if (k === "class") e.className = v;
      else if (k === "html") e.innerHTML = v;
      else if (k.startsWith("on") && typeof v === "function") e.addEventListener(k.slice(2), v);
      else e.setAttribute(k, v === true ? "" : v);
    }
    e.append(...kids.flat().filter((x) => x != null && x !== false));
    return e;
  }
  function typeset(node) {
    if (window.renderMathInElement) {
      window.renderMathInElement(node, { delimiters: [{ left: "$", right: "$", display: false }], throwOnError: false });
    }
  }

  // ── 밑줄 긋기
  // 수식(KaTeX) · 버튼(보기 고르기) · 입력 칸 · 이미 그은 용어 · 그림 안은 건드리지 않아요
  const SKIP = ".katex, button, a, input, textarea, select, label, .term, script, style, svg, .no-terms, .keys, .ink-modal";
  // 같은 용어는 한 덩어리(문제 글 · 해설 · 풀이 한 줄 …)에서 처음 한 번만 — 밑줄이 너무 많으면 읽기 어려워요
  const BLOCK = ".item-q, .explain, .steps-sol li, .answer, .passage, p, li, td, .concept, .item";
  const OFF = new Set(["reading", "english", "ethics", "eastasia", "korean", "programming"]);

  function subjectOf(node) {
    const e = node.parentElement && node.parentElement.closest("[data-id]");
    const id = e && e.getAttribute("data-id");
    if (id && id.includes("/")) return id.split("/")[0];
    const p = location.hash.replace(/^#\/?/, "").split("/");
    return ["s", "wrong", "test", "guide", "note", "star", "hot", "cram"].includes(p[0]) ? p[1] || null : null;
  }

  S.linkTerms = function (root) {
    if (!root || !TERMS.length || !regex()) return;
    const r = regex();
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode(n) {
        if (!n.nodeValue || n.nodeValue.trim().length < 2) return NodeFilter.FILTER_REJECT;
        const p = n.parentElement;
        if (!p || p.closest(SKIP)) return NodeFilter.FILTER_REJECT;
        return NodeFilter.FILTER_ACCEPT;
      },
    });
    const nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    const seen = new WeakMap();   // 덩어리 → 이미 그은 용어
    nodes.forEach((n) => {
      const sid = subjectOf(n);
      if (sid && OFF.has(sid)) return;
      const block = n.parentElement.closest(BLOCK) || root;
      let done = seen.get(block);
      if (!done) {
        done = new Set(Array.from(block.querySelectorAll(".term")).map((x) => x.dataset.term));
        seen.set(block, done);
      }
      const text = n.nodeValue;
      const parts = [];
      let last = 0, m;
      r.lastIndex = 0;
      while ((m = r.exec(text))) {
        const x = BY.get(m[0]);
        if (!x || done.has(x.t) || (sid && x.subj && !x.subj.includes(sid))) continue;
        done.add(x.t);
        if (m.index > last) parts.push(document.createTextNode(text.slice(last, m.index)));
        parts.push(el("span", { class: "term", role: "button", tabindex: "0", "data-term": x.t, title: "눌러서 뜻 보기" }, m[0]));
        last = m.index + m[0].length;
      }
      if (!parts.length) return;
      if (last < text.length) parts.push(document.createTextNode(text.slice(last)));
      n.replaceWith(...parts);
    });
  };

  // 누르면 뜻 창 (문제 카드의 다른 동작 — 채점 · 펼치기 — 은 막아요)
  document.addEventListener("click", (e) => {
    const t = e.target.closest && e.target.closest(".term");
    if (!t) return;
    e.preventDefault(); e.stopPropagation();
    S.openTerm(t.dataset.term);
  }, true);
  document.addEventListener("keydown", (e) => {
    if ((e.key === "Enter" || e.key === " ") && e.target.classList && e.target.classList.contains("term")) {
      e.preventDefault(); S.openTerm(e.target.dataset.term);
    }
  });

  // ── 뜻 창
  function modal(title, body) {
    document.querySelectorAll("body > .modal.term-modal").forEach((m) => m.remove());
    const close = () => { wrap.remove(); document.removeEventListener("keydown", esc); };
    const esc = (e) => { if (e.key === "Escape") close(); };
    const wrap = el("div", { class: "modal term-modal", onclick: (e) => { if (e.target === wrap) close(); } },
      el("div", { class: "mbox", role: "dialog", "aria-label": title },
        el("div", { class: "mhd" }, el("b", {}, title), el("button", { class: "x", type: "button", "aria-label": "닫기", onclick: close }, "✕")),
        body));
    document.addEventListener("keydown", esc);
    document.body.append(wrap);
    typeset(body);
    return close;
  }
  const SUBJ = { math: "미적분Ⅰ", geometry: "기하", physics: "역학과 에너지" };

  S.openTerm = function (name) {
    const x = BY.get(name);
    if (!x) return;
    const body = el("div", { class: "mbd term-body" },
      x.subj ? el("div", { class: "term-subj" }, x.subj.map((s) => el("span", { class: "chip" }, SUBJ[s] || s))) : null,
      el("div", { class: "term-sec" }, el("b", {}, "🙂 쉽게 말하면"), el("div", { html: x.easy })),
      x.f ? el("div", { class: "term-sec term-f" }, el("b", {}, "📐 공식"), el("div", { html: x.f })) : null,
      x.ex ? el("div", { class: "term-sec" }, el("b", {}, "✏️ 예시"), el("div", { html: x.ex })) : null,
      x.tip ? el("div", { class: "term-sec term-tip" }, el("b", {}, "⚠ 헷갈리는 점"), el("div", { html: x.tip })) : null,
      x.see && x.see.length ? el("div", { class: "term-see" }, el("span", { class: "muted" }, "함께 보기 "),
        x.see.filter((n) => BY.has(n)).map((n) => el("button", { class: "chip", type: "button", onclick: () => S.openTerm(n) }, n))) : null,
      el("div", { class: "row" },
        el("button", { class: "btn ghost small term-all", type: "button", onclick: () => S.openTerms() }, "📖 용어 전체 보기"),
        S.viewFlash && x.subj && x.subj[0] ? el("a", { class: "btn ghost small", href: `#/flash/${x.subj[0]}` }, "📇 카드로 외우기") : null));
    modal("📖 " + x.t, body);
  };

  S.openTerms = function (sid) {
    const list = el("div", { class: "term-list" });
    const q = el("input", { class: "input", type: "search", placeholder: "용어 찾기 (예: 역함수, 단열)", "aria-label": "용어 찾기" });
    let cur = sid || "";
    const tabs = el("div", { class: "term-tabs" });
    function paint() {
      tabs.replaceChildren(...[["", "전체"], ["math", "미적분Ⅰ"], ["geometry", "기하"], ["physics", "역학과 에너지"]].map(([v, t]) =>
        el("button", { class: "chip" + (cur === v ? " on" : ""), type: "button", onclick: () => { cur = v; paint(); } }, t)));
      const k = q.value.trim();
      const hits = TERMS.filter((x) => (!cur || (x.subj || []).includes(cur)) &&
        (!k || [x.t].concat(x.alias || []).some((n) => n.includes(k)) || (x.easy || "").includes(k)));
      list.replaceChildren(...(hits.length ? hits.map((x) =>
        el("button", { class: "term-row", type: "button", onclick: () => S.openTerm(x.t) },
          el("b", {}, x.t), el("span", { class: "muted", html: plain(x.easy) }))) : [el("p", { class: "muted" }, "찾는 용어가 없어요")]));
      typeset(list);
    }
    q.addEventListener("input", paint);
    const body = el("div", { class: "mbd" }, q, tabs, list);
    modal("📖 용어 사전", body);
    paint();
    q.focus();
  };
  // 목록에서 한 줄 미리보기: 태그를 빼고 첫 문장만
  function plain(html) {
    const s = String(html || "").replace(/<[^>]+>/g, "");
    const i = s.search(/[.!?]\s|다\.|요\./);
    let t = i > 0 && i < 70 ? s.slice(0, i + 2) : s.slice(0, 70) + (s.length > 70 ? "…" : "");
    if ((t.match(/\$/g) || []).length % 2) t = t.slice(0, t.lastIndexOf("$")) + "…";   // 수식이 반만 잘리지 않게
    return t;
  }
})();
