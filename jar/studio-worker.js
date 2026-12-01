// The studio's gatekeeper. tools/deploy.sh deploys it as the studio Worker, with the
// built studio (drafts included) as its static assets and run_worker_first on, so
// every request, for every file, passes through here first.
//
// The password is the Worker secret STUDIO_PASSWORD, which the owner sets once:
//   npx wrangler@<version in jar.json> secret put STUDIO_PASSWORD --name <studio name>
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

function html(status, body, extra = {}) {
  return new Response(`<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>Acorn studio</title>
<style>
:root{color-scheme:light dark;--bg:light-dark(#f4f1e8,#14180f);--card:light-dark(#fffdf7,#1d2317);--ink:light-dark(#2a1d12,#ece6d6);--soft:light-dark(#6b5a48,#b2a993);--rule:light-dark(#ddd5c2,#323b29);--btn:light-dark(#5f7f2f,#6f9440);--bad:light-dark(#a3341f,#ec8a6f)}
*{box-sizing:border-box}
body{margin:0;min-height:100vh;display:grid;place-items:center;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;padding:16px}
main{width:100%;max-width:360px;background:var(--card);border:1px solid var(--rule);border-radius:16px;padding:28px 24px}
h1{font:600 26px/1.2 "Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif;margin:0 0 4px}
p{color:var(--soft);margin:0 0 20px}
label{display:block;font-size:14px;font-weight:600;margin-bottom:6px}
input[type=password]{width:100%;font:inherit;padding:10px 12px;border:1px solid var(--rule);border-radius:10px;background:var(--bg);color:var(--ink)}
input[type=password]:focus{outline:2px solid var(--btn);outline-offset:1px}
button{width:100%;margin-top:16px;font:600 16px/1 system-ui,sans-serif;padding:12px;border:0;border-radius:10px;background:var(--btn);color:#fff;cursor:pointer}
.err{color:var(--bad);font-size:14px;margin:10px 0 0}
</style></head><body><main>${body}</main></body></html>`,
    {status, headers: {...HEADERS, 'Content-Type': 'text/html; charset=utf-8', ...extra}});
}

const signInPage = (next, error = '') => html(error ? 403 : 401, `
<h1>Acorn studio</h1>
<p>This page is private.</p>
<form method="post" action="${LOGIN}">
  <input type="hidden" name="next" value="${esc(next)}">
  <input type="text" name="username" value="studio" autocomplete="username" hidden>
  <label for="pw">Studio secret</label>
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

// Only same-site paths, so the sign-in form can't be used to bounce visitors elsewhere.
const safeNext = n => (typeof n === 'string' && n.startsWith('/') && !n.startsWith('//') && !n.startsWith('/\\')) ? n : '/';

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.protocol === 'http:') {  // never send the password in the clear
      url.protocol = 'https:';
      return Response.redirect(url.toString(), 301);
    }
    const password = env.STUDIO_PASSWORD || '';
    if (password.length < MIN_LENGTH) {
      return html(503, `<h1>Studio locked</h1><p>This private page isn't set up yet, so it shows nothing.</p>`);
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
