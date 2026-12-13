/* 📇 공식 카드: 용어 사전(data/glossary.js)의 용어를 카드로 넘기며 공식 · 뜻을 외워요
 *   #/flash/<과목>   (math · geometry · physics)
 *   앞면: 용어 이름 → 누르면(또는 스페이스) 뒷면: 쉬운 뜻 · 공식 · 헷갈리는 점
 *   「😕 다시」 는 몇 장 뒤에 다시 나오고, 「🙂 알아요」 는 이번 판에서 빠져요.
 *   외운 기록은 story-flash-v1 { 용어: { ok: 맞힌 횟수, miss: 틀린 횟수, t: 마지막 날짜 } }
 */
(function () {
  "use strict";
  const S = window.STORY;
  const FKEY = "story-flash-v1";
  const SUBJ = { math: "미적분Ⅰ", geometry: "기하", physics: "역학과 에너지" };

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
  const read = () => { try { return JSON.parse(localStorage.getItem(FKEY)) || {}; } catch (e) { return {}; } };
  const write = (v) => { try { localStorage.setItem(FKEY, JSON.stringify(v)); } catch (e) { /* 무시 */ } };
  const today = () => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`; };
  function typeset(node) {
    if (window.renderMathInElement) window.renderMathInElement(node, { delimiters: [{ left: "$", right: "$", display: false }], throwOnError: false });
  }
  function shuffle(a) {
    const r = a.slice();
    for (let i = r.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [r[i], r[j]] = [r[j], r[i]]; }
    return r;
  }

  // 외운 정도: 0 처음 · 1 헷갈림(틀린 적이 더 많음) · 2 외움
  function level(rec) {
    if (!rec) return 0;
    return rec.ok > 0 && rec.ok >= rec.miss ? 2 : 1;
  }
  S.flashTerms = function (sid) {
    return (S.terms ? S.terms() : []).filter((x) => (x.subj || []).includes(sid) && (x.f || x.easy));
  };

  let run = null;   // { sid, mode, queue: [용어], total, done: 0, again: 0, flipped }

  function start(sid, mode) {
    const all = S.flashTerms(sid);
    const rec = read();
    let pick = all;
    if (mode === "weak") pick = all.filter((x) => level(rec[x.t]) !== 2);
    // 헷갈린 것 → 처음 보는 것 → 외운 것 순, 같은 칸 안에서는 섞기
    const by = [1, 0, 2].flatMap((lv) => shuffle(pick.filter((x) => level(rec[x.t]) === lv)));
    run = { sid, mode, queue: by, total: by.length, done: 0, again: 0, flipped: false };
  }

  function mark(ok) {
    const x = run.queue.shift();
    const rec = read();
    const r = rec[x.t] || { ok: 0, miss: 0 };
    if (ok) { r.ok++; run.done++; } else { r.miss++; run.again++; run.queue.splice(Math.min(3, run.queue.length), 0, x); }
    r.t = today();
    rec[x.t] = r;
    write(rec);
    run.flipped = false;
    S.render();
  }

  S.viewFlash = function (app, sid0) {
    const sid = SUBJ[sid0] ? sid0 : "math";
    const all = S.flashTerms(sid);
    const rec = read();
    const n2 = all.filter((x) => level(rec[x.t]) === 2).length;
    const n1 = all.filter((x) => level(rec[x.t]) === 1).length;
    app.append(el("h1", { class: "page-title" }, "📇 공식 카드 · ", SUBJ[sid]));
    app.append(el("div", { class: "picks" }, Object.keys(SUBJ).map((k) =>
      el("a", { class: "chip" + (k === sid ? " on" : ""), href: `#/flash/${k}`, onclick: () => { run = null; } }, SUBJ[k]))));
    if (!all.length) { app.append(el("div", { class: "empty" }, "이 과목은 아직 카드가 없어요.")); return; }

    if (!run || run.sid !== sid) {
      // 시작 화면
      app.append(el("section", { class: "group flash-start" },
        el("p", {}, `용어 ${all.length}개 · `, el("b", {}, `외움 ${n2}`), ` · 헷갈림 ${n1} · 처음 ${all.length - n1 - n2}`),
        el("div", { class: "bar flash-bar" }, el("span", { class: "bar-o", style: `width:${Math.round((n2 / all.length) * 100)}%` })),
        el("p", { class: "muted small" }, "앞면의 용어를 보고 공식 · 뜻을 떠올린 다음 카드를 눌러 확인해요. 「😕 다시」 는 몇 장 뒤에 또 나와요. 키보드: 스페이스 뒤집기 · ← 다시 · → 알아요"),
        el("div", { class: "row" },
          el("button", { class: "btn big", type: "button", onclick: () => { start(sid, "all"); S.render(); } }, `▶ 전체 ${all.length}장`),
          all.length - n2 ? el("button", { class: "btn ghost", type: "button", onclick: () => { start(sid, "weak"); S.render(); } }, `😕 아직 못 외운 것만 ${all.length - n2}장`) : null)));
      return;
    }

    if (!run.queue.length) {
      app.append(el("section", { class: "group flash-start" },
        el("div", { class: "score" }, el("div", { class: "big" }, "🎉 끝!"),
          el("div", {}, `${run.total}장 모두 외웠어요 · 다시 본 횟수 ${run.again}번`)),
        el("div", { class: "row" },
          el("button", { class: "btn", type: "button", onclick: () => { start(sid, "all"); S.render(); } }, "한 번 더"),
          el("button", { class: "btn ghost", type: "button", onclick: () => { run = null; S.render(); } }, "처음 화면"))));
      return;
    }

    const x = run.queue[0];
    const back = el("div", { class: "flash-back" + (run.flipped ? "" : " hidden") },
      el("div", { class: "term-sec" }, el("b", {}, "🙂 쉽게 말하면"), el("div", { html: x.easy })),
      x.f ? el("div", { class: "term-sec term-f" }, el("b", {}, "📐 공식"), el("div", { html: x.f })) : null,
      x.tip ? el("div", { class: "term-sec term-tip" }, el("b", {}, "⚠ 헷갈리는 점"), el("div", { html: x.tip })) : null,
      x.ex ? el("details", { class: "term-sec" }, el("summary", {}, "✏️ 예시 보기"), el("div", { html: x.ex })) : null);
    const flip = () => { if (run.flipped) return; run.flipped = true; back.classList.remove("hidden"); hint.remove(); btns.classList.remove("hidden"); };
    const hint = el("div", { class: "flash-hint muted" }, "공식 · 뜻을 떠올려 보고 눌러서 확인");
    const card = el("section", { class: "group flash-card no-terms", role: "button", tabindex: "0", "aria-label": "카드 뒤집기", onclick: (e) => { if (!e.target.closest("details, a, button")) flip(); } },
      el("div", { class: "flash-front" }, el("b", {}, x.t), x.alias && x.alias.length ? el("small", { class: "muted" }, x.alias.join(" · ")) : null),
      run.flipped ? null : hint, back);
    const btns = el("div", { class: "row flash-btns" + (run.flipped ? "" : " hidden") },
      el("button", { class: "btn ghost", type: "button", onclick: () => mark(false) }, "😕 다시"),
      el("button", { class: "btn", type: "button", onclick: () => mark(true) }, "🙂 알아요"));
    const left = run.queue.length;
    app.append(
      el("div", { class: "flash-prog" }, el("span", { class: "muted" }, `${run.done}/${run.total} 외움 · 남은 카드 ${left}`),
        el("button", { class: "link", type: "button", onclick: () => { run = null; S.render(); } }, "그만하기")),
      el("div", { class: "bar flash-bar" }, el("span", { class: "bar-o", style: `width:${Math.round((run.done / run.total) * 100)}%` })),
      card, btns);
    typeset(card);
    card.focus({ preventScroll: true });
  };

  // 키보드: 스페이스 / 엔터 뒤집기 · ← 다시 · → 알아요
  document.addEventListener("keydown", (e) => {
    if (!run || !/^#\/flash/.test(location.hash) || !run.queue.length) return;
    if (/INPUT|TEXTAREA|SELECT/.test(document.activeElement && document.activeElement.tagName)) return;
    if (document.querySelector("body > .modal")) return;
    const card = document.querySelector(".flash-card");
    if (!card) return;
    if ((e.key === " " || e.key === "Enter") && !run.flipped) { e.preventDefault(); card.click(); }
    else if (run.flipped && e.key === "ArrowLeft") { e.preventDefault(); mark(false); }
    else if (run.flipped && (e.key === "ArrowRight" || e.key === " " || e.key === "Enter")) { e.preventDefault(); mark(true); }
  });
})();
