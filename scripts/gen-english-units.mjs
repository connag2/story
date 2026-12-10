// 영어Ⅱ 공부방 단원 만들기 (2학기 2차): node scripts/gen-english-units.mjs > data/english-2.js
//  영어 공부장과 같은 자료(공부/packs/*.json — 비상 3·4과 본문, 10월 고2 학평 25 · 26)와
//  본문 해설(data/english-notes-*.js)의 요지 · 어법 메모로, 다른 과목과 같은 모양의 문제를 만들어요.
//  문제 종류: 요지 · 해석 고르기 · 어법 고르기(공부장 고르기 자리) · 어법 포인트 · 이어질 문장 · 빈칸 쓰기(서답형)
//  보기 순서는 화면에서 섞여요(shuffle). 같은 자료로 다시 돌리면 같은 결과가 나와요(문자열 시드).
import fs from "fs";
import path from "path";
import vm from "vm";
import { fileURLToPath } from "url";

const ROOT = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const pack = (id) => JSON.parse(fs.readFileSync(path.join(ROOT, "공부/packs", id + ".json"), "utf8"));
const P = { tb: pack("bisang-eng2-l3-4"), m26: pack("mock-2026-10-g2"), m25: pack("mock-2025-10-g2") };

// 본문 해설(요지 · 흐름 · 어법 팁)
const NOTES = {};
const ctx = { STORY: { addEnglishNotes: (pid, map) => { NOTES[pid] = Object.assign(NOTES[pid] || {}, map); } } };
vm.createContext(ctx);
for (const f of fs.readdirSync(path.join(ROOT, "data")).filter((x) => /^english-notes-.*\.js$/.test(x))) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "data", f), "utf8"), ctx);
}
const note = (p, u) => (NOTES[p.id] || {})[u.id] || null;

// ── 도우미
const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const CIRCN = "❶❷❸❹❺❻❼❽❾❿⓫⓬⓭⓮⓯⓰⓱⓲⓳⓴";
const filled = (l) => l.en.replace(/\{(\d+)\}/g, (_, k) => l.c[+k].o[l.c[+k].a]);
// k번째 고르기 자리만 ( A / B ) 로, 나머지는 정답으로 채움
const slotted = (l, k) => esc(l.en.replace(/\{(\d+)\}/g, (_, j) => (+j === k ? `\u0001${l.c[k].o.join(" / ")}\u0002` : l.c[+j].o[l.c[+j].a])))
  .replace("\u0001", "<b>( ").replace("\u0002", " )</b>");
function rng(seed) {
  let h = 2166136261;
  for (const ch of seed) { h ^= ch.charCodeAt(0); h = Math.imul(h, 16777619); }
  return () => { h += 0x6d2b79f5; let t = h; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
const pickN = (arr, n, seed) => { const r = rng(seed), a = arr.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a.slice(0, n); };
const body = (u) => u.lines.filter((l) => !l.en.startsWith("(요약문)"));
const STOP = new Set("because however although through without between something themselves therefore whether another important different".split(" "));

let no = 0;
const lab = () => `(${++no})`;
const choice = (q, right, wrong, steps) => {
  const cs = [right, ...wrong];
  if (new Set(cs).size !== cs.length) throw new Error("보기 중복: " + q.slice(0, 60));
  return [lab(), q, right, right, { type: "choice", choices: cs, shuffle: true, steps }];
};

// ── 문제 만들기 (한 지문 = 한 묶음)
//   used: 이미 쓴 [줄, 종류] — 실전 모의에서 겹치지 않게
const used = new Set();
const key = (p, u, i, kind) => `${p.id}|${u.id}|${i}|${kind}`;
const take = (p, u, i, kind) => { const k = key(p, u, i, kind); if (used.has(k)) return false; used.add(k); return true; };
const ref = (u, i) => `${CIRCN[i]} 문장`;

// 요지 보기는 해설 요지의 첫 문장(짧으면 두 문장)
function short(g) {
  const ss = g.split(/(?<=[요다]\.)\s+/);
  return ss[0].length < 30 && ss[1] ? ss[0] + " " + ss[1] : ss[0];
}
function qGist(p, u, pool, label) {
  const n = note(p, u);
  if (!n || !n.gist || !take(p, u, -1, "gist")) return null;
  const others = [...new Set(pool.filter((x) => x !== u).map((x) => note(p, x)).filter((x) => x && x.gist && x.gist !== n.gist).map((x) => short(x.gist)))];
  if (others.length < 4) return null;
  return choice(`${label}의 내용(요지)으로 가장 알맞은 것은?`, short(n.gist), pickN(others, 4, `gist|${p.id}|${u.id}`),
    ["요지: " + n.gist, ...(n.flow ? ["흐름: " + n.flow.map(esc).join(" → ")] : [])]);
}
function qTrans(p, u, i, pool) {
  const ls = body(u), l = ls[i];
  if (!take(p, u, i, "trans")) return null;
  const okLen = (x) => x !== l.ko && x.length >= Math.max(15, l.ko.length * 0.5);
  let others = [...new Set(ls.filter((x, j) => j !== i).map((x) => x.ko).filter(okLen))];
  if (others.length < 4) others = [...new Set(others.concat(pool.flatMap((x) => (x === u ? [] : body(x).map((y) => y.ko))).filter(okLen)))];
  return choice(`${ref(u, i)}의 해석으로 가장 알맞은 것은?<div class="box">${esc(filled(l))}</div>`, l.ko, pickN(others, 4, `tr|${p.id}|${u.id}|${i}`),
    [`${CIRCN[i]} ${esc(filled(l))}`, "해석: " + l.ko, ...(l.notes || []).slice(0, 2).map((x) => `${esc(x.t)} — ${esc(x.p)}`)]);
}
function qSlot(p, u, i, k) {
  const ls = body(u), l = ls[i], c = l.c[k];
  if (!take(p, u, i, "slot" + k)) return null;
  const right = c.o[c.a], wrong = c.o[1 - c.a];
  return [lab(), `${ref(u, i)}의 ( ) 안에서 <b>${esc(c.tag)}</b>에 맞는 것은?<div class="box">${slotted(l, k)}</div>`, right, right,
    { type: "choice", choices: c.o.slice(), shuffle: true, steps: [`정답: ${esc(right)} (✕ ${esc(wrong)})`, esc(c.why), "해석: " + l.ko] }];
}
function qPoint(p, u, i, allPoints) {
  const l = body(u)[i];
  if (!l.notes || !l.notes.length || !take(p, u, i, "point")) return null;
  const mine = new Set(l.notes.map((x) => x.t));
  const nt = l.notes[0];
  // 오답은 영어 낱말이 들어간 이름(those that · enough to …) 가운데 그 낱말이 이 문장에 없는 것만 — 문장에 실제로 있는 구문이 오답이 되지 않게
  const low = filled(l).toLowerCase();
  const safe = (t) => { const ws = t.toLowerCase().match(/[a-z]{2,}/g) || []; return ws.length && ws.every((w) => !low.includes(w)); };
  const wrong = pickN([...new Set(allPoints.filter((t) => !mine.has(t) && safe(t)))], 4, `pt|${p.id}|${u.id}|${i}`);
  if (wrong.length < 4) return null;
  return choice(`${ref(u, i)}에 쓰인 어법 · 구문으로 가장 알맞은 것은?<div class="box">${esc(filled(l))}</div>`, nt.t, wrong,
    l.notes.map((x) => `${esc(x.t)}: ${esc(x.p)} — ${esc(x.b)}`).concat(["해석: " + l.ko]));
}
function qNext(p, u, i) {
  const ls = body(u);
  if (ls.length < 6 || i + 1 >= ls.length || !take(p, u, i, "next")) return null;
  const right = esc(filled(ls[i + 1]));
  const cand = ls.filter((x, j) => j !== i && j !== i + 1 && filled(x).split(" ").length >= 6).map((x) => esc(filled(x)));
  if (cand.length < 4 || filled(ls[i + 1]).split(" ").length < 4) return null;
  const wrong = pickN(cand, 4, `nx|${p.id}|${u.id}|${i}`);
  return choice(`글의 흐름으로 보아, 다음 문장 바로 뒤에 이어질 문장으로 가장 알맞은 것은?<div class="box">${esc(filled(ls[i]))}</div>`, right, wrong,
    [`${CIRCN[i]} → ${CIRCN[i + 1]}`, "앞 문장 해석: " + ls[i].ko, "이어지는 문장 해석: " + ls[i + 1].ko, "지시어(this · they · such)와 연결어(However · For example · As a result)를 단서로 찾기"]);
}
function qBlank(p, u, i) {
  const l = body(u)[i], t = filled(l);
  const ws = (t.match(/[A-Za-z]{7,}/g) || []).filter((w) => !STOP.has(w.toLowerCase()) && w[0] === w[0].toLowerCase());
  if (!ws.length || !take(p, u, i, "blank")) return null;
  const w = ws.reduce((a, b) => (b.length > a.length ? b : a));
  const q = esc(t).replace(new RegExp(`(?<![A-Za-z])${w}(?![A-Za-z])`), `<b>${w[0]}${"_".repeat(Math.max(4, w.length - 1))}</b>`);
  return [lab(), `${ref(u, i)}의 빈칸에 알맞은 낱말을 쓰시오. (첫 글자 힌트 · 뜻은 해석 참고)<div class="box">${q}</div><div class="muted small">해석: ${esc(l.ko)}</div>`, w, [w],
    { type: "input", steps: [`정답: ${w}`, `${CIRCN[i]} ${esc(t)}`] }];
}

// 밑줄 친 다섯 곳 가운데 어법상 틀린 것 (실전 모의에서 다른 자리가 모자랄 때만 — 학교 시험 어법 유형)
function qWrongPick(p, u, seed) {
  const ls = body(u);
  const slots = [];
  ls.forEach((l, i) => (l.c || []).forEach((c, k) => { if (c.o.length === 2) slots.push([i, k]); }));
  const byLine = new Map();
  for (const [i, k] of pickN(slots, slots.length, `wg|${seed}|${p.id}|${u.id}`)) if (!byLine.has(i)) byLine.set(i, k);
  const picks = [...byLine].slice(0, 5).sort((a, b) => a[0] - b[0]);
  if (picks.length < 5 || !take(p, u, -1, "wrong")) return null;
  const bad = Math.floor(rng(`wgb|${seed}|${p.id}|${u.id}`)() * 5);
  const frag = (i, k, wrong) => {
    const l = ls[i], c = l.c[k], w = wrong ? c.o[1 - c.a] : c.o[c.a];
    const ws = l.en.replace(/\{(\d+)\}/g, (_, j) => (+j === k ? `\u0001${w}\u0002` : l.c[+j].o[l.c[+j].a])).split(" ");
    const at = ws.findIndex((x) => x.includes("\u0001")), end = ws.findIndex((x) => x.includes("\u0002"));
    const a = Math.max(0, at - 5), b = Math.min(ws.length, end + 6);
    const t = (a > 0 ? "… " : "") + ws.slice(a, b).join(" ") + (b < ws.length ? " …" : "");
    return `${CIRCN[i]} ` + esc(t).replace("\u0001", "<u><b>").replace("\u0002", "</b></u>");
  };
  const cs = picks.map(([i, k], j) => frag(i, k, j === bad));
  const [bi, bk] = picks[bad], bc = ls[bi].c[bk];
  const steps = [`✔ 틀린 곳: ${CIRCN[bi]} <b>${esc(bc.o[1 - bc.a])}</b> → <b>${esc(bc.o[bc.a])}</b> (${esc(bc.tag)}) — ${esc(bc.why)}`]
    .concat(picks.filter((x, j) => j !== bad).map(([i, k]) => { const c = ls[i].c[k]; return `○ ${CIRCN[i]} <b>${esc(c.o[c.a])}</b> 맞음 (${esc(c.tag)}) — ${esc(c.why)}`; }))
    .concat([`해석 ${CIRCN[bi]}: ${ls[bi].ko}`]);
  return choice(`다음 중 밑줄 친 부분의 쓰임이 어법상 <b>틀린</b> 것은? (❶❷…는 지문 안 문장 번호)`, cs[bad], cs.filter((x, j) => j !== bad), steps);
}

// 지문 → 묶음(group)
function passageHtml(u) {
  return body(u).map((l, i) => `<span class="sn">${CIRCN[i]}</span> ${esc(filled(l))}`).join(" ")
    + (u.lines.some((l) => l.en.startsWith("(요약문)")) ? `<p class="muted small">${u.lines.filter((l) => l.en.startsWith("(요약문)")).map((l) => esc(filled(l))).join("<br>")}</p>` : "");
}
const allPointsOf = (p) => [...new Set(p.units.flatMap((u) => u.lines.flatMap((l) => (l.notes || []).map((x) => x.t))))];
function group(p, u, pool, short, opts = {}) {
  no = 0;
  const ls = body(u), n = note(p, u), items = [];
  const pts = allPointsOf(p);
  const g = qGist(p, u, pool, opts.gistLabel || "이 글");
  if (g) items.push(g);
  // 해석: 가장 긴 문장
  const longest = ls.map((l, i) => [filled(l).split(" ").length, i]).sort((a, b) => b[0] - a[0]).map((x) => x[1]);
  const tr = qTrans(p, u, longest[0], pool); if (tr) items.push(tr);
  // 어법 고르기: 공부장 고르기 자리, 지문마다 최대 opts.slots 개
  let ns = 0;
  ls.forEach((l, i) => (l.c || []).forEach((c, k) => { if (ns < (opts.slots || 3)) { const x = qSlot(p, u, i, k); if (x) { items.push(x); ns++; } } }));
  // 고르기 자리가 적으면 어법 포인트로 보충
  for (const i of longest) { if (ns >= 2) break; const x = qPoint(p, u, i, pts); if (x) { items.push(x); ns++; } }
  // 이어질 문장
  for (let i = 1; i < ls.length - 1; i++) { if (filled(ls[i]).split(" ").length < 6) continue; const nx = qNext(p, u, i); if (nx) { items.push(nx); break; } }
  // 빈칸 쓰기 (해석 · 어법에 안 쓴 문장)
  for (const i of longest.slice(1)) { const b = qBlank(p, u, i); if (b) { items.push(b); break; } }
  return {
    stars: opts.stars || 2, src: opts.src, ptitle: n && n.topic ? n.topic : (u.topic || u.title),
    q: `[${short}] 지문을 읽고 물음에 답하시오. <a href="#/eng/${p.id}/${encodeURIComponent(u.id)}">📖 끊어 읽기 · 해석</a>`,
    passage: passageHtml(u), items,
  };
}
function concept(p, us, head) {
  const rows = us.map((u) => {
    const n = note(p, u) || {};
    return `<tr><td><b>${esc(u.title)}</b>${u.topicKo ? `<br><small>${esc(u.topicKo)}</small>` : ""}</td><td>${esc(n.gist || "")}</td><td>${(n.tips || []).slice(0, 2).map(esc).join("<br>")}</td></tr>`;
  }).join("");
  return `<h3>${head}</h3><p>지문마다 <b>요지 → 해석 → 어법 고르기 → 이어질 문장 → 빈칸 쓰기</b> 순서예요. 문장 번호(❶❷…)는 지문 안 순서예요. 끊어 읽기 · 단어는 「📖 끊어 읽기 · 해석」, 서술형 워크시트는 영어 공부장 「실전」에서.</p>
<table class="ctable"><tr><th>지문</th><th>요지</th><th>시험 포인트</th></tr>${rows}</table>`;
}

const SRC_TB = "비상(홍민표) 영어Ⅱ 본문 · 공부방 자체 문제";
const SRC_M = (y) => `${y} 10월 고2 학평 지문 · 공부방 자체 문제`;
const units = [];
function unitOf(id, title, sub, p, ids, short, src, opts = {}) {
  const us = p.units.filter((u) => ids.includes(u.id));
  units.push({ id, title, sub, exam: "2-2", concept: concept(p, us, title),
    groups: us.map((u) => group(p, u, p.units, short(u), { src, ...opts })) });
}
const tbIds = (pre) => P.tb.units.filter((u) => u.id.startsWith(pre)).map((u) => u.id);
unitOf("E3", "Unit 3 Harmonize 본문 (교과서 p.72-99)", "3과 본문 ❶~❻ + 본문 외 — 요지 · 해석 · 어법 고르기 · 이어질 문장 · 빈칸", P.tb, tbIds("L3"), (u) => u.title, SRC_TB, { slots: 4, gistLabel: "이 부분" });
unitOf("E4", "Unit 4 Criticize 본문 (교과서 p.100-127)", "4과 본문 ❶~❼ — 요지 · 해석 · 어법 고르기 · 이어질 문장 · 빈칸", P.tb, tbIds("L4"), (u) => u.title, SRC_TB, { slots: 4, gistLabel: "이 부분" });
const mIds = (p, a, b) => p.units.filter((u) => +u.id >= a && +u.id <= b).map((u) => u.id);
unitOf("M26a", "26년 10월 학평 18~24번", "목적 · 심경 · 주장 · 함축 · 요지 · 주제 · 제목 지문", P.m26, mIds(P.m26, 18, 24), (u) => `26년 10월 ${u.title}`, SRC_M(2026));
unitOf("M26b", "26년 10월 학평 29~35번", "어법 · 어휘 · 빈칸 · 무관한 문장 지문", P.m26, mIds(P.m26, 29, 35), (u) => `26년 10월 ${u.title}`, SRC_M(2026), { stars: 3 });
unitOf("M26c", "26년 10월 학평 36~42번", "글의 순서 · 문장 삽입 · 요약 · 장문 지문", P.m26, mIds(P.m26, 36, 42), (u) => `26년 10월 ${u.title}`, SRC_M(2026), { stars: 3 });
unitOf("M25a", "25년 10월 학평 29~34번", "어법 · 어휘 · 빈칸 지문", P.m25, mIds(P.m25, 29, 34), (u) => `25년 10월 ${u.title}`, SRC_M(2025), { stars: 3 });
unitOf("M25b", "25년 10월 학평 35~40번", "무관한 문장 · 글의 순서 · 문장 삽입 · 요약 지문", P.m25, mIds(P.m25, 35, 40), (u) => `25년 10월 ${u.title}`, SRC_M(2025), { stars: 3 });

// ── 📝 실전 모의: 단원에서 안 쓴 자리 · 문장으로 선다형 22 + 서답형 2 (실제 시험 문항 수)
function mock(id, title, seed) {
  no = 0;
  const all = [P.tb, P.m26, P.m25].flatMap((p) => p.units.map((u) => [p, u]));
  const order = pickN(all, all.length, seed);
  const qs = [];
  const want = { slot: 8, trans: 5, next: 4, point: 5 };
  const has = { slot: 0, trans: 0, next: 0, point: 0 };
  for (const [p, u] of order) {
    const ls = body(u);
    for (let i = 0; i < ls.length; i++) {
      const l = ls[i];
      if (has.slot < want.slot) for (let k = 0; k < (l.c || []).length; k++) { if (has.slot < want.slot && !used.has(key(p, u, i, "slot" + k))) { const x = qSlot(p, u, i, k); if (x) { x[1] = `[${p.short} ${u.title}] ` + x[1]; qs.push(x); has.slot++; break; } } }
    }
    const i = Math.floor(rng(`${seed}|${p.id}|${u.id}`)() * ls.length);
    if (has.trans < want.trans && !used.has(key(p, u, i, "trans"))) { const x = qTrans(p, u, i, p.units); if (x) { x[1] = `[${p.short} ${u.title}] ` + x[1]; qs.push(x); has.trans++; continue; } }
    if (has.point < want.point) { const x = qPoint(p, u, i, allPointsOf(p)); if (x) { x[1] = `[${p.short} ${u.title}] ` + x[1]; qs.push(x); has.point++; continue; } }
    if (has.next < want.next && i + 1 < ls.length) { const x = qNext(p, u, i); if (x) { x[1] = `[${p.short} ${u.title}] ` + x[1]; qs.push(x); has.next++; } }
  }
  // 자리가 모자라면(앞 모의고사들이 다 써서) 밑줄 어법 유형으로 채워요 — X1~X6 은 여기까지 오지 않아 그대로예요
  for (const [p, u] of order) { if (qs.length >= 22) break; const x = qWrongPick(p, u, seed); if (x) { x[1] = `[${p.short} ${u.title}] ` + x[1]; qs.push(x); } }
  const choiceQs = pickN(qs, 22, seed + "|22");
  const writes = [];
  for (const [p, u] of order) {
    if (writes.length >= 2) break;
    const ls = body(u);
    for (let i = ls.length - 1; i >= 0 && writes.length < 2; i--) { const b = qBlank(p, u, i); if (b) { b[1] = `[${p.short} ${u.title}] ` + b[1]; writes.push(b); break; } }
  }
  if (choiceQs.length < 22 || writes.length < 2) throw new Error(`${id}: 문항 부족 ${choiceQs.length}/${writes.length}`);
  // 번호 다시 매기기
  let n = 0;
  [...choiceQs, ...writes].forEach((x) => { x[0] = `(${++n})`; });
  units.push({ id, title, sub: "Unit 3 · 4 본문 + 10월 학평 25 · 26 섞어서 — 단원에서 안 나온 문장 · 자리로 만든 실제 시험 문항 수(선다형 22 · 서답형 2)", exam: "2-2",
    concept: `<h3>${title}</h3><ol class="steps-ol"><li>시간 재고 풀기: 선다형 22문항 + 서답형 2문항, 50분.</li><li>문제 앞 [자료 · 번호]가 어느 지문인지 알려 줘요. 막히면 「📖 끊어 읽기 · 해석」에서 그 지문을 다시 읽기.</li><li>틀린 문제는 오답노트로 → 같은 지문 단원(E3 · E4 · M25 · M26)을 한 번 더.</li></ol>`,
    groups: [{ stars: 3, src: "공부방 자체 문제 (교과서 · 10월 학평 지문)", q: "다음 물음에 답하시오. (선다형)", items: choiceQs },
      { stars: 3, src: "공부방 자체 문제 (교과서 · 10월 학평 지문)", q: "서답형 — 빈칸에 알맞은 낱말을 쓰시오.", items: writes }] });
}
mock("X1", "📝 영어 2차 실전 모의 (24문항)", "x1");
mock("X2", "📝 영어 2차 실전 모의 2 (24문항)", "x2");
mock("X3", "📝 영어 2차 실전 모의 3 (24문항)", "x3");
mock("X4", "📝 영어 2차 실전 모의 4 (24문항)", "x4");

// ── ✍️ 서답형 대비: 어법 고쳐 쓰기(공부장 고르기 자리를 틀린 쪽으로 채워 밑줄) + 배열 영작(해석 보고 덩어리 배열)
function qFix(p, u, i, k) {
  const ls = body(u), l = ls[i], c = l.c[k];
  if (used.has(key(p, u, i, "slot" + k)) || !take(p, u, i, "fix" + k)) return null;
  const right = c.o[c.a], wrong = c.o[1 - c.a];
  if (!right || !wrong || right.split(" ").length > 3 || wrong.split(" ").length > 3) return null;
  const t = esc(l.en.replace(/\{(\d+)\}/g, (_, j) => (+j === k ? "\u0001" : l.c[+j].o[l.c[+j].a]))).replace("\u0001", `<u>${esc(wrong)}</u>`);
  return [lab(), `[${p.short} ${u.title}] ${ref(u, i)}에서 밑줄 친 부분을 어법에 맞게 고쳐 쓰시오.<div class="box">${t}</div>`, right, [right],
    { type: "input", steps: [`정답: ${esc(wrong)} → <b>${esc(right)}</b> (${esc(c.tag)})`, esc(c.why), "해석: " + l.ko] }];
}
function qOrder(p, u, i) {
  const l = body(u)[i], t = filled(l);
  const ws = t.split(" ");
  if (ws.length < 9 || ws.length > 16 || /["“”()\[\]:;]/.test(t) || !take(p, u, i, "order")) return null;
  const r = rng(`ord|${p.id}|${u.id}|${i}`), chunks = [];
  for (let j = 0; j < ws.length;) { const n = Math.min(ws.length - j, 1 + Math.floor(r() * 3)); chunks.push(ws.slice(j, j + n).join(" ")); j += n; }
  if (chunks.length < 5) return null;
  if (/^[A-Z][a-z]/.test(chunks[0]) && !/^I\b/.test(chunks[0])) chunks[0] = chunks[0][0].toLowerCase() + chunks[0].slice(1);
  chunks[chunks.length - 1] = chunks[chunks.length - 1].replace(/[.!?]$/, "");
  let mix = pickN(chunks, chunks.length, `ordmix|${p.id}|${u.id}|${i}`);
  if (mix[0] === chunks[0]) mix = mix.slice(2).concat(mix.slice(0, 2));   // 첫 덩어리가 맨 앞에 오지 않게
  return [lab(), `[${p.short} ${u.title}] 우리말과 뜻이 같도록 주어진 말을 모두 한 번씩 써서 배열하시오.<div class="muted small">${esc(l.ko.replace(/^\((.*)\)$/, "$1"))}</div><div class="box">${mix.map(esc).join(" &nbsp;/&nbsp; ")}</div>`, t, [t, t.replace(/[.!?]$/, "")],
    { type: "input", steps: [`정답: ${esc(t)}`, ...(l.notes || []).slice(0, 2).map((x) => `${esc(x.t)} — ${esc(x.p)}`), "주어 → 동사 → 목적어 · 보어 → 수식어 순서로 뼈대부터 세우기"] }];
}
{
  no = 0;
  const all = [P.tb, P.m26, P.m25].flatMap((p) => p.units.map((u) => [p, u]));
  const order = pickN(all, all.length, "w1");
  const fix = [], ord = [];
  for (const [p, u] of order) {
    const ls = body(u);
    let got = false;
    for (let i = 0; i < ls.length && !got && fix.length < 15; i++) for (let k = 0; k < (ls[i].c || []).length && !got; k++) { const x = qFix(p, u, i, k); if (x) { fix.push(x); got = true; } }
    for (let i = ls.length - 1; i >= 0 && ord.length < 15; i--) { const x = qOrder(p, u, i); if (x) { ord.push(x); break; } }
  }
  let n = 0;
  [...fix, ...ord].forEach((x) => { x[0] = `(${++n})`; });
  units.push({ id: "W1", title: "✍️ 서답형 대비 — 어법 고쳐 쓰기 · 배열 영작 (" + (fix.length + ord.length) + "문항)", sub: "Unit 3 · 4 본문 + 10월 학평 25 · 26 — 서답형 2문제(10점) 대비: 틀린 어법을 고쳐 쓰고, 해석을 보고 문장을 배열해요", exam: "2-2",
    concept: `<h3>서답형 대비</h3><ol class="steps-ol"><li><b>어법 고쳐 쓰기</b>: 밑줄 친 말만 고쳐 써요. 수 일치(주어 찾기) · 능동/수동 · 관계사(뒤가 완전/불완전) · 준동사(to부정사/동명사/분사) · 형용사/부사 순서로 확인해요.</li><li><b>배열 영작</b>: 해석에서 주어와 동사를 먼저 찾고, 목적어 · 보어 → 수식어(전치사구 · 관계절) 순서로 붙여요. 덩어리는 모두 한 번씩 써요.</li><li>채점은 띄어쓰기 · 대소문자 · 마침표를 보지 않아요. 맞게 썼는데 틀렸다고 나오면 「내 답도 맞아요」를 눌러요.</li></ol>`,
    groups: [{ stars: 3, src: "공부방 자체 문제 (교과서 · 10월 학평 지문)", q: "어법상 틀린 부분 고쳐 쓰기", items: fix },
      { stars: 3, src: "공부방 자체 문제 (교과서 · 10월 학평 지문)", q: "배열 영작", items: ord }] });
}

// ── ✍️ 서답형 대비 2: W1 에서 안 쓴 문장 · 자리로 어법 고쳐 쓰기 + 배열 영작 + 첫 글자 힌트 낱말 쓰기
{
  no = 0;
  const all = [P.tb, P.m26, P.m25].flatMap((p) => p.units.map((u) => [p, u]));
  const order = pickN(all, all.length, "w2");
  const fix = [], ord = [], blank = [];
  for (const [p, u] of order) {
    const ls = body(u);
    let got = false;
    for (let i = ls.length - 1; i >= 0 && !got && fix.length < 10; i--) for (let k = 0; k < (ls[i].c || []).length && !got; k++) { const x = qFix(p, u, i, k); if (x) { fix.push(x); got = true; } }
    for (let i = 0; i < ls.length && ord.length < 10; i++) { const x = qOrder(p, u, i); if (x) { ord.push(x); break; } }
    for (let i = Math.floor(ls.length / 2); i < ls.length && blank.length < 8; i++) { const x = qBlank(p, u, i); if (x) { x[1] = `[${p.short} ${u.title}] ` + x[1]; blank.push(x); break; } }
  }
  let n = 0;
  [...fix, ...ord, ...blank].forEach((x) => { x[0] = `(${++n})`; });
  units.push({ id: "W2", title: "✍️ 서답형 대비 2 — 어법 · 배열 · 낱말 쓰기 (" + (fix.length + ord.length + blank.length) + "문항)", sub: "Unit 3 · 4 본문 + 10월 학평 25 · 26 — 서답형 대비 1에서 안 나온 문장으로: 어법 고쳐 쓰기 · 배열 영작 · 첫 글자 힌트 낱말 쓰기", exam: "2-2",
    concept: `<h3>서답형 대비 2</h3><ol class="steps-ol"><li><b>어법 고쳐 쓰기</b>: 밑줄 친 말의 역할(주어의 동사 · 수식 · 목적어)을 먼저 정하고 고쳐요. 수 일치 · 능동/수동 · 관계사 · 준동사 · 형용사/부사.</li><li><b>배열 영작</b>: 주어 + 동사 뼈대 → 목적어 · 보어 → 전치사구 · 관계절. 덩어리는 모두 한 번씩.</li><li><b>낱말 쓰기</b>: 첫 글자와 해석을 보고 본문 낱말을 철자까지 정확히. 품사 · 시제 · 수(-s)도 문장에 맞게.</li><li>채점은 띄어쓰기 · 대소문자 · 마침표를 보지 않아요. 맞게 썼는데 틀렸다고 나오면 「내 답도 맞아요」를 눌러요.</li></ol>`,
    groups: [{ stars: 3, src: "공부방 자체 문제 (교과서 · 10월 학평 지문)", q: "어법상 틀린 부분 고쳐 쓰기", items: fix },
      { stars: 3, src: "공부방 자체 문제 (교과서 · 10월 학평 지문)", q: "배열 영작", items: ord },
      { stars: 2, src: "공부방 자체 문제 (교과서 · 10월 학평 지문)", q: "첫 글자 힌트 — 본문 낱말 쓰기", items: blank }] });
}

// 실전 모의 5 — 앞 단원들이 안 쓴 문장 · 자리로 (기존 단원이 바뀌지 않게 맨 끝에서 뽑아요)
mock("X5", "📝 영어 2차 실전 모의 5 (24문항)", "x5");
mock("X6", "📝 영어 2차 실전 모의 6 (24문항)", "x6");
mock("X7", "📝 영어 2차 실전 모의 7 (24문항)", "x7");

const total = units.reduce((a, u) => a + u.groups.reduce((b, g) => b + g.items.length, 0), 0);
process.stderr.write(units.map((u) => `${u.id} ${u.groups.reduce((b, g) => b + g.items.length, 0)}`).join(" · ") + ` → ${total}문항\n`);
process.stdout.write(`// 영어Ⅱ 2학기 2차 — 공부방 단원 (다른 과목과 같은 문제 화면)
// 이 파일은 scripts/gen-english-units.mjs 가 만들어요:  node scripts/gen-english-units.mjs > data/english-2.js
// 자료: 공부/packs (영어 공부장과 같은 본문 · 해석), data/english-notes-*.js (요지 · 어법 메모). 문제는 공부방이 만든 것.
STORY.addUnits("english", ${JSON.stringify(units).replace(/\},\{"id"/g, '},\n{"id"')});
`);
