// Cloudflare Workers 입구 — 대시보드에서 만든 Worker "story" 가 이 파일로 돌아가요 (wrangler.toml)
//   /api/* → functions/api/[name].js (Pages 와 같은 코드 · 서버 코드는 Vercel 과 같은 api/*.js)
//   나머지 → dist/ 의 정적 파일 (ASSETS, 요금·한도 없음)
import { onRequest } from "./functions/api/[name].js";

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const m = url.pathname.match(/^\/api\/([\w-]+)\/?$/);
    if (m) return onRequest({ request, env, params: { name: m[1] }, waitUntil: (p) => ctx.waitUntil(p) });
    return env.ASSETS.fetch(request);
  },
};
