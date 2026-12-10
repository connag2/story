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
const esc = (t) => t.replace(/&(?!(?:[a-z]+|#\d+);)/g, "&amp;").replace(/<(?!\/?(?:b|i|u|sub|sup|br)\b)/g, "&lt;");
function line(t) {
  if (t.startsWith("✘")) {
    const m = t.match(/^✘\s*([^|]+?)\s*\|\s*(.+)$/);
    return m ? `✘ <b>${esc(m[1])}</b>: ${esc(m[2])}` : esc(t);
  }
  return esc(t);
}

const ids = process.argv.slice(2).length ? process.argv.slice(2)
  : fs.readdirSync(path.join(here, "explain")).filter((f) => f.endsWith(".txt")).map((f) => f.slice(0, -4));
for (const sid of ids) {
  const s = subjects.find((x) => x.id === sid);
  if (!s) throw new Error(`과목 ${sid} 이 없어요`);
  const byId = new Map();
  s.units.forEach((u) => u.groups.forEach((g) => g.items.forEach((it) => byId.set(it.id.slice(sid.length + 1), it))));
  const src = fs.readFileSync(path.join(here, "explain", `${sid}.txt`), "utf8").split("\n");
  const out = {};
  let cur = null;
  for (const raw of src) {
    const t = raw.trim();
    if (!t || t.startsWith("#")) continue;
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
