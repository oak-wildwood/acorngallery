// The studio's gatekeeper. tools/deploy.sh deploys it as the studio Worker, with the
// built studio (drafts included) as its static assets and run_worker_first on, so
// every request, for every file, passes through here first.
//
// The password is the Worker secret STUDIO_PASSWORD, which the owner sets once:
//   npx wrangler@<version in gallery.json> secret put STUDIO_PASSWORD --name <studio name>
// or in the dashboard (Workers & Pages > studio > Settings > Variables and Secrets).
// Visitors get a sign-in page; the right password sets a signed cookie that lasts
// SESSION_DAYS. Changing the password signs everyone out.
//
// Fails closed: with no secret, or one shorter than MIN_LENGTH, nothing is served.

const MIN_LENGTH = 12;
const SESSION_DAYS = 30;
const COOKIE = 'studio_session';
const LOGIN = '/__signin';
const LOGOUT = '/__signout';
const HEADERS = {
  'X-Acornjar': 'studio',            // lets tools/check_workers.py recognize this Worker
  'Cache-Control': 'private, no-store',
  'X-Robots-Tag': 'noindex, nofollow',
  'Referrer-Policy': 'no-referrer',
  'X-Content-Type-Options': 'nosniff',
  'Strict-Transport-Security': 'max-age=31536000',  // browsers stick to https after the first visit
};
const enc = new TextEncoder();

const esc = s => String(s).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));

// Styled like the studio and the gallery. Its fonts and icons are in PUBLIC below.
const MARK = '<svg viewBox="-56 -62 112 170" aria-hidden="true"><path d="M-44 8C-44 60-14 92 0 104 14 92 44 60 44 8Z" fill="var(--nut)"/><path d="M-52 0A52 44 0 0 1 52 0Z" fill="var(--cap)"/><rect x="-5" y="-60" width="10" height="20" rx="3" fill="var(--cap)"/></svg>';

function html(status, body, extra = {}) {
  return new Response(`<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#ece8dc" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#17120d" media="(prefers-color-scheme: dark)">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<title>Acorn Studio</title>
<style>
@font-face{font-family:"Bricolage Grotesque";font-weight:300 800;font-stretch:75% 100%;font-display:swap;src:url(/fonts/bricolage-grotesque.woff2) format("woff2")}
@font-face{font-family:"Hanken Grotesk";font-weight:400 600;font-display:swap;src:url(/fonts/hanken-grotesk.woff2) format("woff2")}
@font-face{font-family:"DM Mono";font-weight:400;font-display:swap;src:url(/fonts/dm-mono-400.woff2) format("woff2")}
:root{color-scheme:light;--wall:#ECE8DC;--panel:#F6F3EA;--ink:#231A12;--muted:#6A5F52;--line:#CFC8B6;--accent:#8F4A22;--cap:#6B4423;--nut:#D9A441;--bad:#A3341F}
@media (prefers-color-scheme:dark){:root{color-scheme:dark;--wall:#17120D;--panel:#211A13;--ink:#F0E8D6;--muted:#A89C8A;--line:#3A2F24;--accent:#E3B25A;--cap:#A8703A;--nut:#E3B25A;--bad:#EC8A6F}}
*{box-sizing:border-box}
body{margin:0;min-height:100vh;min-height:100dvh;display:grid;place-items:center;background:var(--wall);color:var(--ink);font:16px/1.5 "Hanken Grotesk","Helvetica Neue",Arial,sans-serif;padding:24px 16px}
main{width:100%;max-width:380px}
h1{font-family:"Bricolage Grotesque","Arial Narrow",Arial,sans-serif;font-weight:800;font-stretch:75%;font-size:clamp(3rem,16vw,4.2rem);line-height:.85;letter-spacing:-.035em;margin:0 0 14px}
h1 svg{height:.74em;width:auto;vertical-align:-.04em;margin-left:.06em}
.mono{font-family:"DM Mono",ui-monospace,Menlo,monospace;font-size:.74rem;letter-spacing:.06em;text-transform:uppercase;color:var(--muted)}
p{margin:0 0 22px;color:var(--muted)}
form{border-top:1.5px solid var(--ink);padding-top:22px}
label{display:block;margin-bottom:8px}
input[type=password]{width:100%;font:inherit;font-size:1.05rem;padding:12px 14px;border:1.5px solid var(--ink);border-radius:999px;background:var(--panel);color:var(--ink)}
input[type=password]:focus{outline:3px solid var(--accent);outline-offset:2px}
button{width:100%;margin-top:14px;font-family:inherit;font-weight:600;font-size:1rem;line-height:1;padding:14px;border:0;border-radius:999px;background:var(--ink);color:var(--wall);cursor:pointer}
button:hover{background:var(--accent)}
.err{color:var(--bad);margin:12px 0 0;font-size:.95rem}
</style></head><body><main>${body}</main></body></html>`,
    {status, headers: {...HEADERS, 'Content-Type': 'text/html; charset=utf-8', ...extra}});
}

const signInPage = (next, error = '') => html(error ? 403 : 401, `
<h1>Acorn Studio${MARK}</h1>
<p>The gallery's back room. Drafts wait here until they're published.</p>
<form method="post" action="${LOGIN}">
  <input type="hidden" name="next" value="${esc(next)}">
  <input type="text" name="username" value="studio" autocomplete="username" hidden>
  <label for="pw" class="mono">Studio secret</label>
  <input id="pw" type="password" name="password" autocomplete="current-password" required autofocus>
  ${error ? `<p class="err" role="alert">${esc(error)}</p>` : ''}
  <button type="submit">Sign in</button>
</form>`);

// Compare without leaking, through timing, how much of a guess was right.
async function same(a, b) {
  const [x, y] = await Promise.all([a, b].map(s => crypto.subtle.digest('SHA-256', enc.encode(s))));
  return crypto.subtle.timingSafeEqual(x, y);
}

// A session is "<expiry ms>.<HMAC of it>", keyed by the password itself.
async function sign(value, password) {
  const key = await crypto.subtle.importKey('raw', enc.encode('acornjar-studio:' + password),
                                            {name: 'HMAC', hash: 'SHA-256'}, false, ['sign']);
  const mac = new Uint8Array(await crypto.subtle.sign('HMAC', key, enc.encode(value)));
  return btoa(String.fromCharCode(...mac)).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
}

async function signedIn(request, password) {
  const m = (request.headers.get('Cookie') || '').match(new RegExp(`(?:^|;\\s*)${COOKIE}=([0-9]+)\\.([A-Za-z0-9_-]+)`));
  if (!m || Number(m[1]) < Date.now()) return false;
  return same(m[2], await sign(m[1], password));
}

// Fonts and icons are public anyway (the gallery serves the same files), and the
// sign-in page needs them before there is a session. Nothing else is reachable without one.
const PUBLIC = /^\/(fonts\/[a-z0-9-]+\.woff2|favicon\.svg|favicon\.ico|apple-touch-icon\.png)$/;

// Only same-site paths, so the sign-in form can't be used to bounce visitors elsewhere.
const safeNext = n => (typeof n === 'string' && n.startsWith('/') && !n.startsWith('//') && !n.startsWith('/\\')) ? n : '/';

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.protocol === 'http:') {  // never send the password in the clear
      url.protocol = 'https:';
      return Response.redirect(url.toString(), 301);
    }
    if (PUBLIC.test(url.pathname) && request.method === 'GET') {
      return env.ASSETS.fetch(request);
    }

    const password = env.STUDIO_PASSWORD || '';
    if (password.length < MIN_LENGTH) {
      return html(503, `<h1>Acorn Studio${MARK}</h1><p>Locked. This private page isn't set up yet, so it shows nothing.</p>`);
    }

    if (url.pathname === LOGOUT) {
      return new Response(null, {status: 303, headers: {...HEADERS, Location: '/',
        'Set-Cookie': `${COOKIE}=; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Lax`}});
    }

    if (url.pathname === LOGIN && request.method === 'POST') {
      let form;
      try { form = await request.formData(); } catch (e) { form = new FormData(); }
      const next = safeNext(form.get('next'));
      const given = String(form.get('password') || '');
      if (!given || !(await same(given, password))) {
        await new Promise(r => setTimeout(r, 1000));  // slow down guessing
        return signInPage(next, "That secret didn't match.");
      }
      const expires = String(Date.now() + SESSION_DAYS * 864e5);
      return new Response(null, {status: 303, headers: {...HEADERS, Location: next,
        'Set-Cookie': `${COOKIE}=${expires}.${await sign(expires, password)}; Path=/; Max-Age=${SESSION_DAYS * 86400}; HttpOnly; Secure; SameSite=Lax`}});
    }

    if (!(await signedIn(request, password))) {
      return signInPage(url.pathname === LOGIN ? '/' : url.pathname + url.search);
    }

    const res = await env.ASSETS.fetch(request);
    const out = new Response(res.body, res);
    for (const [k, v] of Object.entries(HEADERS)) out.headers.set(k, v);
    return out;
  },
};
