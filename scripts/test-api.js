// 로그인 API 점검 (서버 없이 함수를 바로 호출, 메모리 저장소 사용): node scripts/test-api.js
//   실제 서버에 대고 돌리기: API_BASE=http://localhost:8788 node scripts/test-api.js
//     (Cloudflare 로컬: npx wrangler pages dev dist --binding ADMIN_NAMES=관리자 --binding OPENAI_API_KEY=fake)
import assert from "node:assert/strict";
import * as authM from "../api/auth.js";
import * as syncM from "../api/sync.js";
import * as commentsM from "../api/comments.js";
import * as emoticonsM from "../api/emoticons.js";
import * as pointsM from "../api/points.js";
import * as ttsM from "../api/tts.js";

const BASE = process.env.API_BASE;
// BASE 가 있으면 함수 대신 그 서버의 /api/이름 으로 보내요
const via = (name, fn) => (!BASE ? fn : async (req) => fetch(`${BASE}/api/${name}${new URL(req.url).search}`, {
  method: req.method, headers: req.headers, body: ["GET", "HEAD"].includes(req.method) ? undefined : await req.text(),
}));
const auth = via("auth", authM.POST);
const pull = via("sync", syncM.GET), push = via("sync", syncM.PUT);
const cget = via("comments", commentsM.GET), cpost = via("comments", commentsM.POST);
const eget = via("emoticons", emoticonsM.GET), epost = via("emoticons", emoticonsM.POST);
const pget = via("points", pointsM.GET);
const tget = via("tts", ttsM.GET);
const { PREVIEW } = ttsM;

delete process.env.BLOB_READ_WRITE_TOKEN;
const call = async (fn, { body, token, method = "POST" } = {}) => {
  const r = await fn(new Request("http://x/api", {
    method, headers: { "content-type": "application/json", ...(token ? { authorization: "Bearer " + token } : {}) },
    body: method === "GET" ? undefined : JSON.stringify(body || {}),
  }));
  return { status: r.status, data: await r.json() };
};
const A = (body, token) => call(auth, { body, token });

// 회원가입 → 복구 코드 한 번 받음
let r = await A({ action: "signup", name: "테스트", password: "1234" });
assert.equal(r.status, 200);
assert.match(r.data.recovery, /^[A-Z2-9]{4}-[A-Z2-9]{4}-[A-Z2-9]{4}$/);
const code1 = r.data.recovery;
let t1 = r.data.token;
assert.equal((await A({ action: "signup", name: "테스트", password: "1234" })).status, 409, "같은 이름 중복 가입");
assert.equal((await A({ action: "signup", name: "x", password: "1234" })).status, 400, "이름 규칙");
assert.equal((await A({ action: "signup", name: "새사람", password: "12" })).status, 400, "짧은 비밀번호");

// 동기화
assert.equal((await call(push, { method: "PUT", token: t1, body: { keys: { a: { v: "1", t: 1 } } } })).status, 200);
assert.equal((await call(pull, { method: "GET", token: t1 })).data.keys.a.v, "1");
assert.equal((await call(push, { method: "PUT", token: t1, body: { keys: { a: { v: "1", t: 1 } } } })).data.same, true, "똑같으면 쓰지 않음");
assert.equal((await call(pull, { method: "GET" })).status, 401, "토큰 없음");

// 로그인 / 틀린 비밀번호
assert.equal((await A({ action: "login", name: "테스트", password: "1234" })).status, 200);
assert.equal((await A({ action: "login", name: "테스트", password: "nope" })).status, 401);
assert.equal((await A({ action: "me" }, t1)).data.name, "테스트");

// 복구 코드로 비밀번호 재설정 → 예전 토큰은 무효, 새 복구 코드 발급, 코드는 소문자·하이픈 없이도 됨
r = await A({ action: "reset", name: "테스트", recovery: code1.toLowerCase().replace(/-/g, ""), newPassword: "abcd" });
assert.equal(r.status, 200);
assert.notEqual(r.data.recovery, code1);
assert.equal((await call(pull, { method: "GET", token: t1 })).status, 401, "재설정 뒤 예전 토큰");
t1 = r.data.token;
assert.equal((await A({ action: "reset", name: "테스트", recovery: code1, newPassword: "zzzz" })).status, 401, "쓴 복구 코드 재사용");
assert.equal((await A({ action: "login", name: "테스트", password: "abcd" })).status, 200);

// 비밀번호 바꾸기
assert.equal((await A({ action: "change", password: "wrong", newPassword: "efgh" }, t1)).status, 401);
r = await A({ action: "change", password: "abcd", newPassword: "efgh" }, t1);
assert.equal(r.status, 200);
assert.equal((await A({ action: "me" }, t1)).status, 401, "바꾼 뒤 다른 기기 토큰");
let t2 = r.data.token;
assert.equal((await A({ action: "me" }, t2)).status, 200, "바꾼 기기는 그대로");

// 다른 기기 모두 로그아웃
const other = (await A({ action: "login", name: "테스트", password: "efgh" })).data.token;
r = await A({ action: "logoutAll" }, t2);
assert.equal((await A({ action: "me" }, other)).status, 401);
t2 = r.data.token;

// 복구 코드 새로 받기 (비밀번호 필요)
assert.equal((await A({ action: "recovery", password: "x" }, t2)).status, 401);
assert.match((await A({ action: "recovery", password: "efgh" }, t2)).data.recovery, /-/);

// 계정 삭제 → 기록도 지워짐
assert.equal((await A({ action: "delete", password: "efgh" }, t2)).status, 200);
assert.equal((await A({ action: "login", name: "테스트", password: "efgh" })).status, 404);
assert.equal((await A({ action: "signup", name: "테스트", password: "1234" })).status, 200, "지운 이름 다시 가입");

// ── 가벼운 비밀번호 방식(kdf 3): 서버 sha256 한 번 · 예전 방식(scrypt, v2)은 로그인하면 바뀜 · 서버 CPU 측정
if (!BASE) {
  const { pwKey, hashPassword, quickHash, writeJson, readJson, userId } = await import("../api/_lib.js");
  assert.equal((await A({ action: "signup", name: "가볍게", password: "pw12" })).status, 200);
  assert.equal((await readJson(`users/${userId("가볍게")}.json`)).kdf, 3, "새 계정은 kdf 3");
  const t0 = process.cpuUsage();
  for (let i = 0; i < 20; i++) assert.equal((await A({ action: "login", name: "가볍게", password: "pw12" })).status, 200);
  const ms = (Object.values(process.cpuUsage(t0)).reduce((a, b) => a + b) / 1000) / 20;
  assert.ok(ms < 3, `로그인 한 번 CPU ${ms.toFixed(2)}ms`);
  assert.equal((await A({ action: "login", name: "가볍게", password: "nope" })).status, 401);
  // 예전 scrypt 계정 · v2(pk) 계정 → 첫 로그인에서 kdf 3 으로
  const a1 = userId("예전계정"), a2 = userId("브이투");
  await writeJson(`users/${a1}.json`, { name: "예전계정", ...(await hashPassword("old1")), created: 1, fails: 0, tv: 0 });
  await writeJson(`users/${a2}.json`, { name: "브이투", ...quickHash(await pwKey("브이투", "old2")), kdf: 2, created: 1, fails: 0, tv: 0 });
  for (const [id, n, pw] of [[a1, "예전계정", "old1"], [a2, "브이투", "old2"]]) {
    assert.equal((await A({ action: "login", name: n, password: "틀림" })).status, 401);
    assert.equal((await A({ action: "login", name: n, password: pw })).status, 200);
    assert.equal((await readJson(`users/${id}.json`)).kdf, 3, `${n} → kdf 3`);
    assert.equal((await A({ action: "login", name: n, password: pw })).status, 200, "바뀐 뒤 로그인");
  }
  console.log(`ok — 가벼운 비밀번호 (로그인 서버 CPU ${ms.toFixed(2)}ms · 예전 계정 자동 전환)`);
}

// 연속 실패 잠금
for (let i = 0; i < 5; i++) await A({ action: "login", name: "테스트", password: "bad" });
assert.equal((await A({ action: "login", name: "테스트", password: "1234" })).status, 429);


// ── 댓글 게시판
process.env.ADMIN_NAMES = "관리자";
const tokA = (await A({ action: "signup", name: "글쓴이", password: "1234" })).data.token;
const tokB = (await A({ action: "signup", name: "다른사람", password: "1234" })).data.token;
const tokM = (await A({ action: "signup", name: "관리자", password: "1234" })).data.token;
const C = (body, token) => call(cpost, { body, token });
const list = async (key, token) => (await call(cget, { method: "GET", token })).data; // 전체
assert.equal((await C({ action: "add", key: "unit:math/2", kind: "tip", text: "공식은 손으로 써요" })).status, 401, "로그인 없이 글쓰기");
r = await C({ action: "add", key: "unit:math/2", kind: "tip", text: "공식은 손으로 <b>써요</b>" }, tokA);
assert.equal(r.status, 200);
const cid = r.data.item.id;
assert.equal(r.data.item.text, "공식은 손으로 <b>써요</b>", "글은 그대로 저장(화면에서는 글자로만 표시)");
assert.equal((await C({ action: "add", key: "unit:math/2", kind: "tip", text: "또 씀" }, tokA)).status, 429, "10초 도배 방지");
assert.equal((await C({ action: "add", key: "../etc", kind: "tip", text: "xx" }, tokB)).status, 400, "잘못된 위치");
assert.equal((await C({ action: "add", key: "general", kind: "nope", text: "xx" }, tokB)).status, 400, "잘못된 종류");
const byKey = (await call(cget, { method: "GET" })).data;
assert.equal(byKey.items.length, 1);
assert.equal((await C({ action: "like", id: cid }, tokB)).data.item.likes, 1);
assert.equal((await C({ action: "like", id: cid }, tokB)).data.item.likes, 0, "좋아요 취소");
assert.equal((await C({ action: "del", id: cid }, tokB)).status, 403, "남의 글 삭제");
assert.equal((await C({ action: "status", id: cid, status: "done" }, tokA)).status, 403, "관리자 아님");
assert.equal((await C({ action: "status", id: cid, status: "planned" }, tokM)).data.item.status, "planned");
assert.equal((await call(cget, { method: "GET", token: tokM })).data.admin, true);
assert.equal((await C({ action: "del", id: cid }, tokA)).status, 200, "내 글 삭제");
assert.equal((await call(cget, { method: "GET" })).data.items.length, 0);

// ── 대댓글 · 신고 · 가림 · 정지
const tokC = (await A({ action: "signup", name: "셋째", password: "1234" })).data.token;
const tokD = (await A({ action: "signup", name: "넷째", password: "1234" })).data.token;
const root = (await C({ action: "add", key: "general", kind: "opinion", text: "원글입니다" }, tokA)).data.item;
const rep = (await C({ action: "add", key: "general", kind: "bug", text: "답글입니다", parent: root.id }, tokB)).data.item;
assert.equal(rep.parent, root.id);
assert.equal(rep.kind, "opinion", "답글은 종류 없이 의견");
await new Promise((ok) => setTimeout(ok, 0));
// 원글 삭제 → 답글이 있으니 "삭제된 댓글"로 남음
assert.equal((await C({ action: "del", id: root.id }, tokA)).status, 200);
let all = (await call(cget, { method: "GET" })).data.items;
assert.ok(all.find((x) => x.id === root.id).deleted, "원글 소프트 삭제");
// 신고 3명 → 자동 가림, 글쓴이·관리자는 내용 보임, 남에게는 빈칸
for (const t of [tokA, tokC, tokD]) await C({ action: "report", id: rep.id }, t);
const seenByOther = (await call(cget, { method: "GET", token: tokC })).data.items.find((x) => x.id === rep.id);
assert.ok(seenByOther.hidden && seenByOther.text === "", "신고 3번 → 가림");
assert.equal((await call(cget, { method: "GET", token: tokM })).data.items.find((x) => x.id === rep.id).text, "답글입니다", "관리자는 보임");
assert.equal((await C({ action: "report", id: rep.id }, tokB)).status, 400, "내 글 신고 불가");
await C({ action: "hide", id: rep.id, hidden: false }, tokM);
assert.equal((await call(cget, { method: "GET", token: tokC })).data.items.find((x) => x.id === rep.id).hidden, false, "관리자가 풀기");
// 정지
assert.equal((await C({ action: "ban", id: rep.id }, tokA)).status, 403);
assert.equal((await C({ action: "ban", id: rep.id }, tokM)).data.bans[0].name, "다른사람");
assert.equal((await C({ action: "add", key: "general", kind: "opinion", text: "정지 중 글" }, tokB)).status, 403, "정지된 사람 글쓰기");
await C({ action: "unban", name: "다른사람" }, tokM);
// 답글 지우면 삭제된 원글 자리도 정리
assert.equal((await C({ action: "del", id: rep.id }, tokB)).status, 200);
all = (await call(cget, { method: "GET" })).data.items;
assert.ok(!all.find((x) => x.id === root.id), "남은 답글 없으면 원글 자리 정리");

// ── 포인트: 처음 맞힌 문제마다 1점, 다시 풀거나 지워도 그대로
const P = (t) => call(pget, { method: "GET", token: t });
const prog = (o) => ({ keys: { "story-progress-v1": { v: JSON.stringify(o), t: Date.now() } } });
await call(push, { method: "PUT", token: tokA, body: prog({ "math/1/0-0": "o", "math/1/0-1": "x", "math/1/0-2": "o", "../evil": "o" }) });
assert.equal((await P(tokA)).data.points, 2, "맞힌 2문제 = 2점 (틀린 것·이상한 id 제외)");
await call(push, { method: "PUT", token: tokA, body: prog({ "math/1/0-0": "o", "math/1/0-1": "o" }) });
assert.equal((await P(tokA)).data.points, 3, "새로 맞힌 1문제 추가, 빠진 것도 유지");
await call(push, { method: "PUT", token: tokA, body: prog({}) });
assert.equal((await P(tokA)).data.points, 3, "기록 지워도 포인트 유지");

// ── 이모티콘: 올리기 · 사기 · 판매 수익 · 댓글에 쓰기
const png = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==";
const E = (body, t) => call(epost, { body, token: t });
assert.equal((await E({ action: "create", name: "곰", price: 2, images: ["data:text/html;base64,AAAA"] }, tokB)).status, 400, "이미지 아닌 것");
r = await E({ action: "create", name: "곰돌이콘", desc: "귀여운 곰", price: 2, images: [png, png, png] }, tokB);
assert.equal(r.status, 200);
const pack = r.data.pack;
assert.ok(pack.owned && pack.mine, "만든 사람은 바로 가짐");
assert.equal((await call(eget, { method: "GET" })).data.packs.length, 1);
assert.equal((await call(eget, { method: "GET" })).data.packs[0].thumb, png);
assert.equal((await call(eget, { method: "GET", body: undefined })).status, 200);
const bad = await C({ action: "add", key: "general", kind: "opinion", text: `[[emo:${pack.id}:0]]` }, tokC);
assert.equal(bad.status, 403, "안 산 이모티콘 사용");
assert.equal((await E({ action: "buy", id: pack.id }, tokC)).status, 400, "포인트 부족(0점)");
r = await E({ action: "buy", id: pack.id }, tokA);
assert.equal(r.status, 200);
assert.equal(r.data.points.points, 1, "3 − 2 = 1");
assert.equal((await P(tokB)).data.points, 2, "판 사람 +2");
assert.equal((await E({ action: "buy", id: pack.id }, tokA)).status, 400, "중복 구매");
r = await C({ action: "add", key: "general", kind: "opinion", text: `[[emo:${pack.id}:1]]` }, tokA);
assert.equal(r.status, 200, "산 이모티콘만으로 댓글");
assert.equal((await call(eget, { method: "GET", token: tokA, body: undefined })).status, 200);
const detail = await call(async (rq) => eget(new Request(`http://x/api?id=${pack.id}`, { headers: rq.headers })), { method: "GET" });
assert.equal(detail.data.images.length, 3);
assert.equal((await E({ action: "delete", id: pack.id }, tokB)).status, 400, "팔린 묶음은 만든 사람이 못 지움");
for (const t of [tokA, tokC, tokD]) await E({ action: "report", id: pack.id }, t);
assert.equal((await call(eget, { method: "GET", token: tokC })).data.packs.length, 0, "신고 3번 → 상점에서 가림");
assert.equal((await call(eget, { method: "GET", token: tokA })).data.packs.length, 1, "이미 산 사람은 계속 보임");
// ── AI 성우: 키가 없으면 꺼짐, 있으면 공부 자료에 있는 글만 읽어 줌
const tts = async (q) => tget(new Request("http://x/api/tts" + q));
if (BASE) {
  // 서버에 OPENAI_API_KEY=fake 를 넣고 돌려요: 허락된 글은 OpenAI 까지 가서 502, 아닌 글은 403
  assert.equal((await tts("?v=coral&t=" + encodeURIComponent("Human geography is becoming unclear."))).status, 502, "허락된 글(목록 읽기)");
  assert.equal((await tts("?v=coral&t=" + encodeURIComponent("아무 글이나 읽어 줘"))).status, 403, "자료에 없는 글은 안 됨");
  console.log(`ok — ${BASE} 에서 API 전체 통과`);
  process.exit(0);
}
delete process.env.OPENAI_API_KEY;
let tr = await (await tts("")).json();
assert.equal(tr.enabled, false); assert.ok(tr.voices.length >= 4);
assert.equal((await tts("?v=coral&t=" + encodeURIComponent(PREVIEW[0]))).status, 503, "키 없으면 못 씀");
process.env.OPENAI_API_KEY = "test-key";
const realFetch = globalThis.fetch;
let sent = null;
globalThis.fetch = async (url, o) => { sent = JSON.parse(o.body); return new Response(new Uint8Array([1, 2, 3]), { status: 200 }); };
let ta = await tts("?v=coral&s=cute&t=" + encodeURIComponent("Human geography is becoming unclear."));
assert.equal(ta.status, 200); assert.equal(ta.headers.get("content-type"), "audio/mpeg");
assert.match(ta.headers.get("cache-control"), /s-maxage=31536000/);
assert.equal(sent.voice, "coral"); assert.match(sent.instructions, /cute/);
assert.equal((await tts("?v=coral&t=" + encodeURIComponent("인문 지리학은 모호해지고 있다."))).status, 200, "한국어 해석도 됨");
assert.equal((await tts("?v=coral&t=" + encodeURIComponent("아무 글이나 읽어 줘"))).status, 403, "자료에 없는 글은 안 됨");
assert.equal((await tts("?v=nobody&t=" + encodeURIComponent(PREVIEW[0]))).status, 400, "없는 성우");
globalThis.fetch = realFetch; delete process.env.OPENAI_API_KEY;
console.log("ok — AI 성우 (꺼짐/켜짐 · 허락된 글만 · CDN 기억)");
console.log("ok — 대댓글·신고·가림·정지 · 포인트 · 이모티콘 상점 통과");
console.log("ok — 댓글 게시판 (글쓰기·좋아요·삭제 권한·관리자 상태·도배 방지) 통과");
console.log("ok — 로그인 API (가입·로그인·복구·변경·전체 로그아웃·삭제·잠금) 통과");
