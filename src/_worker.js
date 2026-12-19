// API del tablón: GET/POST /api/codes sobre KV (binding CODES). Resto: estático.
const CODE_RE = /^[A-Za-z0-9]{6,12}$/;

function clean(s, max) {
  return String(s || "").replace(/[<>&"']/g, "").trim().slice(0, max);
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname !== "/api/codes") return env.ASSETS.fetch(request);

    if (request.method === "GET") {
      const raw = await env.CODES.get("codes");
      return Response.json({ codes: raw ? JSON.parse(raw) : [] },
        { headers: { "cache-control": "public, max-age=60" } });
    }
    if (request.method !== "POST") return new Response("method", { status: 405 });

    let body;
    try { body = await request.json(); } catch { return Response.json({ error: "json" }, { status: 400 }); }
    if (body.website) return Response.json({ ok: true }); // honeypot
    const code = clean(body.code, 12).toUpperCase();
    const name = clean(body.name, 40);
    if (!CODE_RE.test(code) || !name) return Response.json({ error: "invalid" }, { status: 400 });

    // Límite simple por IP: 3 envíos/hora
    const ip = request.headers.get("cf-connecting-ip") || "x";
    const rlKey = "rl:" + ip;
    const n = parseInt((await env.CODES.get(rlKey)) || "0", 10);
    if (n >= 3) return Response.json({ error: "rate" }, { status: 429 });
    await env.CODES.put(rlKey, String(n + 1), { expirationTtl: 3600 });

    const raw = await env.CODES.get("codes");
    const codes = raw ? JSON.parse(raw) : [];
    if (!codes.some(c => c.code === code)) {
      codes.unshift({ code, name, date: new Date().toISOString().slice(0, 10) });
      await env.CODES.put("codes", JSON.stringify(codes.slice(0, 200)));
    }
    return Response.json({ ok: true });
  }
};
