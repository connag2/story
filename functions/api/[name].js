// Cloudflare (Workers: worker.js 가 부름 · Pages Functions) — /api/이름 요청을 api/이름.js 의 GET/POST/PUT/DELETE 로 넘겨요.
//   서버 코드는 Vercel 과 똑같은 api/*.js 를 그대로 써요 (Vercel 은 그대로 두고 둘 다 돌아가요).
//   필요한 설정은 wrangler.toml · README 「Cloudflare Workers」를 보세요.
import * as auth from "../../api/auth.js";
import * as comments from "../../api/comments.js";
import * as emoticons from "../../api/emoticons.js";
import * as migrate from "../../api/migrate.js";
import * as points from "../../api/points.js";
import * as sync from "../../api/sync.js";
import * as tts from "../../api/tts.js";

let autoSecret = null;
async function loadSecret(kv) {
  const have = await kv.get("story:_auth-secret");
  if (have) return have;
  const s = [...crypto.getRandomValues(new Uint8Array(32))].map((b) => b.toString(16).padStart(2, "0")).join("");
  await kv.put("story:_auth-secret", s);
  return s;
}

const ROUTES = { auth, comments, emoticons, migrate, points, sync, tts };

// ── Cloudflare 가장자리 캐시: Vercel CDN 처럼, 로그인 없이 받는 공개 응답(댓글 목록 30초 · 이모티콘 목록 1분 · 그림 1년 ·
//   AI 음성 1년)을 기억해서 저장소 읽기·CPU·음성 요금을 아껴요. 기억 시간은 api/*.js 가 주는 헤더를 그대로 따라요.
function edgeTtl(res) {
  const v = res.headers.get("vercel-cdn-cache-control") || "";
  const c = res.headers.get("cache-control") || "";
  const m = v.match(/max-age=(\d+)/) || c.match(/s-maxage=(\d+)/);
  return res.ok && m ? Number(m[1]) : 0;
}
const cacheable = (req) => req.method === "GET" && !req.headers.has("authorization") && typeof caches !== "undefined" && caches.default;

export async function onRequest(context) {
  const { request } = context;
  if (cacheable(request)) {
    const hit = await caches.default.match(request);
    if (hit) {                                                   // 브라우저에는 원래 기억 규칙을 돌려줘요
      const out = new Response(hit.body, hit);
      out.headers.set("cache-control", hit.headers.get("x-browser-cache-control") || "no-store");
      out.headers.delete("x-browser-cache-control");
      out.headers.set("x-edge-cache", "HIT");
      return out;
    }
  }
  const res = await run(context);
  // 글쓰기·지우기 등이 성공하면 그 목록(쿼리 없는 GET)의 기억을 지워서 새 글이 바로 보이게
  if (request.method !== "GET" && res.ok && typeof caches !== "undefined" && caches.default) {
    const u = new URL(request.url);
    context.waitUntil(caches.default.delete(new Request(u.origin + u.pathname)));
  }
  const ttl = cacheable(request) ? edgeTtl(res) : 0;
  if (ttl) {
    const copy = new Response(res.clone().body, res);
    copy.headers.set("x-browser-cache-control", res.headers.get("cache-control") || "no-store");
    copy.headers.set("cache-control", `public, max-age=${ttl}`);   // 가장자리 캐시용 (브라우저에는 원래 헤더 그대로)
    copy.headers.delete("set-cookie");
    context.waitUntil(caches.default.put(request, copy));
  }
  return res;
}

async function run({ request, env, params }) {
  // 환경 변수(대시보드 Settings → Variables and Secrets)를 process.env 로 — api/*.js 가 process.env 를 읽어요
  globalThis.process = globalThis.process || { env: {} };
  process.env = process.env || {};
  for (const [k, v] of Object.entries(env)) if (typeof v === "string") process.env[k] = v;
  globalThis.__STORY_CF = true;
  globalThis.__STORY_KV = env.STORY_KV || null;
  // 로그인 토큰 서명용 비밀값: 따로 넣지 않았으면 처음 한 번 무작위로 만들어 KV 에 보관 (설정할 것 하나 줄이기)
  if (!process.env.AUTH_SECRET && env.STORY_KV && !(process.env.KV_REST_API_TOKEN || process.env.UPSTASH_REDIS_REST_TOKEN)) {
    process.env.AUTH_SECRET = autoSecret || (autoSecret = await loadSecret(env.STORY_KV));
  }
  // 공부 자료 파일은 같은 사이트의 정적 파일에서 읽어요 (api/tts.js)
  const origin = new URL(request.url).origin;
  globalThis.__STORY_ASSET = async (rel) => {
    const r = await env.ASSETS.fetch(new Request(origin + "/" + rel.split("/").map(encodeURIComponent).join("/")));
    if (!r.ok) throw new Error(`asset ${rel}: ${r.status}`);
    return r.text();
  };

  const mod = ROUTES[params.name];
  const fn = mod && mod[request.method];
  if (!fn) return new Response(JSON.stringify({ error: "없는 주소예요." }), { status: mod ? 405 : 404, headers: { "content-type": "application/json; charset=utf-8" } });
  return fn(request);
}
