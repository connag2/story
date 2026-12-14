/* 스토리 공부방 — 과목 데이터(data/*.js)를 읽어 문제 풀이 화면을 만든다. */
(function () {
  "use strict";

  // ───────────────────────── 과목 등록
  const subjects = [];
  const MARKS = {};
  const CRAM = {};   // ⚡ 벼락치기 (data/cram.js)
  let marksDone = false;
  window.STORY = {
    addSubject(s) {
      s.units.forEach((u) => {
        u.groups.forEach((g, gi) => {
          g.items = g.items.map((it, ii) => toItem(it, `${s.id}/${u.id}/${gi}-${ii}`, s.mathInput));
        });
      });
      subjects.push(s);
    },
    // 과목 공부법 + 단원별 개념 설명 (data/guides.js)
    //   { how: "과목 공부법 html", units: { 단원id: "개념 html" } }
    addGuide(sid, g) {
      const s = subjects.find((x) => x.id === sid);
      if (!s) throw new Error(`과목 ${sid} 이 먼저 등록되어야 해요`);
      s.guide = g.how;
      Object.entries(g.units || {}).forEach(([uid, html]) => {
        const u = s.units.find((x) => x.id === uid);
        if (u) u.concept = html;
      });
    },
    // 풀이 과정 (data/solutions-*.js)
    //   { "단원id/묶음번호-문제번호": ["1단계 html", "2단계 html", ...] }   번호는 0부터
    addSolutions(sid, map) {
      const s = subjects.find((x) => x.id === sid);
      if (!s) throw new Error(`과목 ${sid} 이 먼저 등록되어야 해요`);
      const byId = new Map();
      s.units.forEach((u) => u.groups.forEach((g) => g.items.forEach((it) => byId.set(it.id, it))));
      Object.entries(map).forEach(([k, steps]) => {
        const it = byId.get(`${sid}/${k}`);
        if (!it) { (STORY._orphanSolutions = STORY._orphanSolutions || []).push(`${sid}/${k}`); return; }
        it.steps = Array.isArray(steps) ? steps : [steps];
      });
    },
    // 정답 이유 · 오답 정리 (data/explain-*.js ← node scripts/gen-explains.mjs)
    //   { "단원id/묶음번호-문제번호": ["정답 앞부분", "해설 html"] }
    //   정답 앞부분이 지금 문제의 정답과 안 맞으면 (문제 순서가 바뀌었으면) 붙이지 않고 STORY._orphanExplains 에 적어요.
    //   풀이 과정(steps)이 한 줄뿐이면 해설로 바꿔요 (해설에 그 내용이 들어 있어요). 두 줄 이상이면 그대로 둬요.
    addExplains(sid, map) {
      const s = subjects.find((x) => x.id === sid);
      if (!s) throw new Error(`과목 ${sid} 이 먼저 등록되어야 해요`);
      const byId = new Map();
      s.units.forEach((u) => u.groups.forEach((g) => g.items.forEach((it) => byId.set(it.id, it))));
      const plain = (x) => String(x || "").replace(/<[^>]+>/g, "").replace(/\s+/g, " ").trim();
      Object.entries(map).forEach(([k, [head, html]]) => {
        const it = byId.get(`${sid}/${k}`);
        if (!it || !plain(it.a).startsWith(head)) { (STORY._orphanExplains = STORY._orphanExplains || []).push(`${sid}/${k}`); return; }
        it.explain = html;
        if (!it.steps || it.steps.length < 2) it.steps = null;
      });
    },
    // 시험범위 (data/exam-scope.js) — 과목 데이터를 다 읽은 뒤에 불러요. 시험마다 한 번씩.
    //   { id: "2-2", term: 2(학기), no: 2(차), name: "2학년 2학기 2차",
    //     subjects: [{ sid?, name, count, range: [], have?: [[단원id, 설명]], need?: [] }] }
    //   sid 가 있는 과목은 그 과목 화면에도 범위가 나오고, 목록에 없는 과목은 「더 공부하기」로 내려가요.
    //   홈의 「학기 · 시험」 고르기에서 고른 시험이 지금 시험범위가 돼요 (기본은 마지막에 넣은 시험).
    addExam(scope) {
      if (!exams.length) exams.push(firstExamFromSubjects());
      scope.subjects.forEach((e) => {
        if (!e.sid) return;
        const s = subjects.find((x) => x.id === e.sid);
        if (!s) throw new Error(`시험범위의 과목 ${e.sid} 이 없어요`);
        (e.have || []).forEach(([uid]) => { if (!s.units.some((u) => u.id === uid)) throw new Error(`시험범위: ${e.sid} 에 단원 ${uid} 이 없어요`); });
      });
      exams.push(scope);
      useExam(getExamPick());
    },
    setExam(scope) { STORY.addExam(scope); },
    // 🎯 출제 예상 · 🔥 고난도 규칙 (data/marks.js)
    addMarks(map) { Object.assign(MARKS, map); marksDone = false; },
    addCram(map) { Object.assign(CRAM, map); },
    // 다른 파일에서 과목에 단원을 덧붙일 때 (예: data/reading-mock-2026-09.js)
    //   단원마다 after: "단원id" 를 주면 그 단원 바로 뒤에 끼워 넣어요
    addUnits(sid, units) {
      const s = subjects.find((x) => x.id === sid);
      if (!s) throw new Error(`과목 ${sid} 이 먼저 등록되어야 해요`);
      units.forEach((u) => {
        u.groups.forEach((g, gi) => {
          g.items = g.items.map((it, ii) => toItem(it, `${s.id}/${u.id}/${gi}-${ii}`, s.mathInput));
        });
        const at = u.after ? s.units.findIndex((x) => x.id === u.after) : -1;
        if (at >= 0) s.units.splice(at + 1, 0, u); else s.units.push(u);
      });
    },
  };

  // ───────────────────────── 학기 · 시험 고르기
  //   2학기 1차 범위는 과목 데이터(data/*.js)의 exam 에 들어 있어요 → 그 과목의 모든 단원이 범위
  //   단원에 term: 1 을 주면 1학기 단원이 돼요 (없으면 2학기)
  //   단원에 exam: "2-2" 를 주면 그 시험 단원이 돼요 → 같은 학기 다른 시험(예: 1차 「과목 전체」 범위)에는 안 들어가요
  const exams = [];
  const EXAM_PICK = "story-exam-pick-v1";
  const getExamPick = () => { try { return JSON.parse(localStorage.getItem(EXAM_PICK)) || {}; } catch (e) { return {}; } };
  function firstExamFromSubjects() {
    return {
      id: "2-1", term: 2, no: 1, name: "2학년 2학기 1차",
      subjects: subjects.filter((s) => s.exam && !s.exam.sid).map((s) => ({ sid: s.id, name: s.name, count: s.exam.count, range: s.exam.range, all: true })),
    };
  }
  // pick: { term, id } → 그 학기의 그 시험 (없으면 그 학기의 마지막 시험, 그 학기에 시험이 없으면 null)
  function useExam(pick) {
    const term = pick.term || (exams.length ? exams[exams.length - 1].term : 2);
    const inTerm = exams.filter((x) => x.term === term);
    const e = inTerm.find((x) => x.id === pick.id) || inTerm[inTerm.length - 1] || null;
    STORY.term = term;
    STORY.examScope = e;
    subjects.forEach((s) => { s.exam = e ? e.subjects.find((x) => x.sid === s.id) || null : null; });
  }
  function pickExam(pick) {
    try { localStorage.setItem(EXAM_PICK, JSON.stringify(pick)); } catch (e) { /* 무시 */ }
    useExam(pick);
  }
  const unitTerm = (u) => u.term || 2;
  // 지금 고른 시험범위에 이 단원이 들어가는지
  const inScope = (s, u) => !!(s.exam && (s.exam.all ? unitTerm(u) === STORY.term && (!u.exam || u.exam === STORY.examScope.id)
    : (s.exam.have || []).some(([id]) => id === u.id)));
  // 같은 학기의 다른 시험에 나오는 과목이면 그 시험 (지금 고른 시험에는 없을 때)
  const otherExamOf = (s) => exams.find((x) => x.term === STORY.term && x !== STORY.examScope && x.subjects.some((e) => e.sid === s.id)) || null;

  // [라벨, 문제, 정답(표시용), 인정 답(문자열|배열|null), 옵션] → 객체
  function toItem(arr, id, math) {
    const [label, q, a, ok, opt = {}] = arr;
    const okList = ok == null ? null : Array.isArray(ok) ? ok : [ok];
    const type = opt.type || (okList ? "input" : "self");
    return { id, label, q, a, ok: okList, type, math: !!math, ...opt };
  }

  // 🎯 출제 예상 · 🔥 고난도: 모든 과목이 등록된 뒤 한 번 계산해서 it.hot / it.hard 에 적어 둬요
  function applyMarks() {
    if (marksDone) return;
    marksDone = true;
    const hit = (rules, u, gi) => (rules || []).some((r) => r.endsWith("*") ? u.id.startsWith(r.slice(0, -1))
      : r.includes("/") ? r === `${u.id}/${gi}` : r === u.id);
    subjects.forEach((s) => {
      const m = MARKS[s.id] || {};
      s.units.forEach((u) => u.groups.forEach((g, gi) => {
        const hot = !!(u.hot || g.hot || hit(m.hot, u, gi));
        const hard = !!(g.hard || (g.stars || 0) >= 3 || hit(m.hard, u, gi));
        g.items.forEach((it) => {
          if (it.hot == null) it.hot = hot;
          if (it.hard == null) it.hard = hard;
        });
      }));
    });
  }
  function markChips(it) {
    if (!it.hot && !it.hard) return null;
    return h("span", { class: "marks" },
      it.hot ? h("span", { class: "mark hot", title: "학교 자료 · 교과서 단원 평가에서 나온 문제라 시험에 나올 가능성이 커요" }, "🎯 출제 예상") : null,
      it.hard ? h("span", { class: "mark hard", title: "고난도 문제" }, "🔥 고난도") : null);
  }

  // ───────────────────────── 저장소
  // progress: { 문제id: "o" | "x" },  times: { 문제id: 마지막으로 바꾼 시각 } — 기기 간 동기화 때 최신 것을 고르는 데 씀
  const KEY = "story-progress-v1", TKEY = "story-progress-t-v1", DKEY = "story-daily-v1";
  const load = (k) => { try { return JSON.parse(localStorage.getItem(k)) || {}; } catch (e) { return {}; } };
  const store = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* 저장 불가 환경 */ } };
  let progress = load(KEY), times = load(TKEY);
  const listeners = [];
  function save() {
    store(KEY, progress); store(TKEY, times);
    listeners.forEach((f) => f());
  }
  const today = () => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`; };

  // ───────────────────────── 📅 시험 날짜 (data/exam-scope.js 과목마다 date · period, 시험마다 times)
  //   과목은 시험 날짜 · 교시 순으로, 이미 끝난 시험은 맨 뒤로 보내요
  const WD = "일월화수목금토";
  const daysTo = (date) => Math.round((new Date(date + "T00:00:00") - new Date(today() + "T00:00:00")) / 864e5);
  const dayLabel = (date) => `${+date.slice(5, 7)}/${+date.slice(8, 10)}(${WD[new Date(date + "T00:00:00").getDay()]})`;
  const periodTime = (e) => { const t = STORY.examScope && STORY.examScope.times; return t && e.period ? t[e.period - 1] || "" : ""; };
  const examWhen = (e) => (e && e.date ? `${dayLabel(e.date)}${e.period ? ` ${e.period}교시` : ""}` : "");
  // 시험이 끝났는지: 날짜가 지났거나, 오늘이면 그 교시가 끝난 뒤
  function examOver(e) {
    if (!e || !e.date) return false;
    const n = daysTo(e.date);
    if (n !== 0) return n < 0;
    const m = /~(\d+):(\d+)/.exec(periodTime(e));
    if (!m) return false;
    const d = new Date();
    return d.getHours() * 60 + d.getMinutes() > +m[1] * 60 + +m[2];
  }
  const ddayOf = (e) => { const n = daysTo(e.date); return examOver(e) ? "끝" : n > 0 ? `D-${n}` : "D-DAY"; };
  const examKey = (e) => (!e || !e.date ? "9" : (examOver(e) ? "8" : "0") + e.date + (e.period || 0));
  const byExamDate = (a, b) => examKey(a.exam).localeCompare(examKey(b.exam));
  const datedExams = () => ((STORY.examScope && STORY.examScope.subjects) || []).filter((e) => e.date);
  // 남은 시험 날짜를 앞에서부터 [[date, [과목...]], ...]
  function upcomingDays() {
    const days = {};
    datedExams().filter((e) => !examOver(e)).forEach((e) => { (days[e.date] = days[e.date] || []).push(e); });
    return Object.keys(days).sort().map((d) => [d, days[d].sort((a, b) => (a.period || 0) - (b.period || 0))]);
  }

  function setStates(ids, st) {
    const now = Date.now();
    ids.forEach((id) => { if (st) progress[id] = st; else delete progress[id]; times[id] = now; });
    if (st) { const d = load(DKEY); d[today()] = (d[today()] || 0) + ids.length; store(DKEY, d); }
    save();
    renderTop(currentSid);
  }
  const setState = (id, st) => setStates([id], st);

  // ───────────────────────── 채점
  function norm(s, math) {
    let t = String(s).normalize("NFC").toLowerCase();
    t = t.replace(/\s+/g, "")
      .replace(/[−–—]/g, "-")
      .replace(/[′’`]/g, "'")
      .replace(/또는/g, ",")
      .replace(/[.。]+$/, "")
      .replace(/(개|이다|입니다)$/, "")
      .replace(/^\[(.*)\]$/, "$1");
    if (!math) return t;
    t = t.replace(/×/g, "*").replace(/÷/g, "/")
      .replace(/sqrt|루트/g, "√")
      .replace(/²/g, "^2").replace(/³/g, "^3")
      .replace(/음의무한대/g, "-∞").replace(/양의무한대|무한대|infinity|inf/g, "∞")
      .replace(/\+∞/g, "∞")
      .replace(/(△|δ|d)x/g, "δx")
      .replace(/∪/g, ",")
      .replace(/\*\*/g, "^");
    return t.split(",").map(stripPrefix).join(",");
  }
  // "y'=2x" → "2x", "f(1)=8" → "8", "a=3" → "3" (단, "y=3x-5" 처럼 식이면 그대로)
  function stripPrefix(p) {
    const d = p.match(/^[a-z]'(\([^)]*\))?=(.*)$/);
    if (d) return d[2];
    const m = p.match(/^[a-z](\([^)]*\))?=(.*)$/);
    if (m && !/[a-z]/.test(m[2])) return m[2];
    return p.replace(/^\+/, "");
  }
  // 아주 작은 수식 계산기: 숫자, + - * / ^ ( ) √
  function evalNum(src) {
    if (!/^[0-9.+\-*/^()√]+$/.test(src)) return NaN;
    let i = 0;
    const peek = () => src[i];
    const startsAtom = (c) => c != null && /[0-9.(√]/.test(c);
    function expr() {
      let v = term();
      while (peek() === "+" || peek() === "-") { const op = src[i++]; const r = term(); v = op === "+" ? v + r : v - r; }
      return v;
    }
    function term() {
      let v = unary();
      for (;;) {
        if (peek() === "*" || peek() === "/") { const op = src[i++]; const r = unary(); v = op === "*" ? v * r : v / r; }
        else if (startsAtom(peek())) v *= unary();
        else return v;
      }
    }
    function unary() {
      if (peek() === "-") { i++; return -unary(); }
      if (peek() === "+") { i++; return unary(); }
      return power();
    }
    function power() {
      const b = atom();
      if (peek() === "^") { i++; return Math.pow(b, unary()); }
      return b;
    }
    function atom() {
      const c = peek();
      if (c === "(") { i++; const v = expr(); if (src[i++] !== ")") throw 0; return v; }
      if (c === "√") { i++; return Math.sqrt(power()); }
      const m = src.slice(i).match(/^\d+(\.\d+)?|^\.\d+/);
      if (!m) throw 0;
      i += m[0].length;
      return parseFloat(m[0]);
    }
    try { const v = expr(); return i === src.length ? v : NaN; } catch (e) { return NaN; }
  }
  function same(a, b, any, math) {
    let x = norm(a, math), y = norm(b, math);
    if (any) { x = x.split(",").sort().join(","); y = y.split(",").sort().join(","); }
    if (x === y) return true;
    const xs = x.split(","), ys = y.split(",");
    if (!math || xs.length !== ys.length) return false;
    return xs.every((p, k) => {
      const u = evalNum(p), v = evalNum(ys[k]);
      return isFinite(u) && isFinite(v) && Math.abs(u - v) < 1e-9;
    });
  }
  function checkInput(item, value) {
    return item.ok.some((o) => same(value, o, item.any, item.math));
  }

  // ───────────────────────── 유틸
  const $ = (sel, el = document) => el.querySelector(sel);
  // 수식 속 "<" (예: $-3<x<3$, $0<a<2$) 가 HTML 태그로 읽혀 글이 사라지지 않게, 진짜 태그가 아닌 "<" 는 &lt; 로 바꿔요
  const TAG = /^<\/?(b|i|u|s|em|strong|br|div|span|p|ul|ol|li|code|pre|sub|sup|small|table|tr|td|th|thead|tbody|caption|img|hr|mark|h[1-6]|a|blockquote|details|summary|figure|figcaption)(?=[\s>/])/i;
  const safeHtml = (v) => String(v).replace(/<(?=[A-Za-z/!?])/g, (m, i, str) => (TAG.test(str.slice(i)) ? "<" : "&lt;"));

  function h(tag, attrs = {}, ...kids) {
    const el = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (v == null || v === false) continue;
      if (k === "class") el.className = v;
      else if (k === "html") el.innerHTML = safeHtml(v);
      else if (k.startsWith("on") && typeof v === "function") el.addEventListener(k.slice(2), v);
      else el.setAttribute(k, v === true ? "" : v);
    }
    for (const kid of kids.flat()) {
      if (kid == null || kid === false) continue;
      el.append(kid instanceof Node ? kid : document.createTextNode(kid));
    }
    return el;
  }
  function typeset(el) {
    if (window.renderMathInElement) {
      window.renderMathInElement(el, {
        delimiters: [{ left: "$", right: "$", display: false }],
        throwOnError: false,
      });
    }
    // 📖 용어에 점선 밑줄 → 누르면 뜻 · 공식 (js/glossary.js)
    if (window.STORY.linkTerms) window.STORY.linkTerms(el);
  }
  function shuffle(a) {
    const r = a.slice();
    for (let i = r.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [r[i], r[j]] = [r[j], r[i]]; }
    return r;
  }
  function stars(n) { return n ? "★".repeat(n) : ""; }
  function allItems(unit) { return unit.groups.flatMap((g) => g.items); }
  function stats(items) {
    let o = 0, x = 0;
    items.forEach((it) => { if (progress[it.id] === "o") o++; else if (progress[it.id] === "x") x++; });
    return { total: items.length, o, x, done: o + x };
  }
  function bar(st, color) {
    const pct = st.total ? Math.round((st.o / st.total) * 100) : 0;
    const xpct = st.total ? Math.round((st.x / st.total) * 100) : 0;
    return h("div", { class: "bar", title: `맞음 ${st.o} · 틀림 ${st.x} · 전체 ${st.total}` },
      h("span", { class: "bar-o", style: `width:${pct}%;background:${color}` }),
      h("span", { class: "bar-x", style: `width:${xpct}%` }));
  }
  function findUnit(sid, uid) {
    const s = subjects.find((x) => x.id === sid);
    return s ? { s, u: s.units.find((x) => x.id === uid) } : {};
  }
  const wrongCount = (items) => items ? items.filter((it) => progress[it.id] === "x").length
    : Object.values(progress).filter((v) => v === "x").length;
  function updateWrongBadge() {
    const a = $("#nav-wrong");
    if (a) a.textContent = `오답 ${wrongCount()}`;
  }
  // 진행 점: 회색(시작 전) · 파랑(진행 중) · 초록(완료, 80% 이상) · 빨강(완료, 80% 미만)
  function dotClass(st) {
    if (!st.done) return "dot";
    if (st.done < st.total) return "dot part";
    return st.o / st.total >= 0.8 ? "dot done" : "dot weak";
  }
  const dots = (list) => h("div", { class: "dots" }, list.map((items) => h("i", { class: dotClass(stats(items)) })));
  const legend = () => h("div", { class: "legend" },
    h("span", {}, h("i", { style: "background:var(--green)" }), "완료"),
    h("span", {}, h("i", { style: "background:var(--blue)" }), "진행 중"),
    h("span", {}, h("i", { style: "background:var(--red)" }), "80% 미만"));
  const subjectHref = (s) => `#/s/${s.id}`;

  // 마지막으로 연 단원 (이어서 풀기)
  const LAST = "story-last-v1";
  const getLast = () => { try { return JSON.parse(localStorage.getItem(LAST)); } catch (e) { return null; } };
  const setLast = (sid, uid) => { try { localStorage.setItem(LAST, JSON.stringify([sid, uid])); } catch (e) { /* 무시 */ } };
  function firstOpenUnit(s) {
    return s.units.find((u) => { const st = stats(allItems(u)); return st.done < st.total; }) || s.units[0];
  }

  // ───────────────────────── 상단바: 제목 + 과목 칩
  // 상단바 높이를 --toph 로 알려 줘서, 그 아래에 붙는 막대(시험 막대 · 옆 지문 등)가 가려지지 않게 해요
  function watchTopHeight() {
    const top = $("#top");
    if (!top) return;
    const set = () => document.documentElement.style.setProperty("--toph", top.offsetHeight + "px");
    set();
    if (window.ResizeObserver) new ResizeObserver(set).observe(top);
    else window.addEventListener("resize", set);
  }
  let currentSid = null;
  function renderTop(sid) {
    currentSid = sid;
    const top = $("#top");
    const s = subjects.find((x) => x.id === sid);
    const all = stats(subjects.flatMap((x) => x.units.flatMap(allItems)));
    const st = s ? stats(s.units.flatMap(allItems)) : all;
    top.replaceChildren(
      h("div", { class: "toprow" },
        h("button", { class: "ib ghost icon menu-btn", type: "button", title: "메뉴 ( M )", "aria-label": "메뉴 열기", "aria-controls": "side",
          onclick: () => toggleSide() }, "☰"),
        h("a", { class: "ttl", href: s ? `#/s/${s.id}` : "#/" },
          h("div", { class: "htt" }, s ? s.name : "📚 스토리 공부방"),
          h("div", { class: "hts" }, s && s.embed ? s.desc : `${s ? s.units.length + "단원 · " : ""}${st.done}/${st.total} 문항 풂`)),
        h("div", { class: "topbtns" },
          window.STORY.timerChip ? window.STORY.timerChip() : null,
          window.STORY.inkPage && window.STORY.inkPage.available ? h("button", { class: "ib ghost icon ink-top" + (window.STORY.inkPage.on ? " on" : ""), type: "button", title: "이 화면에 필기", "aria-label": "필기", onclick: () => window.STORY.inkPage.toggle() }, "✏️") : null,
          h("a", { class: "ib ghost icon", href: "#/search", title: "검색 ( / )", "aria-label": "검색" }, "🔍"),
          window.STORY.openSettings ? h("button", { class: "ib ghost icon", type: "button", title: "설정", "aria-label": "설정", onclick: () => window.STORY.openSettings() }, "⚙️") : null,
          (() => { const p = window.STORY.points && window.STORY.points(); return p ? h("a", { class: "ib ghost pts", href: "#/shop", title: "포인트 · 이모티콘 상점" }, `🪙 ${p.points}`) : null; })(),
          h("button", { class: "ib ghost", id: "acct", type: "button", onclick: () => window.STORY.openAccount && window.STORY.openAccount() },
            (window.STORY.accountLabel && window.STORY.accountLabel()) || "로그인"),
          // 📖 본문 해설: 예전엔 오른쪽 아래에 떠 있어서 영어 공부장의 「다음」 버튼을 가렸어요 → 상단바로 옮김
          s && s.id === "english" && window.STORY.viewEnglish ? h("a", { class: "ib eng-top", href: "#/eng", title: "지문 해석 · 끊어 읽기 · 요지" }, "📖 본문 해설") : null,
          h("a", { class: "ib", id: "nav-wrong", href: s ? `#/wrong/${s.id}` : "#/wrong" }, "오답"))));
    top.classList.toggle("compact", !!(s && (s.embed || (s.book && /^#\/book\//.test(location.hash)))));
    renderSide(s);
    updateWrongBadge();
  }

  // ───────────────────────── 옆 창(메뉴): 과목 · 도구 · 학기
  //   큰 화면(1100px~)에서는 왼쪽에 늘 붙어 있고 ☰ 로 접고 펴요. 작은 화면에서는 ☰ 로 열고 바깥을 누르면 닫혀요.
  const SIDE = "story-side-v1";
  const wide = () => window.matchMedia("(min-width: 1100px)").matches;
  function toggleSide(force) {
    const b = document.body;
    if (wide()) {
      const hide = force === undefined ? !b.classList.contains("side-hide") : !force;
      b.classList.toggle("side-hide", hide);
      try { localStorage.setItem(SIDE, hide ? "hide" : "show"); } catch (e) { /* 무시 */ }
    } else {
      b.classList.toggle("side-open", force === undefined ? !b.classList.contains("side-open") : force);
    }
  }
  function renderSide(cur) {
    const side = $("#side");
    if (!side) return;
    const path = location.hash.replace(/^#\/?/, "");
    const link = (href, label, extra, on) => h("a", { class: "sl" + (on ? " on" : ""), href },
      h("span", { class: "sl-t" }, label), extra ? h("span", { class: "sl-x" }, extra) : null);
    const subjRow = (x) => {
      const st = stats(x.units.filter((u) => unitTerm(u) === STORY.term).flatMap(allItems));
      const pct = st.total ? Math.round((st.done / st.total) * 100) : 0;
      return h("a", { class: "sl subj" + (x === cur ? " on" : ""), href: subjectHref(x), style: `--c:${x.color || "var(--blue)"}` },
        h("span", { class: "sl-dot" }), h("span", { class: "sl-t" }, x.name),
        x.embed ? null : h("span", { class: "sl-x" }, `${pct}%`),
        x.embed ? null : h("span", { class: "sl-bar" }, h("i", { style: `width:${pct}%` })));
    };
    const exam = subjects.filter((x) => x.exam).sort(byExamDate);
    const rest = subjects.filter((x) => !x.exam);
    const ES = STORY.examScope;
    const tool = (href, icon, label, extra) => link(href, `${icon} ${label}`, extra, path === href.slice(2));
    side.replaceChildren(...[
      h("div", { class: "side-hd" },
        h("a", { class: "side-logo", href: "#/" }, "📚 스토리 공부방"),
        h("button", { class: "ib ghost icon side-x", type: "button", "aria-label": "메뉴 닫기", onclick: () => toggleSide(false) }, "✕")),
      link("#/", "🏠 홈", null, !path),
      h("div", { class: "side-term" }, termPicker()),
      h("div", { class: "side-sec" }, ES ? `시험 과목 · ${ES.name.replace(/^\d학년 /, "")}` : "과목"),
      (exam.length ? exam : rest).map(subjRow),
      exam.length && rest.length ? [h("div", { class: "side-sec" }, "더 공부하기"), rest.map(subjRow)] : null,
      h("div", { class: "side-sec" }, "도구"),
      datedExams().length ? tool("#/exam-days", "📅", "시험 시간표", upcomingDays()[0] ? (daysTo(upcomingDays()[0][0]) > 0 ? `D-${daysTo(upcomingDays()[0][0])}` : "D-DAY") : null) : null,
      tool("#/wrong", "📕", "오답노트", `${wrongCount()}`),
      tool("#/star", "⭐", "별표 문제", `${Object.keys(load(STAR)).length}`),
      tool(cur ? `#/hot/${cur.id}` : "#/hot", "🎯", "출제 예상 · 고난도"),
      tool(cur && CRAM[cur.id] ? `#/cram/${cur.id}` : "#/cram", "⚡", cur && CRAM[cur.id] ? `${cur.name} 벼락치기` : "벼락치기"),
      tool(`#/flash/${cur && ["math", "geometry", "physics"].includes(cur.id) ? cur.id : "math"}`, "📇", "공식 카드"),
      tool("#/note", "📓", "필기장"),
      tool("#/eng", "📖", "영어 본문 해설"),
      tool("#/eng/grammar", "✍️", "영어 어법 암기"),
      cur && cur.guide ? tool(`#/guide/${cur.id}`, "📘", `${cur.name} 공부법`) : null,
      tool("#/board", "💬", "피드백 게시판"),
      tool("#/shop", "😀", "이모티콘 상점"),
      tool("#/search", "🔍", "문제 검색"),
      window.STORY.openSettings ? h("button", { class: "sl", type: "button", onclick: () => { toggleSide(false); window.STORY.openSettings(); } }, h("span", { class: "sl-t" }, "⚙️ 설정")) : null,
    ].flat(2).filter(Boolean));
  }
  function initSide() {
    if (!$("#side")) {
      document.body.prepend(h("div", { class: "scrim", id: "scrim", onclick: () => toggleSide(false) }));
      document.body.prepend(h("aside", { class: "side", id: "side", "aria-label": "메뉴" }));
    }
    try { if (localStorage.getItem(SIDE) === "hide") document.body.classList.add("side-hide"); } catch (e) { /* 무시 */ }
    // 작은 화면: 메뉴에서 고르면 닫기
    $("#side").addEventListener("click", (e) => { if (!wide() && e.target.closest("a")) toggleSide(false); });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && document.body.classList.contains("side-open")) toggleSide(false);
      if ((e.key === "m" || e.key === "M") && !e.ctrlKey && !e.metaKey && !e.altKey && !/INPUT|TEXTAREA|SELECT/.test((e.target.tagName || "")) && !e.target.isContentEditable) toggleSide();
    });
  }

  // ───────────────────────── 화면: 홈
  // 시험범위 한 과목: 문항 수 · 범위 · 공부방에 있는 문제 · 아직 없는 것
  function examBox(e) {
    const s = e.sid && subjects.find((x) => x.id === e.sid);
    const have = s ? (e.have || []).map(([uid, note]) => {
      const u = s.units.find((x) => x.id === uid);
      return h("a", { class: "chip", href: `#/s/${s.id}/${uid}` }, `${note || u.title} · ${allItems(u).length}문제`);
    }) : [];
    return h("div", { class: "exam" },
      e.date ? h("div", { class: "exam-when" }, h("a", { href: "#/exam-days" }, `📅 ${examWhen(e)}${periodTime(e) ? ` (${periodTime(e)})` : ""}`), ` · ${ddayOf(e)}`) : null,
      h("div", { class: "exam-count" }, e.count),
      h("ul", {}, e.range.map((r) => h("li", {}, r))),
      e.all && s ? h("div", { class: "exam-have" }, h("span", {}, "✅ 공부방에 있는 문제"),
        h("a", { class: "chip", href: subjectHref(s) }, `${s.name} 단원 전체 · ${s.units.filter((u) => inScope(s, u)).flatMap(allItems).length}문제`)) : null,
      have.length ? h("div", { class: "exam-have" }, h("span", {}, "✅ 공부방에 있는 문제"), ...have) : null,
      s && (s.embed || s.book) && e.packs && e.packs.length ? h("div", { class: "exam-have" }, h("span", {}, "✅ 공부장에 있는 자료"),
        ...e.packs.map((p) => h("a", { class: "chip", href: s.book ? `#/book/${s.id}` : subjectHref(s) }, p))) : null,
      e.need && e.need.length ? h("div", { class: "exam-need" },
        h("span", {}, s && !s.embed ? "🛠 아직 문제 없음" : s ? "🛠 공부장에 아직 없음" : "🛠 문제 준비 중"), e.need.join(" · ")) : null);
  }
  // 📅 학기 · 시험 고르기 (홈 · 과목 화면 위)
  function termPicker() {
    const seg = (items) => h("div", { class: "tseg", role: "group" }, items.map(([on, label, pick, title]) =>
      h("button", { class: "tbtn" + (on ? " on" : ""), type: "button", "aria-pressed": String(on), title: title || null,
        onclick: () => { if (!on) { pickExam(pick); render(); } } }, label)));
    const term = STORY.term;
    const inTerm = exams.filter((x) => x.term === term);
    const cur = STORY.examScope;
    return h("div", { class: "termbar" },
      h("span", { class: "tlbl" }, "학기 · 시험"),
      seg([1, 2].map((t) => [t === term, `${t}학기`, { term: t }])),
      inTerm.length ? seg(inTerm.map((x) => [cur === x, `${x.no}차`, { term, id: x.id }, x.name]))
        : h("span", { class: "muted small" }, "시험범위 아직 없음"));
  }
  function termEmpty(what) {
    return h("div", { class: "empty term-empty" },
      h("div", {}, `${STORY.term}학기 ${what}은 아직 없어요.`),
      h("div", { class: "muted small" }, "범위나 자료를 게시판에 올려 주면 문제로 만들어 둘게요."),
      h("div", { class: "row", style: "justify-content:center;margin-top:10px" },
        h("button", { class: "btn", type: "button", onclick: () => { pickExam({ term: STORY.term === 1 ? 2 : 1 }); render(); } }, `${STORY.term === 1 ? 2 : 1}학기로 보기`),
        h("a", { class: "btn ghost", href: "#/board" }, "💬 게시판")));
  }
  // 과목 칸 위 시험 날짜 (12/14(월) 1교시 · D-4)
  const whenTag = (s) => (s.exam && s.exam.date ? h("div", { class: "when" + (examOver(s.exam) ? " over" : daysTo(s.exam.date) <= 1 ? " soon" : "") },
    `📅 ${examWhen(s.exam)} · ${ddayOf(s.exam)}`) : null);
  function subjectTile(s) {
    if (s.embed) {
      return h("a", { class: "utile", href: subjectHref(s) },
        whenTag(s),
        h("div", { class: "no" }, s.name),
        h("div", { class: "tp" }, s.desc),
        h("div", { class: "tp small" }, s.embedNote || ""));
    }
    const st = stats(s.units.flatMap(allItems));
    return h("a", { class: "utile" + (st.done === st.total && st.total ? " done" : ""), href: subjectHref(s) },
      whenTag(s),
      h("div", { class: "no" }, s.name),
      h("div", { class: "tp" }, s.desc),
      h("div", { class: "tp small" }, `${s.units.length}단원 · ${st.done}/${st.total} 풂`),
      dots(s.units.map(allItems)));
  }

  // ───────────────────────── 📅 시험 시간표 · 날짜별 공부 순서
  const ymd = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
  const subjOf = (e) => e && e.sid && subjects.find((x) => x.id === e.sid);
  // 오늘부터 마지막 시험 날까지 하루씩: 그날 시험, ① 바로 다음 시험 날 과목, ② 그다음 날 과목, ③ 나머지(틈틈이)
  function studyPlan() {
    const up = upcomingDays();
    if (!up.length) return [];
    const last = up[up.length - 1][0];
    const out = [];
    for (const d = new Date(today() + "T00:00:00"); ymd(d) <= last; d.setDate(d.getDate() + 1)) {
      const k = ymd(d);
      const on = up.find(([x]) => x === k);
      const after = up.filter(([x]) => x > k);
      out.push({ date: k, exams: on ? on[1] : [], first: after[0] ? after[0][1] : [], firstDate: after[0] && after[0][0],
        second: after[1] ? after[1][1] : [], rest: after.slice(2).flatMap(([, es]) => es) });
    }
    return out;
  }
  const subjChip = (e, pre) => { const s = subjOf(e); return h("a", { class: "chip", href: s ? subjectHref(s) : "#/exam-days" }, `${pre || ""}${e.name}`); };
  // 홈: 시험 날짜 띠 + 오늘 먼저 볼 과목
  function examDaysStrip() {
    const ds = {};
    datedExams().forEach((e) => { (ds[e.date] = ds[e.date] || []).push(e); });
    const keys = Object.keys(ds).sort();
    if (!keys.length) return null;
    const nextD = (upcomingDays()[0] || [])[0];
    const strip = h("a", { class: "exdays", href: "#/exam-days", title: "시험 시간표 · 날짜별 공부 순서" }, keys.map((k) => {
      const es = ds[k].sort((a, b) => (a.period || 0) - (b.period || 0));
      const over = es.every(examOver);
      return h("div", { class: "exday" + (k === nextD ? " next" : "") + (over ? " over" : "") },
        h("b", {}, `${dayLabel(k)}${over ? " ✓" : ""}`), es.map((e) => h("span", { class: examOver(e) ? "done" : null }, `${e.period ? e.period + "교시 " : ""}${e.name}`)));
    }));
    const p = studyPlan()[0];
    // 시험 날 아침엔 오늘 시험 과목이 ①, 다음 시험 날 과목이 ②
    const first = p ? (p.exams.length ? p.exams : p.first) : [];
    const second = p ? (p.exams.length ? p.first : p.second) : [];
    return h("div", { class: "exdays-wrap" }, strip,
      first.length ? h("div", { class: "picks exdays-now" }, h("span", { class: "muted small" }, "📋 오늘 먼저"),
        first.map((e) => subjChip(e, "① ")), second.map((e) => subjChip(e, "② ")),
        h("a", { class: "chip ghost", href: "#/exam-days" }, "날짜별 계획 →")) : null);
  }
  function viewExamDays(app) {
    const ES = STORY.examScope;
    const all = datedExams().slice().sort((a, b) => (a.date + (a.period || 0)).localeCompare(b.date + (b.period || 0)));
    app.append(h("h1", { class: "page-title" }, "📅 시험 시간표", ES ? ` · ${ES.name}` : ""));
    if (!all.length) { app.append(h("div", { class: "empty" }, "이 시험은 날짜가 아직 없어요.")); return; }
    const rows = all.map((e, i) => {
      const s = subjOf(e);
      const first = !i || all[i - 1].date !== e.date;
      const span = all.filter((x) => x.date === e.date).length;
      return h("tr", { class: examOver(e) ? "over" : null },
        first ? h("td", { class: "dt", rowspan: String(span) }, h("b", {}, dayLabel(e.date))) : null,
        h("td", { class: "pd" }, e.period ? `${e.period}교시` : "", h("br"), h("small", { class: "muted" }, periodTime(e))),
        h("td", {}, s ? h("a", { href: subjectHref(s) }, h("b", {}, e.name)) : h("b", {}, e.name), h("br"), h("small", { class: "muted cnt" }, e.count || "")),
        h("td", { class: "exd" }, ddayOf(e)),
        h("td", { class: "go" }, s && CRAM[s.id] ? h("a", { class: "chip", href: `#/cram/${s.id}`, title: "벼락치기 한 장 요약" }, "⚡ 요약") : null,
          s && !s.embed ? h("a", { class: "chip", href: `#/test/${s.id}`, title: "시험 보기" }, "📝 시험") : null));
    });
    app.append(h("section", { class: "group exam-days" },
      h("table", { class: "ctable" }, h("tr", {}, h("th", {}, "날짜"), h("th", {}, "교시"), h("th", {}, "과목"), h("th", {}, "D-day"), h("th", {}, "바로")), rows),
      h("p", { class: "muted small" }, "학교 가정통신문의 2차시험 시간표 기준이에요. 홈 · 과목 목록 · 벼락치기 과목도 이 날짜 순서로 보여요.")));
    const plan = studyPlan();
    if (!plan.length) { app.append(h("div", { class: "empty" }, "🎉 시험이 모두 끝났어요. 수고했어요!")); return; }
    app.append(h("div", { class: "secthd" }, h("b", {}, "📋 날짜별 공부 순서"),
      h("span", { class: "muted small" }, "① 바로 다음 시험 과목에 시간을 가장 많이, ② 그다음 과목, ③ 나머지는 틈틈이 (오답 · 🎯 문제)")));
    app.append(h("section", { class: "group exam-plan" }, h("ul", {}, plan.map((p) => h("li", { class: p.date === today() ? "today" : null },
      h("b", {}, `${dayLabel(p.date)}${p.date === today() ? " 오늘" : ""}`),
      p.exams.length ? h("span", { class: "exam-on" }, "🏫 시험 ", p.exams.map((e) => `${e.period ? e.period + "교시 " : ""}${e.name}`).join(" · "), p.first.length ? " → 끝나면" : " — 🏁 마지막 시험!") : null,
      p.first.map((e) => subjChip(e, "① ")), p.second.map((e) => subjChip(e, "② ")),
      p.rest.length ? h("span", { class: "muted small" }, ` ③ 틈틈이: ${p.rest.map((e) => e.name).join(" · ")}`) : null)))));
  }

  // ───────────────────────── 오늘 · 연속 학습 · 시험 D-day
  const SKEY = "story-settings-v1";
  function todayCard() {
    const daily = load(DKEY), set = load(SKEY);
    const n = daily[today()] || 0;
    let dday = null;
    // 시험 시간표가 있으면 다음 시험 과목까지 (날짜를 따로 안 골라도 돼요)
    const next = upcomingDays()[0];
    if (next) {
      const [d0, es] = next;
      const dn = daysTo(d0);
      return todayCells(h("a", { class: "tcell dday", href: "#/exam-days", title: "시험 시간표" },
        h("b", {}, dn > 0 ? `D-${dn}` : "D-DAY"), h("span", {}, `${dayLabel(d0)} ${es.map((e) => e.name).join(" · ")}`)), n);
    }
    if (datedExams().length) {
      return todayCells(h("a", { class: "tcell dday", href: "#/exam-days" }, h("b", {}, "🎉"), h("span", {}, "시험 끝! 수고했어요")), n);
    }
    if (set.examDate) {
      const diff = Math.round((new Date(set.examDate + "T00:00:00") - new Date(today() + "T00:00:00")) / 864e5);
      dday = diff > 0 ? `D-${diff}` : diff === 0 ? "D-DAY" : `D+${-diff}`;
    }
    const input = h("input", {
      type: "date", class: "date-in", value: set.examDate || "", "aria-label": "시험 날짜",
      onchange: (e) => { const v = load(SKEY); v.examDate = e.target.value || undefined; store(SKEY, v); save(); render(); },
      onclick: (e) => { try { e.target.showPicker && e.target.showPicker(); } catch (err) { /* 지원 안 하면 기본 동작 */ } },
    });
    return todayCells(h("label", { class: "tcell dday" }, h("b", {}, dday || "D-?"), h("span", {}, dday ? "시험까지" : "시험 날짜 정하기"), input), n);
  }
  function todayCells(ddayCell, n) {
    const daily = load(DKEY);
    let streak = 0;
    const d = new Date();
    if (!n) d.setDate(d.getDate() - 1);            // 오늘 아직 안 풀었으면 어제까지 이어진 날 수
    for (;;) {
      const k = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
      if (!daily[k]) break;
      streak++; d.setDate(d.getDate() - 1);
    }
    const S = window.STORY;
    const goal = S.dailyGoal ? S.dailyGoal() : 0;
    const mins = S.studyMinutes ? S.studyMinutes() : 0;
    return h("div", { class: "today" },
      ddayCell,
      h("div", { class: "tcell" + (goal && n >= goal ? " goal-done" : "") },
        h("b", {}, goal ? `${n}/${goal}` : String(n)), h("span", {}, goal ? (n >= goal ? "🎉 오늘 목표 달성!" : "오늘 목표") : "오늘 푼 문제"),
        goal ? h("div", { class: "bar" }, h("span", { class: "bar-o", style: `width:${Math.min(100, Math.round((n / goal) * 100))}%` })) : null),
      h("div", { class: "tcell" }, h("b", {}, `${streak}일`), h("span", {}, "연속 공부")),
      h("button", { class: "tcell", type: "button", title: "공부 타이머", onclick: () => S.openTimer && S.openTimer() },
        h("b", {}, `${mins}분`), h("span", {}, "⏱ 오늘 집중")));
  }

  // 로그인 안 했을 때 홈에 한 번 보여 주는 안내 (서버가 있는 주소에서만, 닫으면 다시 안 뜸)
  const NUDGE = "story-nudge-off";
  function loginNudge() {
    const S = window.STORY;
    if (!S.isLoggedIn || S.isLoggedIn() || localStorage.getItem(NUDGE)) return null;
    const box = h("div", { class: "nudge hidden" },
      h("div", {}, h("b", {}, "🔒 로그인하면 기록이 안전하게 저장돼요"),
        h("span", {}, "휴대폰·컴퓨터 어디서든 이어서 풀 수 있고, 영어 공부장 기록도 같이 맞춰져요.")),
      h("div", { class: "row" },
        h("button", { class: "btn", type: "button", onclick: () => S.openAccount() }, "로그인 · 가입"),
        h("button", { class: "link", type: "button", onclick: () => { try { localStorage.setItem(NUDGE, "1"); } catch (e) { /* 무시 */ } box.remove(); } }, "괜찮아요")));
    if (S.serverReady) S.serverReady().then((ok) => { if (ok) box.classList.remove("hidden"); });
    return box;
  }

  function viewHome(app) {
    const nudge = loginNudge();
    if (nudge) app.append(nudge);
    const sec = (title, extra) => h("div", { class: "secthd home-hd" }, h("b", {}, title), extra || null);
    // ① 오늘: 학기 · 시험, D-day · 오늘 기록, 이어서 풀기 · 시험범위 · 오답
    app.append(h("div", { class: "home-top" }, termPicker()), todayCard());
    const exStrip = examDaysStrip();
    if (exStrip) app.append(exStrip);
    const last = getLast();
    const lu = last && findUnit(last[0], last[1]);
    const hero = h("div", { class: "hero home-hero" });
    if (lu && lu.u) {
      hero.append(h("a", { class: "qtile pri", href: `#/s/${lu.s.id}/${lu.u.id}` }, h("b", {}, "▶ 이어서 풀기"), h("span", {}, `${lu.s.name} · ${lu.u.title}`)));
    } else {
      // 지금 고른 학기 · 시험의 첫 과목 첫 단원 (1학기처럼 단원이 없으면 안 보여요)
      const s0 = subjects.filter((x) => !x.embed && x.exam).sort(byExamDate)[0] || subjects.find((x) => !x.embed);
      const u0 = s0 && (s0.units.find((u) => inScope(s0, u)) || s0.units.find((u) => unitTerm(u) === STORY.term));
      if (u0) hero.append(h("a", { class: "qtile pri", href: `#/s/${s0.id}/${u0.id}` }, h("b", {}, "▶ 처음부터 시작"), h("span", {}, `${s0.name} · ${u0.title}`)));
    }
    const examSubjects = subjects.filter((s) => s.exam).sort(byExamDate);
    const ES = window.STORY.examScope || { name: `${STORY.term}학기`, subjects: [] };
    const scope = h("div", { class: "scope hidden" }, ES.subjects.length ? null : h("p", { class: "muted" }, `${ES.name} 시험범위는 아직 없어요.`), ES.subjects.slice().sort((a, b) => examKey(a).localeCompare(examKey(b))).map((e) => {
      const s = e.sid && subjects.find((x) => x.id === e.sid);
      return h("div", { class: "scope-row" },
        s ? h("a", { href: subjectHref(s) }, h("b", {}, e.name)) : h("b", { class: "muted" }, e.name), examBox(e));
    }));
    hero.append(
      h("button", { class: "qtile exam-tile", type: "button", "aria-expanded": "false", onclick: (e) => {
        const open = scope.classList.toggle("hidden") === false;
        e.currentTarget.setAttribute("aria-expanded", String(open));
        if (open) scope.scrollIntoView({ behavior: "smooth", block: "start" });
      } }, h("b", {}, "📌 시험범위"), h("span", {}, ES.subjects.length ? `${ES.name} · ${ES.subjects.length}과목` : `${ES.name} · 아직 없음`)),
      h("a", { class: "qtile" + (wrongCount() ? " warn" : ""), href: "#/wrong" }, h("b", {}, "📕 오답노트"), h("span", {}, `${wrongCount()}문항`)));
    app.append(hero, scope);

    // ② 과목
    if (examSubjects.length) {
      app.append(sec(`시험 과목 · ${ES.name}`, legend()));
      app.append(h("div", { class: "ugrid" }, examSubjects.map(subjectTile)));
    } else if (STORY.term === 1) app.append(termEmpty("시험범위와 문제"));
    // 같은 학기 다른 시험 과목은 따로 (예: 1차를 고르면 2차에만 있는 과목)
    const others = subjects.filter((s) => !s.exam && !otherExamOf(s));
    const otherExams = exams.filter((x) => x.term === STORY.term && x !== STORY.examScope);
    otherExams.forEach((x) => {
      const ss = subjects.filter((s) => !s.exam && otherExamOf(s) === x);
      if (!ss.length) return;
      app.append(sec(`${x.name} 과목`,
        h("button", { class: "chip", type: "button", onclick: () => { pickExam({ term: x.term, id: x.id }); render(); } }, `${x.no}차로 보기`)));
      app.append(h("div", { class: "ugrid other-exam" }, ss.map(subjectTile)));
    });
    if (others.length) {
      app.append(sec("더 공부하기"));
      app.append(h("div", { class: "ugrid" }, others.map(subjectTile)));
    }

    // ③ 도구: 작은 타일로 한 줄에
    const tool = (href, icon, label, sub, cls) => h("a", { class: "tool" + (cls ? " " + cls : ""), href },
      h("span", { class: "tool-i" }, icon), h("span", { class: "tool-t" }, h("b", {}, label), h("small", {}, sub)));
    app.append(sec("도구"), h("div", { class: "tools" },
      datedExams().length ? tool("#/exam-days", "📅", "시험 시간표", "날짜별 공부 순서") : null,
      tool("#/note", "📓", "필기장", "펜 · 태블릿으로 필기"),
      tool("#/star", "⭐", "별표 문제", `${Object.keys(load(STAR)).length}문항`),
      tool("#/cram", "⚡", "벼락치기", "과목별 한 장 요약 · 꼭 풀 문제"),
      tool("#/hot", "🎯", "출제 예상 · 고난도", "시험 범위에서 모아 풀기"),
      window.STORY.viewFlash ? tool("#/flash/math", "📇", "공식 카드", "미적 · 기하 · 역학 공식 외우기") : null,
      tool("#/eng", "📖", "영어 본문 해설", "요지 · 끊어 읽기 · 해석"),
      window.STORY.viewEnglish ? tool("#/eng/grammar", "✍️", "영어 어법 빠른 암기", "본문 · 10월 모고 어법만") : null,
      tool("#/search", "🔍", "문제 검색", "단어로 찾기 ( / )"),
      tool("#/board", "💬", "피드백 게시판", "의견 · 추가 요청"),
      tool("#/shop", "😀", "이모티콘 상점", "맞히면 🪙1")));
    const guided = subjects.filter((x) => x.guide);
    if (guided.length) {
      app.append(h("div", { class: "picks home-guides" }, h("span", { class: "muted small" }, "📘 과목별 공부법"),
        guided.map((x) => h("a", { class: "chip", href: `#/guide/${x.id}` }, x.name))));
    }
  }


  // ───────────────────────── 화면: 다른 앱을 그대로 품기 (영어 공부장)
  let embedFrame = null, embedFitting = false;
  function fitEmbed() {
    const t = $("#top");
    if (!t || !embedFrame || !document.body.contains(embedFrame)) return;
    const top = t.getBoundingClientRect().height;
    embedFrame.style.top = top + "px";
    embedFrame.style.height = (window.innerHeight - top) + "px";
  }
  function viewEmbed(app, s) {
    document.body.classList.add("embedded");
    // 이미 띄워 둔 영어 앱이 있으면 다시 쓰기 (진행 화면 유지)
    if (!embedFrame) {
      embedFrame = h("iframe", { class: "embed-frame", src: encodeURI(s.embed || s.book), title: s.name, allow: "clipboard-write; autoplay" });
    }
    app.append(embedFrame);
    fitEmbed(); requestAnimationFrame(fitEmbed);
    if (!embedFitting) { embedFitting = true; window.addEventListener("resize", fitEmbed); }
  }

  // ───────────────────────── 화면: 과목(단원 고르기)
  function viewSubject(app, sid) {
    const s = subjects.find((x) => x.id === sid);
    if (!s) return viewNotFound(app);
    if (s.embed) return viewEmbed(app, s);
    const units = s.units.filter((u) => unitTerm(u) === STORY.term);
    if (!units.length) return app.append(termPicker(), termEmpty("단원"));
    // 지금 시험범위 단원부터 이어서 (범위 단원을 다 풀었으면 나머지 단원)
    const scoped = s.exam ? units.filter((u) => inScope(s, u)) : [];
    const order = scoped.length ? scoped.concat(units.filter((u) => !scoped.includes(u))) : units;
    const next = order.find((u) => { const st = stats(allItems(u)); return st.done < st.total; }) || order[0];
    const items = units.flatMap(allItems);
    const started = stats(items).done > 0;
    const hero = h("div", { class: "hero" },
      h("a", { class: "qtile pri", href: `#/s/${s.id}/${next.id}` },
        h("b", {}, started ? "이어서 풀기" : "처음부터 시작"), h("span", {}, next.title)),
      s.guide ? h("a", { class: "qtile guide-tile", href: `#/guide/${s.id}` },
        h("b", {}, "📘 공부법 · 개념"), h("span", {}, "무엇을 어떻게 공부할지 먼저")) : null,
      CRAM[s.id] ? h("a", { class: "qtile cram-tile", href: `#/cram/${s.id}` },
        h("b", {}, "⚡ 벼락치기"), h("span", {}, "한 장 요약 · 꼭 풀 문제")) : null,
      h("a", { class: "qtile exam-tile", href: `#/test/${s.id}` },
        h("b", {}, "시험 보기"), h("span", {}, "단원 골라 실전처럼 · 시간 제한")),
      h("a", { class: "qtile" + (wrongCount(items) ? " warn" : ""), href: `#/wrong/${s.id}` },
        h("b", {}, "오답노트"), h("span", {}, `${wrongCount(items)}문항`)),
      window.STORY.flashTerms && window.STORY.flashTerms(s.id).length ? h("a", { class: "qtile flash-tile", href: `#/flash/${s.id}` },
        h("b", {}, "📇 공식 카드"), h("span", {}, `공식 · 용어 ${window.STORY.flashTerms(s.id).length}장 외우기`)) : null,
      h("a", { class: "qtile note-tile", href: `#/note/${s.id}` },
        h("b", {}, "📓 필기장"), h("span", {}, "펜으로 정리 · 풀이 연습")),
      s.id === "programming" ? h("a", { class: "qtile py-tile", href: "#/py" },
        h("b", {}, "🐍 파이썬 연습장"), h("span", {}, "코드 쓰고 바로 실행")) : null,
      // 영어: 예전 「영어 공부장」(본문 · 고르기 · 영작 · 서술형 워크시트)은 보조 도구로
      s.book ? h("a", { class: "qtile book-tile", href: `#/book/${s.id}` },
        h("b", {}, "📗 영어 공부장"), h("span", {}, s.bookNote || "본문 · 고르기 · 영작 · 서술형 워크시트")) : null,
      s.book && window.STORY.viewEnglish ? h("a", { class: "qtile", href: "#/eng" },
        h("b", {}, "📖 본문 해설"), h("span", {}, "끊어 읽기 · 해석 · 단어")) : null,
      s.book && window.STORY.viewEnglish ? h("a", { class: "qtile", href: "#/eng/grammar" },
        h("b", {}, "✍️ 어법 빠른 암기"), h("span", {}, "본문 · 10월 모고 어법만 모아 보기")) : null);
    app.append(termPicker(), hero);
    if (s.exam) app.append(h("div", { class: "scope" }, h("div", { class: "scope-row" }, h("b", {}, `${STORY.examScope.name} 시험범위`), examBox(s.exam))));

    app.append(h("div", { class: "secthd" }, h("b", {}, "단원 고르기"), legend()));
    if (s.parts) return viewParts(app, s);
    // 시험범위 단원과 그 밖의 단원(다른 시험 범위)을 나눠서 보여 줘요
    const mine = s.exam ? units.filter((u) => inScope(s, u)) : units;
    const rest = s.exam ? units.filter((u) => !inScope(s, u)) : [];
    const grid = (us) => h("div", { class: "ugrid" }, us.map((u) => {
      const st = stats(allItems(u));
      const done = st.total && st.done === st.total && st.o / st.total >= 0.8;
      return h("a", { class: "utile" + (done ? " done" : "") + (scopeBadge(s, u) ? " in-scope" : ""), href: `#/s/${s.id}/${u.id}` },
        scopeBadge(s, u),
        h("div", { class: "no" }, /^\d/.test(u.id) ? `${u.id}단원` : u.title),
        h("div", { class: "tp" }, /^\d/.test(u.id) ? u.title : (u.sub || "")),
        h("div", { class: "tp small" }, `${u.sub && /^\d/.test(u.id) ? u.sub + " · " : ""}${st.done}/${st.total}`),
        dots(u.groups.map((g) => g.items)));
    }));
    if (!mine.length || !rest.length) return app.append(grid(units));
    const restExam = exams.find((x) => x.term === STORY.term && x !== STORY.examScope && rest.every((u) => !u.exam || u.exam === x.id));
    const restName = !restExam ? "그 밖의 단원" : restExam.no < STORY.examScope.no ? `${restExam.name} 단원 (복습용)` : `${restExam.name} 단원`;
    app.append(h("section", { class: "part" }, h("div", { class: "part-hd" }, h("b", {}, `📌 ${STORY.examScope.name} 범위`)), grid(mine)),
      h("section", { class: "part" }, h("div", { class: "part-hd" }, h("b", {}, restName)), grid(rest)));
  }

  // 고른 시험범위에 드는 단원 표시 (과목 전체가 범위면 표시 안 함)
  function scopeBadge(s, u) {
    if (!s.exam || s.exam.all || !inScope(s, u)) return null;
    return h("span", { class: "inscope", title: `${STORY.examScope.name} 시험범위` }, `📌 ${STORY.examScope.no}차 범위`);
  }

  // 묶음(parts)이 있는 과목: 시험범위 단원별로 「개념 → 교과서 본문 → 실전」을 한 줄에 모아 보여 줘요
  //   parts: [{ title, sub, units: [[단원id, 종류, 짧은 이름], ...] }]
  const uname = (u) => (u.kind ? `${u.kind} · ${u.short || u.title}` : /^\d/.test(u.id) ? `${u.id}. ${u.title}` : u.title);
  // 종류 이름 → 배지 색 번호 (css .kind.k0 ~ k6)
  const KINDS = { "개념": 0, "교과서 본문": 1, "실전 연습": 2, "기출": 3, "모의고사": 3, "내신 변형": 4, "디버깅": 4, "작문": 5, "서답형": 5, "암기": 6, "정리": 6, "학습지": 1 };
  function orderByParts(s) {
    if (!s.parts || s._ordered) return;
    const rank = new Map();
    s.parts.forEach((p, pi) => p.units.forEach(([id, kind, short], ui) => {
      rank.set(id, pi * 100 + ui);
      const u = s.units.find((x) => x.id === id);
      if (u) Object.assign(u, { part: pi, kind, short });
    }));
    s.units.sort((a, b) => (rank.has(a.id) ? rank.get(a.id) : 1e6) - (rank.has(b.id) ? rank.get(b.id) : 1e6));
    s._ordered = true;
  }
  function viewParts(app, s) {
    const tile = (u) => {
      const st = stats(allItems(u));
      const done = st.total && st.done === st.total && st.o / st.total >= 0.8;
      return h("a", { class: "utile" + (done ? " done" : "") + (scopeBadge(s, u) ? " in-scope" : ""), href: `#/s/${s.id}/${u.id}` },
        h("div", { class: "badges" }, u.kind ? h("span", { class: `kind k${KINDS[u.kind] || 0}` }, u.kind) : null, scopeBadge(s, u)),
        h("div", { class: "no sm" }, u.short || u.title),
        h("div", { class: "tp small" }, `${u.sub ? u.sub + " · " : ""}${st.done}/${st.total}`),
        dots(u.groups.map((g) => g.items)));
    };
    s.parts.forEach((p, pi) => {
      const us = s.units.filter((u) => u.part === pi && unitTerm(u) === STORY.term);
      if (!us.length) return;
      const st = stats(us.flatMap(allItems));
      app.append(h("section", { class: "part" },
        h("div", { class: "part-hd" }, h("b", {}, p.title), p.sub ? h("span", { class: "muted small" }, p.sub) : null,
          h("span", { class: "part-st" }, `${st.done}/${st.total}`)),
        h("div", { class: "ugrid" }, us.map(tile))));
    });
    const rest = s.units.filter((u) => u.part == null && unitTerm(u) === STORY.term);
    if (rest.length) app.append(h("section", { class: "part" }, h("div", { class: "part-hd" }, h("b", {}, "그 밖의 단원")), h("div", { class: "ugrid" }, rest.map(tile))));
  }

  // ───────────────────────── 화면: 단원(문제 풀이)
  // 영어 공부장처럼: 단계 탭 + 한 문제씩 카드 + 아래 고정 막대(이전 · 진행 점 · 다음)
  //   read : 지문 읽기 (지문이 있는 단원만)   one : 한 문제씩   all : 전체 보기   wrong : 틀린 문제
  const POS = "story-pos-v1";
  const getPos = (key) => { try { return (JSON.parse(sessionStorage.getItem(POS)) || {})[key] || 0; } catch (e) { return 0; } };
  const setPos = (key, i) => { try { const m = JSON.parse(sessionStorage.getItem(POS)) || {}; m[key] = i; sessionStorage.setItem(POS, JSON.stringify(m)); } catch (e) { /* 무시 */ } };
  let keyHandler = null;

  function openPassage(g) {
    const close = () => wrap.remove();
    const body = h("div", { class: "mbd", html: g.passage });
    const wrap = h("div", { class: "modal", onclick: (e) => { if (e.target === wrap) close(); } },
      h("div", { class: "mbox wide", role: "dialog", "aria-label": "지문" },
        h("div", { class: "mhd" }, h("b", {}, "📖 지문", g.ptitle ? ` · ${g.ptitle}` : ""), h("button", { class: "x", type: "button", "aria-label": "닫기", onclick: close }, "✕")),
        body));
    document.body.append(wrap);
    typeset(body);
  }

  function viewUnit(app, sid, uid, stepArg) {
    const { s, u } = findUnit(sid, uid);
    if (!u) return viewNotFound(app);
    const items = allItems(u);
    const idx = s.units.indexOf(u);
    const hasPassage = u.groups.some((g) => g.passage);
    const fresh = !stats(items).done;
    const step = ["concept", "read", "one", "all", "wrong"].includes(stepArg) ? stepArg
      : fresh && u.concept ? "concept" : fresh && hasPassage ? "read" : "one";
    setLast(s.id, u.id);
    const base = `#/s/${s.id}/${u.id}`;

    // ── 머리: ← · 제목 · 단계 탭
    const st0 = stats(items);
    const steps = [
      u.concept ? ["concept", "개념"] : null,
      hasPassage ? ["read", "지문 읽기"] : null,
      ["one", "한 문제씩"], ["all", "전체 보기"], ["wrong", `틀린 문제${st0.x ? " " + st0.x : ""}`],
    ].filter(Boolean);
    const summary = h("span", { class: "usum" });
    const refreshSummary = () => { const st = stats(items); summary.textContent = `맞음 ${st.o} · 틀림 ${st.x} · 남음 ${st.total - st.done}`; };
    refreshSummary();
    app.append(h("div", { class: "uhead" },
      h("div", { class: "uhrow" },
        h("a", { class: "ib ghost back", href: `#/s/${s.id}`, "aria-label": "단원 목록" }, "←"),
        h("div", { class: "uht" }, h("b", {}, uname(u)), h("span", {}, u.sub || "")),
        h("button", { class: "ib ghost", type: "button", title: "기록 초기화", onclick: () => {
          if (!confirm("이 단원의 채점 기록을 모두 지울까요?")) return;
          setStates(items.map((it) => it.id), null); setPos(base, 0); render();
        } }, "↺")),
      h("nav", { class: "steps" }, steps.map(([k, t], i) =>
        h("a", { class: "step" + (k === step ? " on" : ""), href: `${base}/${k}`, "aria-current": k === step ? "page" : null }, h("span", { class: "n" }, i + 1), t))),
      summary));
    // 좁은 화면에서 탭이 잘릴 때, 지금 탭이 보이게 가로로 밀어 둠
    requestAnimationFrame(() => {
      const nav = app.querySelector(".steps"), on = nav && nav.querySelector(".step.on");
      if (on && nav.scrollWidth > nav.clientWidth) nav.scrollLeft = on.offsetLeft - (nav.clientWidth - on.offsetWidth) / 2;
    });

    if (step === "concept") return viewConcept(app, s, u, base, hasPassage);
    if (step === "read") return viewRead(app, s, u, base);
    if (step === "one") return viewOne(app, s, u, base, refreshSummary);

    // 전체 보기 / 틀린 문제
    let shown = 0;
    u.groups.forEach((g, gi) => {
      const its = step === "wrong" ? g.items.filter((it) => progress[it.id] === "x") : g.items;
      if (!its.length) return;
      shown += its.length;
      app.append(groupCard(s, g, gi + 1, its, refreshSummary));
    });
    if (!shown) app.append(h("div", { class: "empty" }, step === "wrong" ? "틀린 문제가 없어요 👏" : "문제가 없어요."));
    const nav = h("div", { class: "pager" });
    if (idx > 0) nav.append(h("a", { class: "btn ghost", href: `#/s/${s.id}/${s.units[idx - 1].id}` }, `← ${s.units[idx - 1].title}`));
    nav.append(h("span"));
    if (idx < s.units.length - 1) nav.append(h("a", { class: "btn ghost", href: `#/s/${s.id}/${s.units[idx + 1].id}` }, `${s.units[idx + 1].title} →`));
    app.append(nav);
  }

  // ── 개념: 문제 풀기 전에 핵심 정리부터
  function viewConcept(app, s, u, base, hasPassage) {
    const card = h("section", { class: "group concept", html: u.concept });
    typeset(card);
    app.append(card);
    if (window.STORY.commentBox) app.append(window.STORY.commentBox(`unit:${s.id}/${u.id}`, "이 단원 의견 · 나만의 공부법"));
    app.append(h("div", { class: "bottombar" },
      h("a", { class: "btn ghost", href: `#/guide/${s.id}` }, "📘 과목 공부법"),
      h("a", { class: "btn big", href: `${base}/${hasPassage ? "read" : "one"}` }, hasPassage ? "개념 다 봤어요 · 지문 읽기 →" : "개념 다 봤어요 · 문제 풀기 →")));
  }

  // ── 과목 공부법 + 단원별 개념 한눈에
  function viewGuide(app, sid) {
    const s = subjects.find((x) => x.id === sid);
    if (!s || !s.guide) return viewNotFound(app);
    app.append(h("nav", { class: "crumbs" }, h("a", { href: s.embed ? "#/" : `#/s/${s.id}` }, s.embed ? "← 홈" : `← ${s.name} 단원 목록`)));
    app.append(h("h1", { class: "page-title" }, `📘 ${s.name} 공부법`));
    const how = h("section", { class: "group concept", html: s.guide });
    typeset(how);
    app.append(how);
    const withConcept = s.units.filter((u) => u.concept);
    if (withConcept.length) {
      app.append(h("div", { class: "secthd" }, h("b", {}, "단원별 핵심 개념"), h("span", { class: "muted small" }, "눌러서 펼치기")));
      withConcept.forEach((u) => {
        const body = h("div", { class: "concept", html: u.concept });
        let done = false;
        app.append(h("details", { class: "cdet", ontoggle: (e) => { if (e.target.open && !done) { typeset(body); done = true; } } },
          h("summary", {}, uname(u)),
          body,
          h("a", { class: "btn small", href: `#/s/${s.id}/${u.id}/one` }, "이 단원 문제 풀기 →")));
      });
    }
    if (s.embed) app.append(h("div", { class: "pager" }, h("span"), h("a", { class: "btn", href: `#/s/${s.id}` }, `${s.name} 공부 시작 →`)));
    if (window.STORY.commentBox) app.append(window.STORY.commentBox(`guide:${s.id}`, `${s.name} 공부법 의견 · 나만의 공부법`));
  }

  // ── 지문 읽기: 지문만 쭉 읽고 문제로
  function viewRead(app, s, u, base) {
    u.groups.forEach((g, gi) => {
      if (!g.passage) return;
      const card = h("section", { class: "group read" },
        h("div", { class: "group-head" }, h("span", { class: "group-no" }, gi + 1), g.src ? h("span", { class: "src" }, g.src) : null),
        g.ptitle ? h("div", { class: "topic" }, h("span", { class: "muted small" }, "주제"), h("b", {}, g.ptitle)) : null,
        h("div", { class: "group-q", html: g.q }),
        h("div", { class: "full", html: g.passage }));
      typeset(card);
      app.append(card);
    });
    app.append(h("div", { class: "bottombar" },
      h("span", { class: "muted small" }, "지문 전체를 먼저 읽어 보세요. 밑줄·기호는 문제에 나와요."),
      h("a", { class: "btn big", href: `${base}/one` }, "다 읽었어요 · 문제 풀기 →")));
  }

  // ── 한 문제씩
  function viewOne(app, s, u, base, refreshSummary) {
    const list = [];
    u.groups.forEach((g, gi) => g.items.forEach((it) => list.push({ it, g, gi })));
    if (!list.length) return app.append(h("div", { class: "empty" }, "문제가 없어요."));
    let i = Math.min(getPos(base), list.length - 1);
    const idx = s.units.indexOf(u);
    const stage = h("div", { class: "focus" });
    const bar = h("div", { class: "bottombar" });
    app.append(stage, bar);

    const go = (k) => { i = Math.max(0, Math.min(list.length - 1, k)); setPos(base, i); draw(); window.scrollTo(0, 0); };
    const paintBar = () => {
      const cur = list[i];
      const done = progress[cur.it.id];
      const last = i === list.length - 1;
      const next = last && idx < s.units.length - 1
        ? h("a", { class: "btn" + (done ? " pulse" : ""), href: `#/s/${s.id}/${s.units[idx + 1].id}` }, "다음 단원 →")
        : h("button", { class: "btn" + (done ? " pulse" : ""), type: "button", disabled: last, onclick: () => go(i + 1) }, "다음 →");
      const dotsEl = list.length <= 60 ? h("div", { class: "pdots" }, list.map((x, k) =>
        h("button", { type: "button", "aria-label": `${k + 1}번째 문제`, onclick: () => go(k),
          class: "pdot" + (k === i ? " cur" : "") + (progress[x.it.id] === "o" ? " o" : progress[x.it.id] === "x" ? " x" : "") }))) : null;
      bar.replaceChildren(
        h("button", { class: "btn ghost", type: "button", disabled: i === 0, onclick: () => go(i - 1) }, "← 이전"),
        h("div", { class: "pmid" }, h("b", {}, `${i + 1} / ${list.length}`), dotsEl),
        next);
    };
    const draw = () => {
      const { it, g, gi } = list[i];
      const card = h("section", { class: "group fcard" });
      card.append(h("div", { class: "group-head" },
        h("span", { class: "group-no" }, gi + 1),
        g.stars ? h("span", { class: "stars", title: "난이도" }, stars(g.stars)) : null,
        g.src ? h("span", { class: "src" }, g.src) : null,
        inkTools(card, `ink:q:${it.id}`, { key: `ink:s:${it.id}`, title: `${u.title} ${gi + 1}번${it.label ? " " + it.label : ""}`, passage: g.passage,
          nav: { prev: i > 0 ? () => go(i - 1) : null, next: i < list.length - 1 ? () => go(i + 1) : null } })));
      if (g.q) card.append(h("div", { class: "group-q", html: g.q }));
      if (g.passage) card.append(h("button", { class: "btn ghost small passbtn", type: "button", onclick: () => openPassage(g) }, "📖 지문 보기"));
      const figs = images(s, g.img, g.imgLabels); if (figs) card.append(figs);
      card.append(itemCard(s, it, g, () => { refreshSummary(); paintBar(); }));
      typeset(card);
      // 넓은 화면에서는 지문을 왼쪽에 붙여 둠
      if (window.STORY.inkPage) window.STORY.inkPage.setKey("q:" + it.id);   // 문제마다 필기가 따로 (저절로 저장)
      if (g.passage) {
        const side = h("aside", { class: "pside", html: g.passage });
        typeset(side);
        stage.className = "focus has-passage";
        stage.replaceChildren(side, card);
      } else {
        stage.className = "focus";
        stage.replaceChildren(card);
      }
      paintBar();
      const inp = card.querySelector(".answer-input");
      if (inp && window.matchMedia("(pointer:fine)").matches) inp.focus({ preventScroll: true });
    };
    if (keyHandler) document.removeEventListener("keydown", keyHandler);
    keyHandler = (e) => {
      if (e.target && /INPUT|TEXTAREA|SELECT/.test(e.target.tagName)) return;   // 답 입력 중 Enter 는 채점만
      if (!document.body.contains(stage)) { document.removeEventListener("keydown", keyHandler); keyHandler = null; return; }
      if (/INPUT|TEXTAREA/.test(document.activeElement && document.activeElement.tagName) || e.altKey || e.metaKey || e.ctrlKey) return;
      if (e.key === "ArrowRight") go(i + 1);
      if (e.key === "ArrowLeft") go(i - 1);
      // 1~5: 보기 고르기 · Enter: 채점한 뒤 다음 · S: 별표 · W: 필기
      if (/^[1-9]$/.test(e.key)) { const c = stage.querySelectorAll(".fcard .choice")[+e.key - 1]; if (c) c.click(); }
      if (e.key === "Enter" && stage.querySelector(".fcard .result")) go(i + 1);
      if (e.key.toLowerCase() === "s") { const b = stage.querySelector(".fcard .star-btn"); if (b) b.click(); }
      if (e.key.toLowerCase() === "w" && window.STORY.inkPage) window.STORY.inkPage.toggle();
    };
    document.addEventListener("keydown", keyHandler);
    draw();
  }

  function images(s, files, labels) {
    if (!files || !files.length) return null;
    return h("div", { class: labels ? "figs grid" : "figs" }, files.map((f, i) =>
      h("figure", { class: "fig" },
        h("img", { src: `assets/${s.id}/${f}`, alt: labels ? `보기 ${labels[i]} 그래프` : "문제 그림", loading: "lazy" }),
        labels ? h("figcaption", {}, labels[i]) : null)));
  }

  function groupCard(s, g, no, its, onChange, context) {
    const card = h("section", { class: "group", style: `--c:${s.color}` });
    card.append(h("div", { class: "group-head" },
      h("span", { class: "group-no" }, no),
      g.stars ? h("span", { class: "stars", title: "난이도" }, stars(g.stars)) : null,
      g.src ? h("span", { class: "src" }, g.src) : null,
      context ? h("span", { class: "src" }, context) : null,
      inkTools(card, `ink:g:${its[0].id.replace(/-\d+$/, "")}:${context ? "w" : "a"}`, { key: `ink:s:${its[0].id}`, title: `${no}번`, passage: g.passage })));
    if (g.q) card.append(h("div", { class: "group-q", html: g.q }));
    if (g.passage) card.append(h("details", { class: "pdet", open: !context }, h("summary", {}, "📖 지문"), h("div", { html: g.passage })));
    const figs = images(s, g.img, g.imgLabels);
    if (figs) card.append(figs);
    const solo = g.wide || (g.items.length === 1 && !its[0].label && !its[0].q);
    const wrap = h("div", { class: "items" + (solo ? " solo" : "") });
    its.forEach((it) => wrap.append(itemCard(s, it, g, onChange)));
    card.append(wrap);
    typeset(card);
    return card;
  }

  // ⭐ 별표 (나중에 다시 볼 문제) — story-star-v1 { 문제id: 시각 }, 로그인하면 동기화
  const STAR = "story-star-v1";
  function toggleStar(id) {
    const m = load(STAR);
    if (m[id]) delete m[id]; else m[id] = Date.now();
    store(STAR, m);
    return !!m[id];
  }
  // ❓ 왜 틀렸는지 — story-why-v1 { 문제id: "calc" | "concept" | "read" | "time" | "guess" }, 로그인하면 동기화
  //   오답노트에서 이유별로 골라 볼 수 있어요 (계산 실수만 모아 다시 풀기 등)
  const WHY = "story-why-v1";
  const WHYS = [["calc", "🧮 계산 실수"], ["concept", "🤔 개념 몰라서"], ["read", "👀 문제 잘못 읽음"], ["time", "⏰ 시간 부족"], ["guess", "🎲 찍었음"]];
  function whyRow(it) {
    const row = h("div", { class: "why-row" }, h("span", { class: "muted small" }, "왜 틀렸어요?"));
    const paint = () => {
      const cur = load(WHY)[it.id];
      row.querySelectorAll(".chip").forEach((b) => { const on = b.dataset.why === cur; b.classList.toggle("on", on); b.setAttribute("aria-pressed", String(on)); });
    };
    WHYS.forEach(([k, t]) => row.append(h("button", { class: "chip", type: "button", "data-why": k, onclick: () => {
      const m = load(WHY);
      if (m[it.id] === k) delete m[it.id]; else m[it.id] = k;
      store(WHY, m); save(); paint();
    } }, t)));
    paint();
    return row;
  }
  function starBtn(it) {
    const on = !!load(STAR)[it.id];
    const b = h("button", { class: "star-btn" + (on ? " on" : ""), type: "button", title: "별표 — 나중에 다시 보기 (S)", "aria-label": "별표", "aria-pressed": String(on) }, on ? "★" : "☆");
    b.addEventListener("click", () => {
      const now = toggleStar(it.id);
      b.classList.toggle("on", now); b.textContent = now ? "★" : "☆"; b.setAttribute("aria-pressed", String(now));
      if (window.STORY.toast) window.STORY.toast(now ? "⭐ 별표했어요" : "별표를 뺐어요");
    });
    return b;
  }
  // ⚡ 벼락치기: 한 장 요약 · 함정 · 시간별 순서 · 꼭 풀 문제(틀린 문제 → 🎯🔥 → 🎯, 그룹마다 2문제까지)
  function viewCram(app, sid) {
    const s = subjects.find((x) => x.id === sid);
    const list = subjects.filter((x) => CRAM[x.id] && (x.exam || !subjects.some((y) => y.exam))).sort(byExamDate);
    app.append(h("h1", { class: "page-title" }, "⚡ 벼락치기", s ? ` · ${s.name}` : ""));
    app.append(h("div", { class: "picks" }, list.map((x) =>
      h("a", { class: "chip" + (x === s ? " on" : ""), href: `#/cram/${x.id}` }, x.exam && x.exam.date ? `${dayLabel(x.exam.date)} ${x.name}` : x.name))));
    if (!s || !CRAM[sid]) {
      app.append(h("p", { class: "muted" }, "시험 직전에 볼 과목을 고르세요. 과목마다 한 장 요약, 자주 틀리는 함정, 남은 시간별 공부 순서, 꼭 풀 문제가 있어요."));
      return;
    }
    const c = CRAM[sid];
    if (c.plan) app.append(h("section", { class: "group cram-plan" }, h("h3", {}, "⏱ 남은 시간별 순서"),
      h("ul", {}, c.plan.map(([t, d]) => h("li", {}, h("b", {}, t), " — ", d)))));
    const sheet = h("section", { class: "group concept cram-sheet", html: c.sheet });
    typeset(sheet);
    app.append(h("div", { class: "secthd" }, h("b", {}, "📄 한 장 요약"),
      h("button", { class: "link", type: "button", onclick: () => window.print() }, "🖨 인쇄")), sheet);
    if (c.traps) {
      const tr = h("section", { class: "group cram-traps" }, h("h3", {}, "⚠️ 자주 틀리는 함정"), h("ul", {}, c.traps.map((t) => h("li", { html: t }))));
      typeset(tr); app.append(tr);
    }
    if (window.STORY.flashTerms && window.STORY.flashTerms(sid).length) {
      app.append(h("div", { class: "picks" }, h("a", { class: "chip", href: `#/flash/${sid}` }, `📇 공식 카드로 확인 (${window.STORY.flashTerms(sid).length}장)`)));
    }
    if (s.embed) {
      app.append(h("div", { class: "pager" }, h("span"), h("a", { class: "btn", href: `#/s/${s.id}` }, `${s.name} 공부장 열기 →`)));
      return;
    }
    if (s.book) app.append(h("div", { class: "picks" }, h("a", { class: "chip", href: `#/book/${s.id}` }, "📗 영어 공부장 「실전」 서술형 워크시트"), h("a", { class: "chip", href: "#/eng" }, "📖 본문 해설")));
    // 꼭 풀 문제
    const units = s.units.filter((u) => s.exam ? inScope(s, u) : unitTerm(u) === STORY.term);
    const rank = (it) => (progress[it.id] === "x" ? 0 : it.hot && it.hard ? 1 : it.hot ? 2 : it.hard ? 3 : 9);
    const cand = [];
    units.forEach((u) => u.groups.forEach((g, gi) => {
      const its = g.items.filter((it) => rank(it) < 9 && progress[it.id] !== "o").sort((a, b) => rank(a) - rank(b)).slice(0, 2);
      its.forEach((it) => cand.push({ u, g, gi, it, r: rank(it) }));
    }));
    // 순위 높은 것부터 30문제, 고른 뒤에는 단원 순서대로 보여 줘요
    const pickIds = new Set(cand.slice().sort((a, b) => a.r - b.r).slice(0, 30).map((x) => x.it.id));
    app.append(h("div", { class: "secthd" }, h("b", {}, `✏️ 꼭 풀 문제 ${pickIds.size}개`),
      h("span", { class: "muted small" }, "내가 틀린 문제 → 🎯🔥 → 🎯 순서로, 이미 맞힌 문제는 빼고 골라요")));
    if (!pickIds.size) app.append(h("div", { class: "empty" }, "고를 문제가 없어요. 🎯 문제를 다 맞혔어요! ", h("a", { href: `#/test/${s.id}` }, "시험 보기로 마무리")));
    const shown = new Set();
    let no = 0;
    cand.forEach(({ u, g, gi }) => {
      const key = `${u.id}/${gi}`;
      if (shown.has(key)) return;
      const its = g.items.filter((it) => pickIds.has(it.id));
      if (!its.length) return;
      shown.add(key);
      app.append(groupCard(s, g, ++no, its, null, `${s.name} · ${uname(u)}`));
    });
    app.append(h("div", { class: "pager" }, h("a", { class: "btn ghost", href: `#/hot/${s.id}` }, "🎯 출제 예상 전체"), h("a", { class: "btn", href: `#/test/${s.id}` }, "📝 시험 보기로 마무리 →")));
  }

  // 🎯 출제 예상 · 🔥 고난도 모아 풀기 — 고른 시험범위 안에서만
  function viewHot(app, sid, mode) {
    const only = subjects.find((x) => x.id === sid);
    const want = mode === "hard" ? (it) => it.hard : mode === "all" ? (it) => it.hot || it.hard : (it) => it.hot;
    const pick = (s) => s.units.filter((u) => s.exam ? inScope(s, u) : unitTerm(u) === STORY.term);
    const countOf = (s, f) => pick(s).flatMap(allItems).filter(f).length;
    app.append(h("h1", { class: "page-title" }, "🎯 출제 예상 · 🔥 고난도", only ? ` · ${only.name}` : ""));
    app.append(h("p", { class: "muted" },
      "🎯 출제 예상: 학교 학습지 · 복습평가, 교과서 중단원 · 대단원 평가 · 익힘책, 시험범위로 정해진 학평 문항에서 만든 문제예요. ",
      "🔥 고난도: ★★★ 문제와 계산 · 추론이 긴 단원이에요. 둘 다 고른 시험범위 안에서만 모아요."));
    const anyExam = subjects.some((s) => s.exam);
    const list = subjects.filter((s) => !s.embed && (!anyExam || s.exam) && pick(s).length && countOf(s, (it) => it.hot || it.hard)).sort(byExamDate);
    app.append(h("div", { class: "picks" }, list.map((s) =>
      h("a", { class: "chip" + (only === s ? " on" : ""), href: `#/hot/${s.id}${mode ? "/" + mode : ""}` },
        `${s.name} · 🎯${countOf(s, (it) => it.hot)} 🔥${countOf(s, (it) => it.hard)}`))));
    if (!only) {
      if (!list.length) app.append(h("div", { class: "empty" }, "고른 시험범위에 표시된 문제가 아직 없어요."));
      else app.append(h("p", { class: "muted" }, "위에서 과목을 고르세요."));
      return;
    }
    app.append(h("div", { class: "seg" }, h("b", {}, "보기"),
      [["", "🎯 출제 예상"], ["hard", "🔥 고난도"], ["all", "둘 다"]].map(([v, t]) =>
        h("a", { class: "chip" + ((mode || "") === v ? " on" : ""), href: `#/hot/${only.id}${v ? "/" + v : ""}` }, t)),
      h("a", { class: "link", href: `#/test/${only.id}` }, "📝 시험 보기에서 섞어 풀기")));
    let count = 0;
    pick(only).forEach((u) => u.groups.forEach((g, gi) => {
      const its = g.items.filter(want);
      if (!its.length) return;
      count += its.length;
      app.append(groupCard(only, g, gi + 1, its, null, `${only.name} · ${uname(u)}`));
    }));
    if (!count) app.append(h("div", { class: "empty" }, "이 과목의 시험범위에는 표시된 문제가 없어요."));
  }

  function viewStar(app, sid) {
    const only = subjects.find((x) => x.id === sid);
    const stars = load(STAR);
    app.append(h("h1", { class: "page-title" }, "⭐ 별표 문제", only ? ` · ${only.name}` : ""));
    app.append(h("p", { class: "muted" }, "문제 오른쪽 위 ☆ 를 누르면 여기에 모여요. 헷갈리는 문제, 시험 전에 다시 볼 문제를 별표해 두세요."));
    let count = 0;
    (only ? [only] : subjects).forEach((s) => s.units.forEach((u) => u.groups.forEach((g, gi) => {
      const its = g.items.filter((it) => stars[it.id]);
      if (!its.length) return;
      count += its.length;
      app.append(groupCard(s, g, gi + 1, its, null, `${s.name} · ${u.title}`));
    })));
    if (!count) app.append(h("div", { class: "empty" }, "아직 별표한 문제가 없어요."));
  }

  // ── 🔍 검색: 문제 · 지문 · 개념 · 공부법
  const strip = (html) => String(html || "").replace(/<[^>]+>/g, " ").replace(/\$|\\[a-z]+|[{}]/gi, " ").replace(/&[a-z]+;/g, " ").replace(/\s+/g, " ").trim();
  function viewSearch(app, q0) {
    app.append(h("h1", { class: "page-title" }, "🔍 검색"));
    const input = h("input", { class: "answer-input search-in", type: "search", placeholder: "문제 · 지문 · 개념 · 공부법에서 찾기 (예: 도함수, 기본권, print)", value: q0 || "", "aria-label": "검색어" });
    const out = h("div", { class: "search-out" });
    app.append(input, out);
    const run = () => {
      const q = input.value.trim().toLowerCase();
      history.replaceState(null, "", "#/search/" + encodeURIComponent(input.value.trim()));
      if (q.length < 1) { out.replaceChildren(h("p", { class: "muted small" }, "두 글자 이상 쓰면 더 잘 찾아져요.")); return; }
      const res = [];
      const hit = (text) => { const t = strip(text); const i = t.toLowerCase().indexOf(q); return i < 0 ? null : (i > 30 ? "…" : "") + t.slice(Math.max(0, i - 30), i + q.length + 50) + "…"; };
      subjects.forEach((s) => {
        if (s.guide) { const m = hit(s.guide); if (m) res.push({ kind: "📘 공부법", title: s.name, href: `#/guide/${s.id}`, m }); }
        s.units.forEach((u) => {
          if (u.concept) { const m = hit(u.concept); if (m) res.push({ kind: "💡 개념", title: `${s.name} · ${u.title}`, href: `#/s/${s.id}/${u.id}/concept`, m }); }
          let k = 0;
          u.groups.forEach((g, gi) => g.items.forEach((it) => {
            const idx = k++;
            const m = hit([g.q, g.ptitle, it.label, it.q, it.a, (it.choices || []).join(" "), it.explain, (it.steps || []).join(" ")].join(" ")) || hit(g.passage);
            if (m) res.push({ kind: "✏️ 문제", title: `${s.name} · ${u.title} ${gi + 1}번 ${it.label || ""}`, m, go: () => { setPos(`#/s/${s.id}/${u.id}`, idx); location.hash = `#/s/${s.id}/${u.id}/one`; }, st: progress[it.id] });
          }));
        });
      });
      out.replaceChildren(h("p", { class: "muted small" }, `${res.length}개 찾았어요${res.length > 80 ? " (앞의 80개만 보여요)" : ""}`),
        ...res.slice(0, 80).map((r) => {
          const box = h(r.href ? "a" : "button", { class: "search-hit", ...(r.href ? { href: r.href } : { type: "button", onclick: r.go }) },
            h("div", {}, h("span", { class: "chip" }, r.kind), " ", h("b", {}, r.title), r.st ? h("span", { class: r.st === "o" ? "ok-dot" : "x-dot" }, r.st === "o" ? " ⭕" : " ❌") : null),
            h("div", { class: "muted small" }, r.m));
          return box;
        }));
    };
    let t = 0;
    input.addEventListener("input", () => { clearTimeout(t); t = setTimeout(run, 200); });
    run();
    setTimeout(() => input.focus(), 50);
  }

  // ✏️ 필기 버튼들 (js/ink.js) — 카드 머리 오른쪽에 붙음
  function inkTools(card, key, scratch) {
    const S = window.STORY;
    if (!S.inkButton) return null;
    return h("span", { class: "ink-tools" }, S.inkButton(),
      scratch ? h("button", { class: "ink-toggle scratch", type: "button", title: "넓은 연습장에 풀기", onclick: () => S.openScratch(scratch.key, scratch.title, { card, passage: scratch.passage, typeset, nav: scratch.nav }) }, "📓 연습장") : null);
  }

  // 수학 기호 자판 (√ ∞ ^ …) — 답 칸에 커서 자리에 끼워 넣어요
  function mathKeys(input) {
    const keys = ["√", "∞", "-", "/", "^", "Δx", "(", ")", ","];
    return h("div", { class: "keys" }, keys.map((k) => h("button", {
      class: "key", type: "button", tabindex: "-1",
      onmousedown: (e) => e.preventDefault(),
      onclick: () => {
        const a = input.selectionStart ?? input.value.length, b = input.selectionEnd ?? a;
        input.value = input.value.slice(0, a) + k + input.value.slice(b);
        input.focus(); input.setSelectionRange(a + k.length, a + k.length);
        input.dispatchEvent(new Event("input", { bubbles: true }));
      },
    }, k)));
  }

  // 풀이 과정: 틀렸을 때는 펼쳐서, 맞았을 때는 접어서 보여 줌
  function stepsEl(it, open) {
    if (!it.steps || !it.steps.length) return null;
    return h("details", { class: "steps-sol", open: !!open },
      h("summary", {}, "📝 풀이 과정"),
      h("ol", {}, it.steps.map((t) => h("li", { html: t }))));
  }

  function itemCard(s, it, g, onChange) {
    const el = h("div", { class: "item", "data-id": it.id });
    const draw = () => {
      el.replaceChildren(starBtn(it));
      const st = progress[it.id];
      el.className = "item" + (st === "o" ? " is-o" : st === "x" ? " is-x" : "") + (it.type === "self" ? " is-self" : "");
      const mk = markChips(it);
      if (mk) el.append(mk);
      if (it.label || it.q) {
        el.append(h("div", { class: "item-q" },
          it.label ? h("span", { class: "label" }, it.label) : null,
          it.q ? h("span", { html: it.q }) : null));
      }
      const figs = images(s, it.img);
      if (figs) el.append(figs);

      if (st) el.append(result(st));
      else el.append(answerArea());
      typeset(el);
    };
    const mark = (st) => { setState(it.id, st); draw(); onChange && onChange(); };

    function result(st) {
      const box = h("div", { class: "result" },
        h("div", { class: "verdict" }, st === "o" ? "⭕ 정답!" : "❌ 다시 확인해 봐요"),
        h("div", { class: "answer" }, h("span", { class: "muted" }, "정답 "), h("span", { html: it.a })));
      const explain = it.explain || g.explain;
      if (explain) box.append(h("div", { class: "explain", html: "💡 " + explain }));
      const sol = stepsEl(it, st === "x");
      if (sol) box.append(sol);
      const row = h("div", { class: "row" });
      if (st === "x") box.append(whyRow(it));
      if (st === "x" && it.type === "input") {
        row.append(h("button", { class: "btn ghost small", onclick: () => mark("o") }, "내 답도 맞아요"));
      }
      row.append(h("button", { class: "btn ghost small", onclick: () => mark(null) }, "다시 풀기"));
      box.append(row);
      return box;
    }

    function answerArea() {
      if (it.type === "code") return codeArea();
      if (it.type === "choice" || it.type === "multi") return choiceArea();
      if (it.type === "self") return selfArea();
      return inputArea();
    }

    function inputArea() {
      const input = h("input", {
        class: "answer-input", type: "text", inputmode: "text", autocomplete: "off", autocapitalize: "off", spellcheck: "false",
        placeholder: "답 입력", "aria-label": `${it.label || ""} 답 입력`,
      });
      const go = () => { if (input.value.trim()) mark(checkInput(it, input.value) ? "o" : "x"); else input.focus(); };
      input.addEventListener("keydown", (e) => { if (e.key === "Enter") go(); });
      const area = h("div", { class: "answer-area" },
        h("div", { class: "row" }, input, h("button", { class: "btn", onclick: go }, "채점")));
      if (s.mathInput) area.append(mathKeys(input));
      area.append(h("button", { class: "link", onclick: () => mark("x") }, "모르겠어요 · 정답 보기"));
      return area;
    }

    function choiceArea() {
      const choices = it.shuffle ? shuffle(it.choices) : it.choices;
      const area = h("div", { class: "answer-area" });
      const cls = "choices" + (choices.some((c) => c.length > 14) ? " long" : "");
      if (it.type === "choice") {
        area.append(h("div", { class: cls }, choices.map((c) =>
          h("button", { class: "choice", html: c, onclick: () => mark(c === it.ok[0] ? "o" : "x") }))));
        return area;
      }
      const picked = new Set();
      area.append(h("div", { class: cls }, choices.map((c) => {
        const b = h("button", {
          class: "choice", html: c, "aria-pressed": "false",
          onclick: () => {
            picked.has(c) ? picked.delete(c) : picked.add(c);
            b.classList.toggle("on", picked.has(c));
            b.setAttribute("aria-pressed", picked.has(c));
          },
        });
        return b;
      })));
      area.append(h("div", { class: "row" },
        h("span", { class: "muted small" }, "있는 대로 모두 고르세요"),
        h("button", {
          class: "btn", onclick: () => {
            const ok = new Set(it.ok);
            mark(picked.size === ok.size && [...picked].every((c) => ok.has(c)) ? "o" : "x");
          },
        }, "채점")));
      return area;
    }

    // 코드 작성: 앱 안에서 실행 · 자동 채점 (js/pyrun.js). 모든 테스트를 통과하면 ⭕
    function codeArea() {
      const S = window.STORY;
      if (!S.pyRunner) return h("div", { class: "muted small" }, "파이썬 실행기를 불러오지 못했어요.");
      return h("div", { class: "answer-area" },
        S.pyRunner({ starter: it.starter, tests: it.tests, solution: it.solution, saveKey: it.id, onPass: () => setTimeout(() => mark("o"), 900) }),
        h("button", { class: "link", onclick: () => mark("x") }, "모르겠어요 · 모범 답안 보기"));
    }

    function selfArea() {
      const area = h("div", { class: "answer-area" });
      area.append(h("textarea", { class: "answer-note", rows: "2", placeholder: "여기에 답이나 풀이를 적어 보세요 (선택)" }));
      const reveal = h("div", { class: "reveal hidden" },
        h("div", { class: "answer" }, h("span", { class: "muted" }, "정답 "), h("span", { html: it.a })),
        (it.explain ? h("div", { class: "explain", html: "💡 " + it.explain }) : null),
        stepsEl(it, true),
        h("div", { class: "row" },
          h("span", { class: "muted small" }, "스스로 채점"),
          h("button", { class: "btn ok", onclick: () => mark("o") }, "⭕ 맞았어요"),
          h("button", { class: "btn no", onclick: () => mark("x") }, "❌ 틀렸어요")));
      const btn = h("button", {
        class: "btn ghost", onclick: () => { reveal.classList.remove("hidden"); btn.remove(); typeset(reveal); },
      }, "정답 보기");
      area.append(btn, reveal);
      return area;
    }

    draw();
    return el;
  }

  // ───────────────────────── 화면: 오답노트
  let wrongWhy = null;   // 오답노트에서 고른 틀린 이유 (null = 전체)
  function viewWrong(app, sid) {
    const only = subjects.find((x) => x.id === sid);
    app.append(h("h1", { class: "page-title" }, "오답노트", only ? ` · ${only.name}` : ""));
    app.append(h("p", { class: "muted" }, "틀린 문제만 모았어요. 다시 풀어서 맞히면 다음에 열 때 목록에서 빠져요."));
    const why = load(WHY);
    const tagOf = (it) => why[it.id] || "none";
    const allX = (only ? [only] : subjects).flatMap((s) => s.units.flatMap((u) => u.groups.flatMap((g) => g.items.filter((it) => progress[it.id] === "x"))));
    if (allX.length) {
      const cnt = {};
      allX.forEach((it) => { cnt[tagOf(it)] = (cnt[tagOf(it)] || 0) + 1; });
      if (wrongWhy && !cnt[wrongWhy]) wrongWhy = null;
      const chip = (k, t, n) => h("button", { class: "chip" + (wrongWhy === k ? " on" : ""), type: "button", "aria-pressed": String(wrongWhy === k),
        onclick: () => { wrongWhy = wrongWhy === k ? null : k; render(); } }, `${t} ${n}`);
      app.append(h("div", { class: "picks why-filter" },
        h("span", { class: "muted small" }, "❓ 틀린 이유로 골라 보기"),
        h("button", { class: "chip" + (!wrongWhy ? " on" : ""), type: "button", onclick: () => { wrongWhy = null; render(); } }, `전체 ${allX.length}`),
        WHYS.filter(([k]) => cnt[k]).map(([k, t]) => chip(k, t, cnt[k])),
        cnt.none ? chip("none", "· 아직 안 고름", cnt.none) : null));
    }
    let count = 0;
    (only ? [only] : subjects).forEach((s) => {
      s.units.forEach((u) => {
        u.groups.forEach((g, gi) => {
          const its = g.items.filter((it) => progress[it.id] === "x" && (!wrongWhy || tagOf(it) === wrongWhy));
          if (!its.length) return;
          count += its.length;
          app.append(groupCard(s, g, gi + 1, its, null, `${s.name} · ${u.title}`));
        });
      });
    });
    if (!allX.length) app.append(h("div", { class: "empty" }, "틀린 문제가 없어요. 멋져요! 🎉"));
  }

  // ───────────────────────── 화면: 시험 보기
  // 채점 가능한 문제(입력·선택)만 골라 한 번에 풀고 제출하면 점수와 해설을 보여 줌
  let testRun = null;
  function testPool(s, unitIds) {
    const out = [];
    s.units.forEach((u) => {
      if (!unitIds.has(u.id)) return;
      u.groups.forEach((g, gi) => g.items.forEach((it) => { if (it.type !== "self" && it.type !== "code") out.push({ it, g, u, gi }); }));
    });
    return out;
  }
  // 📈 시험 기록 — story-tests-v1 { 과목id: [{ d: 날짜, t: 시각, n: 문제 수, o: 맞은 수, m: 걸린 분 }] } 최근 30번, 로그인하면 동기화
  const TESTLOG = "story-tests-v1";
  function logTest(run, right) {
    const all = load(TESTLOG);
    const list = (all[run.sid] || []).concat([{ d: today(), t: run.end, n: run.qs.length, o: right, m: Math.max(1, Math.round((run.end - run.start) / 60000)) }]).slice(-30);
    all[run.sid] = list;
    store(TESTLOG, all); save();
  }
  function testHistory(sid) {
    const list = (load(TESTLOG)[sid] || []).slice(-10);
    if (!list.length) return null;
    const pct = (r) => Math.round((r.o / r.n) * 100);
    const last = list[list.length - 1], best = Math.max(...list.map(pct));
    return h("section", { class: "group test-log" },
      h("div", { class: "seg" }, h("b", {}, "📈 지난 시험 기록"),
        h("span", { class: "muted small" }, `최근 ${list.length}번 · 최고 ${best}점 · 지난번 ${pct(last)}점`)),
      h("div", { class: "tl-bars" }, list.map((r) => h("div", { class: "tl-col", title: `${dayLabel(r.d)} · ${r.o}/${r.n} · ${r.m}분` },
        h("span", { class: "tl-v" }, pct(r)),
        h("div", { class: "tl-bar" }, h("span", { style: `height:${Math.max(4, pct(r))}%` })),
        h("small", { class: "muted" }, `${+r.d.slice(5, 7)}/${+r.d.slice(8, 10)}`)))));
  }
  function viewTest(app, sid) {
    const s = subjects.find((x) => x.id === sid);
    if (!s || s.embed) return viewNotFound(app);
    if (testRun && testRun.sid === sid) return testRun.done ? viewTestResult(app, s) : viewTestRun(app, s);

    app.append(h("nav", { class: "crumbs" }, h("a", { href: `#/s/${s.id}` }, `← ${s.name} 단원 목록`)));
    app.append(h("h1", { class: "page-title" }, "시험 보기"));
    app.append(h("p", { class: "muted" }, "채점 없이 끝까지 풀고 한 번에 제출해요. 틀린 문제는 오답노트에 들어가요."));
    const hist = testHistory(sid);
    if (hist) app.append(hist);
    const units = s.units.filter((u) => unitTerm(u) === STORY.term);
    if (!units.length) return app.append(termEmpty("단원"));
    // 고른 시험범위에 든 단원부터 골라 둬요 (과목 전체가 범위거나 범위 단원이 없으면 전체)
    const scoped = units.filter((u) => inScope(s, u));
    const picked = new Set((scoped.length ? scoped : units).map((u) => u.id));
    const opts = { count: 20, limit: 0, wrongOnly: false, hotOnly: false, hardOnly: false };
    const info = h("div", { class: "muted small" });
    const refresh = () => {
      let pool = testPool(s, picked);
      if (opts.wrongOnly) pool = pool.filter((x) => progress[x.it.id] === "x");
      if (opts.hotOnly) pool = pool.filter((x) => x.it.hot);
      if (opts.hardOnly) pool = pool.filter((x) => x.it.hard);
      info.textContent = `고른 범위의 문제 ${pool.length}개 중 ${Math.min(opts.count || pool.length, pool.length)}개를 무작위로 내요.`;
      return pool;
    };
    const unitBox = h("div", { class: "picks" }, units.map((u) => {
      const b = h("button", { class: "chip" + (picked.has(u.id) ? " on" : ""), type: "button", "data-u": u.id, onclick: () => {
        picked.has(u.id) ? picked.delete(u.id) : picked.add(u.id);
        b.classList.toggle("on", picked.has(u.id)); refresh();
      } }, uname(u));
      return b;
    }));
    const seg = (label, key, values) => h("div", { class: "seg" }, h("b", {}, label), values.map(([v, t]) => {
      const b = h("button", { class: "chip" + (opts[key] === v ? " on" : ""), type: "button", onclick: () => {
        opts[key] = v; b.parentNode.querySelectorAll(".chip").forEach((c) => c.classList.remove("on")); b.classList.add("on"); refresh();
      } }, t);
      return b;
    }));
    app.append(h("div", { class: "group" },
      h("div", { class: "seg" }, h("b", {}, "범위"),
        h("button", { class: "link", type: "button", onclick: () => { units.forEach((u) => picked.add(u.id)); unitBox.querySelectorAll(".chip").forEach((c) => c.classList.add("on")); refresh(); } }, "전체"),
        scoped.length && scoped.length < units.length ? h("button", { class: "link", type: "button", onclick: () => {
          picked.clear(); scoped.forEach((u) => picked.add(u.id));
          unitBox.querySelectorAll(".chip").forEach((c) => c.classList.toggle("on", picked.has(c.dataset.u))); refresh();
        } }, `📌 ${STORY.examScope.no}차 범위만`) : null,
        h("button", { class: "link", type: "button", onclick: () => { picked.clear(); unitBox.querySelectorAll(".chip").forEach((c) => c.classList.remove("on")); refresh(); } }, "모두 빼기")),
      unitBox,
      seg("문제 수", "count", [[10, "10"], [20, "20"], [30, "30"], [0, "전부"]]),
      seg("시간", "limit", [[0, "제한 없음"], [10, "10분"], [20, "20분"], [30, "30분"], [50, "50분"]]),
      h("label", { class: "toggle" }, h("input", { type: "checkbox", onchange: (e) => { opts.wrongOnly = e.target.checked; refresh(); } }), " 전에 틀린 문제만"),
      h("label", { class: "toggle" }, h("input", { type: "checkbox", onchange: (e) => { opts.hotOnly = e.target.checked; refresh(); } }), " 🎯 출제 예상만"),
      h("label", { class: "toggle" }, h("input", { type: "checkbox", onchange: (e) => { opts.hardOnly = e.target.checked; refresh(); } }), " 🔥 고난도만"),
      info,
      h("button", { class: "btn big", type: "button", onclick: () => {
        const pool = shuffle(refresh());
        if (!pool.length) { info.textContent = "고른 범위에 문제가 없어요."; return; }
        const qs = opts.count ? pool.slice(0, opts.count) : pool;
        if (window.STORY.inkClear) window.STORY.inkClear("ink:p:test/");   // 지난 시험의 필기는 지움
        testRun = { sid, qs, ans: {}, start: Date.now(), limit: opts.limit * 60000, done: false };
        render();
      } }, "시작하기")));
    refresh();
  }

  let tick = 0;
  function viewTestRun(app, s) {
    const run = testRun;
    const bar = h("div", { class: "testbar" });
    const paintBar = () => {
      const answered = run.qs.filter((q) => run.ans[q.it.id] != null && run.ans[q.it.id] !== "").length;
      const el = Date.now() - run.start;
      const left = run.limit ? Math.max(0, run.limit - el) : null;
      const mm = (ms) => `${Math.floor(ms / 60000)}:${String(Math.floor(ms / 1000) % 60).padStart(2, "0")}`;
      bar.replaceChildren(
        h("span", {}, `${answered}/${run.qs.length} 답함`),
        h("span", { class: left !== null && left < 60000 ? "warn" : "" }, left !== null ? `남은 시간 ${mm(left)}` : `${mm(el)} 지남`),
        h("button", { class: "btn", type: "button", onclick: () => finish(false) }, "제출"));
      if (left === 0) finish(true);
    };
    const finish = (timeout) => {
      if (run.done) return;
      const left = run.qs.filter((q) => run.ans[q.it.id] == null || run.ans[q.it.id] === "").length;
      if (!timeout && left && !confirm(`아직 ${left}문제를 안 풀었어요. 제출할까요?`)) return;
      clearInterval(tick);
      run.done = true; run.end = Date.now(); run.timeout = timeout;
      const right = [], wrong = [];
      run.qs.forEach((q) => {
        const a = run.ans[q.it.id];
        let ok = false;
        if (q.it.type === "input") ok = a != null && a !== "" && checkInput(q.it, a);
        else if (q.it.type === "choice") ok = a === q.it.ok[0];
        else if (q.it.type === "multi") { const set = new Set(a || []); ok = set.size === q.it.ok.length && q.it.ok.every((c) => set.has(c)); }
        q.ok = ok; (ok ? right : wrong).push(q.it.id);
      });
      if (right.length) setStates(right, "o");
      if (wrong.length) setStates(wrong, "x");
      logTest(run, right.length);
      window.scrollTo(0, 0); render();
    };
    clearInterval(tick); tick = setInterval(() => { if (!document.body.contains(bar)) clearInterval(tick); else paintBar(); }, 1000);
    paintBar();
    app.append(bar);

    run.qs.forEach((q, k) => {
      const card = h("section", { class: "group" });
      card.append(h("div", { class: "group-head" }, h("span", { class: "group-no" }, k + 1),
        q.g.stars ? h("span", { class: "stars" }, stars(q.g.stars)) : null, h("span", { class: "src" }, q.u.title),
        inkTools(card, `ink:t:${q.it.id}`, { key: `ink:t:s:${q.it.id}`, title: `시험 ${k + 1}번`, passage: q.g.passage })));
      if (q.g.q) card.append(h("div", { class: "group-q", html: q.g.q }));
      if (q.g.passage) card.append(h("button", { class: "btn ghost small passbtn", type: "button", onclick: () => openPassage(q.g) }, "📖 지문 보기"));
      const figs = images(s, q.g.img, q.g.imgLabels); if (figs) card.append(figs);
      const item = h("div", { class: "item" });
      const mc = markChips(q.it); if (mc) item.append(mc);
      if (q.it.label || q.it.q) item.append(h("div", { class: "item-q" }, q.it.label ? h("span", { class: "label" }, q.it.label) : null, q.it.q ? h("span", { html: q.it.q }) : null));
      const f2 = images(s, q.it.img); if (f2) item.append(f2);
      if (q.it.type === "input") {
        const inp = h("input", { class: "answer-input", type: "text", autocomplete: "off", autocapitalize: "off", spellcheck: "false",
          placeholder: "답 입력", "aria-label": `${k + 1}번 답 입력`, value: run.ans[q.it.id] || "", oninput: (e) => { run.ans[q.it.id] = e.target.value; },
          // Enter: 다음 답 칸으로
          onkeydown: (e) => {
            if (e.key !== "Enter" || e.isComposing) return;
            e.preventDefault();
            const all = [...app.querySelectorAll(".answer-input")], nx = all[all.indexOf(e.target) + 1];
            if (nx) { nx.focus(); nx.scrollIntoView({ block: "center", behavior: "smooth" }); } else e.target.blur();
          } });
        item.append(inp);
        if (s.mathInput) item.append(mathKeys(inp));   // 시험에서도 √ ∞ 같은 기호를 눌러 넣기
      } else {
        const choices = q.choices || (q.choices = q.it.shuffle ? shuffle(q.it.choices) : q.it.choices);
        const multi = q.it.type === "multi";
        const box = h("div", { class: "choices" + (choices.some((c) => c.length > 14) ? " long" : "") });
        choices.forEach((c) => {
          const cur = run.ans[q.it.id];
          const on = multi ? (cur || []).includes(c) : cur === c;
          const b = h("button", { class: "choice" + (on ? " on" : ""), type: "button", html: c, onclick: () => {
            if (multi) {
              const set = new Set(run.ans[q.it.id] || []); set.has(c) ? set.delete(c) : set.add(c);
              run.ans[q.it.id] = [...set]; b.classList.toggle("on", set.has(c));
            } else {
              run.ans[q.it.id] = c; box.querySelectorAll(".choice").forEach((x) => x.classList.remove("on")); b.classList.add("on");
            }
          } });
          box.append(b);
        });
        if (multi) item.append(h("div", { class: "muted small" }, "있는 대로 모두 고르세요"));
        item.append(box);
      }
      card.append(item);
      typeset(card);
      app.append(card);
    });
    app.append(h("div", { class: "pager" }, h("span"), h("button", { class: "btn big", type: "button", onclick: () => finish(false) }, "제출하기")));
  }

  function viewTestResult(app, s) {
    const run = testRun;
    const right = run.qs.filter((q) => q.ok).length;
    const pct = Math.round((right / run.qs.length) * 100);
    const mins = Math.max(1, Math.round((run.end - run.start) / 60000));
    app.append(h("div", { class: "score" },
      h("div", { class: "big" }, `${pct}점`),
      h("div", {}, `${run.qs.length}문제 중 ${right}개 맞음 · ${mins}분${run.timeout ? " · 시간 종료" : ""}`)));
    // 단원별 정답률
    const byUnit = new Map();
    run.qs.forEach((q) => { const r = byUnit.get(q.u) || { n: 0, o: 0 }; r.n++; if (q.ok) r.o++; byUnit.set(q.u, r); });
    app.append(h("div", { class: "group" }, h("b", {}, "단원별 정답률"),
      [...byUnit].map(([u, r]) => h("div", { class: "hrow" },
        h("span", {}, u.title), h("span", { class: "muted" }, `${r.o}/${r.n}`),
        h("div", { class: "bar" }, h("span", { class: "bar-o", style: `width:${Math.round((r.o / r.n) * 100)}%` }))))));
    const wrong = run.qs.filter((q) => !q.ok);
    app.append(h("div", { class: "row" },
      wrong.length ? h("button", { class: "btn", type: "button", onclick: () => {
        if (window.STORY.inkClear) window.STORY.inkClear("ink:p:test/");   // 지난 시험의 필기는 지움
        testRun = { sid: run.sid, qs: shuffle(wrong.map((q) => ({ it: q.it, g: q.g, u: q.u, gi: q.gi }))), ans: {}, start: Date.now(), limit: run.limit, done: false };
        render();
      } }, "틀린 것만 다시 시험") : null,
      h("button", { class: "btn ghost", type: "button", onclick: () => { testRun = null; render(); } }, "새 시험"),
      h("a", { class: "btn ghost", href: `#/s/${s.id}` }, "단원 목록")));
    if (wrong.length) app.append(h("div", { class: "secthd" }, h("b", {}, `틀린 문제 ${wrong.length}개`)));
    wrong.forEach((q) => {
      const a = run.ans[q.it.id];
      const mine = a == null || a === "" || (Array.isArray(a) && !a.length) ? "(안 품)" : Array.isArray(a) ? a.join(", ") : a;
      const card = h("section", { class: "group" },
        h("div", { class: "group-head" }, h("span", { class: "src" }, q.u.title)),
        q.g.q ? h("div", { class: "group-q", html: q.g.q }) : null,
        q.g.passage ? h("button", { class: "btn ghost small passbtn", type: "button", onclick: () => openPassage(q.g) }, "📖 지문 보기") : null,
        images(s, q.g.img, q.g.imgLabels),
        h("div", { class: "item is-x" },
          q.it.label || q.it.q ? h("div", { class: "item-q" }, q.it.label ? h("span", { class: "label" }, q.it.label) : null, q.it.q ? h("span", { html: q.it.q }) : null) : null,
          images(s, q.it.img),
          h("div", { class: "answer" }, h("span", { class: "muted" }, "내 답 "), h("span", { html: mine })),
          h("div", { class: "answer" }, h("span", { class: "muted" }, "정답 "), h("span", { html: q.it.a })),
          q.it.explain || q.g.explain ? h("div", { class: "explain", html: "💡 " + (q.it.explain || q.g.explain) }) : null,
          stepsEl(q.it, true),
          whyRow(q.it),
          q.it.type === "input" ? h("button", { class: "btn ghost small", type: "button", onclick: (e) => { setState(q.it.id, "o"); q.ok = true; e.target.closest(".group").remove(); } }, "내 답도 맞아요") : null));
      typeset(card);
      app.append(card);
    });
  }

  function viewNotFound(app) {
    app.append(h("div", { class: "empty" }, "페이지를 찾을 수 없어요. ", h("a", { href: "#/" }, "홈으로")));
  }

  // ───────────────────────── 라우터
  let lastRoute = "";
  function render() {
    const app = $("#app");
    applyMarks();
    const route = location.hash.replace(/^#\/?/, "");
    const parts = route.split("/").filter(Boolean).map(decodeURIComponent);
    const y = route === lastRoute ? window.scrollY : 0;
    app.replaceChildren();
    document.body.classList.remove("embedded", "wide-note");
    if (window.STORY.applySettings) window.STORY.applySettings();
    // 화면 전체 필기: 문제·오답·시험·공부법 화면에서만, 화면마다 따로 저장
    //   떠 있는 ✏️ 는 문제 화면에서만(과목 첫 화면에선 시험범위를 가렸어요). 다른 화면은 위쪽 막대의 ✏️ 로 켜요.
    //   필기장(#/note)은 자기 종이가 따로 있어서 빼요.
    if (window.STORY.inkPage) window.STORY.inkPage.setKey(parts[0] === "note" ? null : route || "home",
      ["s", "wrong", "test", "guide", "eng"].includes(parts[0]) && parts[1] && !(parts[0] === "s" && !parts[2]));
    renderTop(["s", "wrong", "test", "guide", "note", "star", "hot", "cram", "book", "flash"].includes(parts[0]) ? parts[1] : null);
    if (parts[0] === "s" && parts[2]) viewUnit(app, parts[1], parts[2], parts[3]);
    else if (parts[0] === "s" && parts[1]) viewSubject(app, parts[1]);
    else if (parts[0] === "wrong") viewWrong(app, parts[1]);
    else if (parts[0] === "test" && parts[1]) viewTest(app, parts[1]);
    else if (parts[0] === "guide" && parts[1]) viewGuide(app, parts[1]);
    else if (parts[0] === "board" && window.STORY.viewBoard) window.STORY.viewBoard(app);
    else if (parts[0] === "shop" && window.STORY.viewShop) window.STORY.viewShop(app, parts[1]);
    else if (parts[0] === "note" && window.STORY.viewNotes) window.STORY.viewNotes(app, parts[1]);
    else if (parts[0] === "star") viewStar(app, parts[1]);
    else if (parts[0] === "hot") viewHot(app, parts[1], parts[2]);
    else if (parts[0] === "cram") viewCram(app, parts[1]);
    else if (parts[0] === "flash" && window.STORY.viewFlash) window.STORY.viewFlash(app, parts[1]);
    else if (parts[0] === "exam-days") viewExamDays(app);
    else if (parts[0] === "book" && parts[1] && subjects.some((x) => x.id === parts[1] && x.book)) viewEmbed(app, subjects.find((x) => x.id === parts[1]));
    else if (parts[0] === "py" && window.STORY.viewPy) window.STORY.viewPy(app);
    else if (parts[0] === "eng" && window.STORY.viewEnglish) window.STORY.viewEnglish(app, parts[1], parts[2]);
    else if (parts[0] === "search") viewSearch(app, parts.slice(1).join("/"));
    else viewHome(app);
    window.scrollTo(0, y);
    lastRoute = route;
  }

  // 다른 화면으로 가면(뒤로 가기 포함) 열려 있던 창은 닫아요 — 전에는 설정·지문 창이 다음 화면 위에 남았어요
  window.addEventListener("hashchange", () => { document.querySelectorAll("body > .modal:not(.ink-modal)").forEach((m) => m.remove()); render(); });
  // 어디서든 / 를 누르면 검색
  document.addEventListener("keydown", (e) => {
    if (e.key !== "/" || e.ctrlKey || e.metaKey || e.altKey) return;
    if (/INPUT|TEXTAREA|SELECT/.test(document.activeElement && document.activeElement.tagName)) return;
    e.preventDefault(); location.hash = "#/search";
  });
  document.addEventListener("DOMContentLoaded", () => {
    subjects.forEach(orderByParts);
    if (!exams.length) { exams.push(firstExamFromSubjects()); useExam(getExamPick()); }
    initSide();
    render();
    watchTopHeight();
    // 포인트가 바뀌면 위쪽 🪙 와 상점 화면을 새로 그림
    if (window.STORY.onPoints) window.STORY.onPoints(() => { renderTop(currentSid); if (/^#\/shop/.test(location.hash)) render(); });
  });

  // 다른 스크립트(js/sync.js 등)와 주고받는 통로
  Object.assign(window.STORY, {
    onChange: (f) => listeners.push(f),
    reload() { progress = load(KEY); times = load(TKEY); render(); },
    today, load, render,
  });
  // 테스트용
  window.STORY.pickExam = pickExam;
  window.STORY._check = { norm, same, evalNum, subjects, safeHtml, exams, inScope };
})();
