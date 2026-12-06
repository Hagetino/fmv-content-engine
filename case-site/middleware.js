// Password gate for the case-study site (Vercel Routing Middleware, runs before any file is served).
// Password: "case study Lukas" (case and extra spaces ignored). On success sets a 30-day HttpOnly cookie.
export const config = { matcher: "/((?!_vercel/).*)" };

const PASSWORD = "case study lukas";
const COOKIE = "fmv_case";
const TOKEN = "c7e1a94f3b2d4e8f9a06d5b1e2f37c48";

const next = () => new Response(null, { headers: { "x-middleware-next": "1" } });
const norm = (s) => String(s || "").trim().toLowerCase().replace(/\s+/g, " ");

function gate(error, nextPath) {
  const html = `<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>Case study · Lukas Hager</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500&family=Space+Mono:wght@700&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box}body{margin:0;min-height:100vh;display:grid;place-items:center;background:#000;color:#000;font:16px/1.6 Inter,Arial,sans-serif;
background-image:repeating-conic-gradient(from 200deg at 85% 15%,transparent 0 3.2deg,rgba(255,255,255,.45) 3.2deg 3.35deg)}
.box{background:#fff;width:min(460px,calc(100vw - 32px));padding:36px 32px;border:1px solid #000}
h1{font:700 26px/1.15 "Space Mono",monospace;text-transform:uppercase;margin:0 0 10px}
p{margin:0 0 22px;color:#8f8f8f}p b{color:#000;font-weight:500}
input{width:100%;font:16px Inter,Arial,sans-serif;padding:13px 14px;border:1px solid #000;border-radius:0;outline:none}
input:focus{box-shadow:inset 0 0 0 1px #731fc5;border-color:#731fc5}
button{margin-top:12px;width:100%;background:#000;color:#fff;border:0;font:700 14px "Space Mono",monospace;text-transform:uppercase;padding:14px;cursor:pointer}
button:hover{background:#731fc5}.err{color:#c0392b;font-size:14px;margin:10px 0 0}
</style></head><body><form class="box" method="POST" action="/__unlock">
<h1>Platform Associate case</h1><p>Lukas Hager <b>for First Momentum Ventures</b>. Confidential, please enter the password.</p>
<input type="password" name="password" placeholder="Password" autofocus autocomplete="current-password">
<input type="hidden" name="next" value="${String(nextPath).replace(/"/g, "")}">
<button type="submit">Open the case</button>${error ? '<p class="err">That password is not right.</p>' : ""}
</form></body></html>`;
  return new Response(html, { status: error ? 401 : 200, headers: { "content-type": "text/html; charset=utf-8", "cache-control": "no-store", "x-robots-tag": "noindex" } });
}

export default async function middleware(request) {
  const url = new URL(request.url);
  const cookies = request.headers.get("cookie") || "";
  if (cookies.split(/;\s*/).includes(`${COOKIE}=${TOKEN}`)) return next();

  if (url.pathname === "/__unlock" && request.method === "POST") {
    const form = await request.formData();
    const dest = String(form.get("next") || "/");
    const safe = dest.startsWith("/") && !dest.startsWith("//") ? dest : "/";
    if (norm(form.get("password")) === PASSWORD) {
      console.log("unlock", JSON.stringify({ at: new Date().toISOString(), country: request.headers.get("x-vercel-ip-country"), city: request.headers.get("x-vercel-ip-city"), ua: request.headers.get("user-agent") }));
      return new Response(null, { status: 303, headers: {
        location: safe,
        "set-cookie": `${COOKIE}=${TOKEN}; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=2592000`,
      } });
    }
    return gate(true, safe);
  }
  return gate(false, url.pathname + url.search);
}
