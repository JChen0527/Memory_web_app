// 後端入口。網頁檔案由平台直接送出（安全標頭在 scripts/build.mjs），只有 /api/* 會進到這裡
const HEAD = { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'private, no-store', 'X-Content-Type-Options': 'nosniff', 'Referrer-Policy': 'no-referrer', 'Content-Security-Policy': "default-src 'none'; frame-ancestors 'none'" };
const json = (o, status = 200) => new Response(JSON.stringify(o), { status, headers: HEAD });
export default {
  async fetch(req) {
    const { pathname } = new URL(req.url);
    if (pathname === '/api/health' && req.method === 'GET') return json({ ok: true });
    return json({ error: 'not_found' }, 404);
  }
};
