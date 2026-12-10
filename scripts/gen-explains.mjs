// 정답 이유 · 오답 정리 만들기: node scripts/gen-explains.mjs [과목id ...]
//   scripts/explain/<과목id>.txt → data/explain-<과목id>.js (STORY.addExplains)
//
// 글 형식 (한 문제씩)
//   @단원id/묶음번호-문제번호        ← 문제 id (앱의 it.id 에서 과목id/ 를 뺀 것)
//   ✔ 정답인 이유                    ← 한 줄 이상
//   ✘ 오답 선지 | 왜 아닌지           ← 선지 이름은 굵게
//   그 밖의 줄은 그대로 한 줄씩
//   # 로 시작하는 줄 · 빈 줄은 무시
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";
const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.join(here, "..");
const require = createRequire(import.meta.url);

const store = new Map();
globalThis.localStorage = { getItem: (k) => (store.has(k) ? store.get(k) : null), setItem: (k, v) => store.set(k, String(v)), removeItem: (k) => store.delete(k), get length() { return store.size; } };
globalThis.window = globalThis;
globalThis.addEventListener = () => {};
globalThis.document = { addEventListener() {}, getElementById() { return null; }, visibilityState: "visible" };
globalThis.setInterval = () => 0;
require("../js/app.js");
for (const f of ["reading", "reading-mock-2026-09", "reading-mock-2026-10", "reading-2", "reading-3", "reading-textbook", "math", "math-2", "math-review", "geometry", "physics", "ethics", "eastasia", "english", "english-2", "programming", "programming-2", "programming-3", "korean"]) require(`../data/${f}.js`);
const { subjects } = STORY._check;

const plain = (x) => String(x || "").replace(/<[^>]+>/g, "").replace(/\s+/g, " ").trim();
const norm = (x) => plain(x).replace(/^[①-⑤]\s*/, "").replace(/\s*구조$/, "").replace(/[-·ㆍ・]/g, "·").replace(/\s+/g, " ").replace(/[.。]$/, "").trim();
const esc = (t) => t.replace(/&(?!(?:[a-z]+|#\d+);)/g, "&amp;").replace(/<(?!\/?(?:b|i|u|sub|sup|br)\b)/g, "&lt;");
function line(t) {
  // "✘ 선지 | 왜 아닌지" · "○ 선지 | 왜 맞는지('아닌 것' 문항)" → 기호 <b>선지</b>: 풀이
  if (t.startsWith("✘") || t.startsWith("○")) {
    const m = t.match(/^([✘○])\s*([^|]+?)\s*\|\s*(.+)$/);
    return m ? `${m[1]} <b>${esc(m[2].replace(/[.。]$/, ""))}</b>: ${esc(m[3])}` : esc(t);
  }
  return esc(t);
}

const ids = process.argv.slice(2).length ? process.argv.slice(2)
  : fs.readdirSync(path.join(here, "explain")).filter((f) => f.endsWith(".txt") && !f.endsWith(".glossary.txt")).map((f) => f.slice(0, -4));
for (const sid of ids) {
  const s = subjects.find((x) => x.id === sid);
  if (!s) throw new Error(`과목 ${sid} 이 없어요`);
  const byId = new Map();
  s.units.forEach((u) => u.groups.forEach((g) => g.items.forEach((it) => byId.set(it.id.slice(sid.length + 1), it))));
  const src = fs.readFileSync(path.join(here, "explain", `${sid}.txt`), "utf8").split("\n");
  const out = {};
  const auto = [];
  let same = false;
  let cur = null;
  for (const raw of src) {
    const t = raw.trim();
    if (!t || t.startsWith("#")) continue;
    if (t === "@@same") { same = true; continue; }
    if (t.startsWith("@@auto")) { auto.push(...t.slice(6).trim().split(/\s+/)); continue; }
    if (t.startsWith("@")) {
      cur = t.slice(1).trim();
      if (!byId.has(cur)) throw new Error(`${sid}: 없는 문제 ${cur}`);
      if (out[cur]) throw new Error(`${sid}: ${cur} 가 두 번 나와요`);
      out[cur] = [];
      continue;
    }
    if (!cur) throw new Error(`${sid}: @문제id 없이 시작한 줄: ${t}`);
    out[cur].push(line(t));
  }
  // @@auto 단원id … (또는 *) : 직접 쓴 해설이 없는 선다형 문항에, 오답 선지가 용어 사전(<과목>.glossary.txt)에 있으면
  //   ✔ 원래 해설 + ✘ 오답 선지: 사전 풀이 를 자동으로 붙여요.
  // @@same : 직접 쓴 해설이 없는 문항이 다른 단원의 문항과 질문 · 정답 · 선지가 똑같으면 그 해설을 그대로 써요(모아 풀기 단원용)
  if (same) {
    const key = (it) => [plain(it.q).replace(/^\[[^\]]*\]\s*/, ""), plain(it.a), (it.choices || []).map(plain).sort().join("|")].join("\u0001");
    const written = new Map();
    for (const k of Object.keys(out)) written.set(key(byId.get(k)), out[k]);
    let n = 0;
    for (const [k, it] of byId) {
      if (out[k]) continue;
      const hit = written.get(key(it));
      if (hit) { out[k] = hit; n++; }
    }
    console.log(`${sid}: 같은 문항 해설을 옮겨 쓴 문항 ${n}`);
  }
  if (auto.length) {
    const gpath = path.join(here, "explain", `${sid}.glossary.txt`);
    const gloss = new Map();
    for (const raw of fs.readFileSync(gpath, "utf8").split("\n")) {
      const t = raw.trim();
      if (!t || t.startsWith("#")) continue;
      const m = t.match(/^(.+?)\s*\|\s*(.+)$/);
      if (!m) throw new Error(`${sid} 사전 줄 형식: ${t}`);
      for (const k of m[1].split(" / ")) gloss.set(norm(k), m[2]);
    }
    const all = auto.includes("*");
    let n = 0;
    s.units.forEach((u) => u.groups.forEach((g) => g.items.forEach((it) => {
      const k = it.id.slice(sid.length + 1);
      if (out[k] || it.type !== "choice" || !(all || auto.includes(u.id))) return;
      const wrong = (it.choices || []).filter((c) => c !== it.ok[0] && c !== it.a);
      if (wrong.length < 2) return;
      // '~이 아닌 것은?' 같은 문항에서는 나머지 선지가 맞는 설명이라 ✘ 대신 ○ 로 표시해요
      const neg = /(아닌|않은|틀린|없는|먼|어긋나는) 것/.test(plain(it.q) + " " + plain(it.label));
      const lines = wrong.map((c) => [plain(c).replace(/^[①-⑤]\s*/, ""), gloss.get(norm(c))]).filter(([, d]) => d)
        .map(([c, d]) => neg ? `○ <b>${esc(c)}</b>: ${esc(d)}` : line(`✘ ${c} | ${d}`));
      if (!lines.length) return;
      // 원래 해설에서 '학습지 ②' 처럼 출처만 적힌 조각은 빼요
      const junk = /^(학습지|교과서|정답|p\.\s*\d)[^:=—]*$/;
      // 수식 속 '<' 가 태그로 오해받지 않게, 진짜 태그(<b> 등)만 지워요
      const untag = (x) => String(x || "").replace(/<\/?[a-zA-Z][^>]*>/g, "").replace(/\s+/g, " ").trim();
      const why = (untag(it.explain || g.explain || "") || (it.steps || []).map(untag).join(" / "))
        .split(" / ").map((x) => x.replace(/\s*—\s*학습지.*$/, "").trim()).filter((x) => x && !junk.test(x)).join(" / ");
      const ans = plain(it.a).replace(/^[①-⑤]\s*/, ""), ansDef = gloss.get(norm(it.a));
      const head = ansDef ? `✔ <b>${esc(ans)}</b>: ${esc(ansDef)}${why ? esc(` (${why})`) : ""}`
        : why ? esc(`✔ ${why}`) : `✔ 정답: ${esc(ans)}`;
      out[k] = [head, ...lines];
      n++;
    })));
    console.log(`${sid}: 사전으로 오답 풀이를 붙인 문항 ${n}`);
  }
  const map = {};
  for (const [k, lines] of Object.entries(out)) {
    if (!lines.length) throw new Error(`${sid}: ${k} 해설이 비어 있어요`);
    map[k] = [plain(byId.get(k).a).slice(0, 12), lines.join("<br>")];
  }
  const js = `// 정답 이유 · 오답 정리 — node scripts/gen-explains.mjs ${sid} 로 만들어요 (원본: scripts/explain/${sid}.txt)\n`
    + `STORY.addExplains(${JSON.stringify(sid)}, ${JSON.stringify(map, null, 0).replace(/\],"/g, '],\n"')});\n`;
  fs.writeFileSync(path.join(root, "data", `explain-${sid}.js`), js);
  console.log(`${sid}: 해설 ${Object.keys(map).length} / ${byId.size} 문항 → data/explain-${sid}.js`);
}
