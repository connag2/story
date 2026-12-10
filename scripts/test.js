// 간단한 자체 점검: node scripts/test.js
import assert from "node:assert/strict";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);

// ── 브라우저 흉내
const store = new Map();
globalThis.localStorage = {
  getItem: (k) => (store.has(k) ? store.get(k) : null), setItem: (k, v) => store.set(k, String(v)),
  removeItem: (k) => store.delete(k), get length() { return store.size; },
};
Object.defineProperty(globalThis.localStorage, "keys", { value: undefined });
globalThis.window = globalThis;
globalThis.addEventListener = () => {};
globalThis.document = { addEventListener() {}, getElementById() { return null; }, visibilityState: "visible" };
globalThis.setInterval = () => 0;
require("../js/app.js");
for (const f of ["reading", "reading-mock-2026-09", "reading-mock-2026-10", "reading-2", "reading-3", "reading-textbook", "math", "math-2", "math-review", "geometry", "physics", "ethics", "eastasia", "english", "english-2", "programming", "programming-2", "programming-3", "korean", "guides", "exam-scope",
  "solutions-math-1", "solutions-math-2", "solutions-math-3", "solutions-math-4", "solutions-reading", "solutions-programming", "solutions-korean", "explain-eastasia", "explain-reading", "explain-ethics", "explain-physics"]) require(`../data/${f}.js`);
require("../js/sync.js");
const { same, subjects } = STORY._check;
const { merge } = STORY._sync;

// 1) 모든 문제: 정답이 스스로를 맞다고 채점하는지
let n = 0;
for (const s of subjects) for (const u of s.units) for (const g of u.groups) for (const it of g.items) {
  n++;
  if (it.type === "input") for (const o of it.ok) assert.ok(same(o, o, it.any, it.math), `${it.id} ${o}`);
  if (it.type === "choice") assert.ok(it.choices.includes(it.ok[0]), `${it.id} 정답이 보기에 없음`);
}
// 1-1) 시험범위 (data/exam-scope.js): 공부방 과목과 이어지는지
assert.equal(STORY.examScope.subjects.length, 7);
assert.deepEqual(subjects.filter((s) => s.exam).map((s) => s.id).sort(), ["eastasia", "english", "ethics", "geometry", "math", "physics", "reading"]);
for (const e of STORY.examScope.subjects) assert.ok(e.count && e.range.length, `${e.name} 범위 비어 있음`);
// 1-2) 학기 · 시험 고르기: 2학기 1차(과목 데이터) · 2차(exam-scope.js), 1학기는 아직 비어 있음
{
  const { exams, inScope } = STORY._check;
  assert.deepEqual(exams.map((x) => x.id), ["2-1", "2-2"]);
  const math = subjects.find((s) => s.id === "math"), u9 = math.units.find((u) => u.id === "9"), u1 = math.units.find((u) => u.id === "1");
  assert.equal(STORY.examScope.id, "2-2");
  assert.ok(inScope(math, u9) && !inScope(math, u1), "2차: 미적분 9단원만 범위");
  STORY.pickExam({ term: 2, id: "2-1" });
  assert.equal(STORY.examScope.id, "2-1");
  assert.deepEqual(subjects.filter((s) => s.exam).map((s) => s.id).sort(), ["english", "math", "programming", "reading"]);
  assert.ok(inScope(math, u1) && inScope(math, u9), "1차: 과목 전체가 범위");
  STORY.pickExam({ term: 1 });
  assert.equal(STORY.examScope, null);
  assert.ok(!subjects.some((s) => s.exam) && !inScope(math, u1), "1학기: 아직 범위 없음");
  STORY.pickExam({ term: 2, id: "2-2" });
  localStorage.removeItem && localStorage.removeItem("story-exam-pick-v1");
}

// 2) 채점 규칙
const m = (a, b, any) => same(a, b, any, true);
assert.ok(m("0.25", "1/4") && m("루트6", "√6") && m("무한대", "∞") && m("a=9, b=3", "a=9,b=3"));
assert.ok(m("y=4x-3 또는 y=4x+1", "y=4x+1,y=4x-3", true) && !m("3x-5", "y=3x-5"));

// 3) 동기화 병합
const P = "story-progress-v1", T = "story-progress-t-v1", J = JSON.stringify;
const L = { [P]: { v: J({ a: "x", b: "o" }), t: 1 }, [T]: { v: J({ a: 100, b: 100 }), t: 1 } };
const R = { [P]: { v: J({ a: "o", c: "x" }), t: 1 }, [T]: { v: J({ a: 200, b: 300, c: 50 }), t: 1 } };
const out = merge(L, R);
assert.deepEqual(JSON.parse(out[P].v), { a: "o", c: "x" }, "문제별 최신 (b는 다른 기기에서 지움)");
// 영어 공부장 진행: 내부 t 비교 → 새 기기의 빈 기록(t:0)이 서버 기록을 덮지 않음
const sp = merge({ "sp:p:x": { v: J({ v: 1, t: 0, it: {} }), t: 999, fresh: true } }, { "sp:p:x": { v: J({ v: 1, t: 50, it: { k: 1 } }), t: 10 } });
assert.equal(JSON.parse(sp["sp:p:x"].v).t, 50);
// 처음 맞추는 단어장은 합집합
const w = merge({ "sp:words": { v: J(["a", "b"]), t: 9, fresh: true } }, { "sp:words": { v: J(["b", "c"]), t: 1 } });
assert.deepEqual(JSON.parse(w["sp:words"].v).sort(), ["a", "b", "c"]);
// 이미 맞춘 키는 최신 쪽
const lw = merge({ "sp:ui": { v: "new", t: 9 } }, { "sp:ui": { v: "old", t: 1 } });
assert.equal(lw["sp:ui"].v, "new");

for (const s of subjects) assert.ok(s.guide, `${s.id} 공부법 없음`);
// 단원 묶음(parts)이 있는 과목은 모든 단원이 정확히 한 번씩 들어 있어야 함
for (const s of subjects) if (s.parts) {
  const ids = s.parts.flatMap((p) => p.units.map((x) => x[0]));
  assert.deepEqual([...ids].sort(), s.units.map((u) => u.id).sort(), `${s.id} 묶음에 빠지거나 겹친 단원`);
}
for (const s of subjects) for (const u of s.units) assert.ok(u.concept, `${s.id}/${u.id} 개념 없음`);
// 풀이 과정: 해설이 없는 문제는 모두 풀이가 있어야 함 (수학은 전부)
assert.ok(!STORY._orphanSolutions, `없는 문제의 풀이: ${STORY._orphanSolutions}`);
assert.ok(!STORY._orphanExplains, `문제와 안 맞는 해설 (node scripts/gen-explains.mjs 다시 돌리기): ${STORY._orphanExplains}`);
for (const s of subjects) for (const u of s.units) for (const g of u.groups) for (const it of g.items) {
  if (s.id === "math" || !(it.explain || g.explain)) assert.ok(it.steps && it.steps.length, `${it.id} 풀이 과정 없음`);
  for (const t of it.steps || []) assert.ok((t.match(/\$/g) || []).length % 2 === 0, `${it.id} 수식 $ 짝이 안 맞음`);
}
console.log(`ok — 문제 ${n}개 · 모든 과목 공부법·단원 개념·풀이 과정, 채점·동기화 규칙 통과`);

// 📖 용어 사전 (js/glossary.js · data/glossary.js): 빈 뜻 · 겹친 이름 · 없는 함께 보기 · $ 짝 · KaTeX 오류
{
  require("../js/glossary.js");
  require("../data/glossary.js");
  const terms = STORY.terms();
  assert.ok(terms.length >= 100, "용어가 너무 적음");
  const names = new Map();
  for (const x of terms) for (const n of [x.t].concat(x.alias || [])) {
    assert.ok(!names.has(n), `용어 이름 겹침: ${n} (${names.get(n)} · ${x.t})`);
    names.set(n, x.t);
  }
  let katex = null;
  try { document.compatMode = "CSS1Compat"; katex = require("../vendor/katex/katex.min.js"); } catch (e) { /* 없으면 $ 짝만 */ }
  for (const x of terms) {
    assert.ok(x.easy && x.subj && x.subj.length, `${x.t} 뜻 · 과목 없음`);
    for (const n of x.see || []) assert.ok(terms.some((y) => y.t === n), `${x.t} 함께 보기 '${n}' 없음`);
    for (const k of ["easy", "f", "ex", "tip"]) {
      const v = x[k] || "";
      assert.ok((v.match(/\$/g) || []).length % 2 === 0, `${x.t}.${k} 수식 $ 짝이 안 맞음`);
      if (katex) for (const m of v.matchAll(/\$([^$]+)\$/g)) katex.renderToString(m[1], { throwOnError: true });
    }
  }
  console.log(`ok — 용어 사전 ${terms.length}개 (이름 겹침 없음 · 함께 보기 연결 · 수식 확인)`);
}
