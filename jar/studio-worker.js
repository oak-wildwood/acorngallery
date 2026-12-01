// The studio's gatekeeper. tools/deploy.sh deploys it as the studio Worker, with the
// built studio (drafts included) as its static assets and run_worker_first on, so
// every request, for every file, passes through here first.
//
// The password is the Worker secret STUDIO_PASSWORD, which the owner sets once:
//   npx wrangler@<version in jar.json> secret put STUDIO_PASSWORD --name <studio name>
// or in the dashboard (Workers & Pages > studio > Settings > Variables and Secrets).
// The browser asks for it with its own sign-in box (HTTP Basic auth: any username,
// that password) and remembers it until it's closed.
//
// Fails closed: with no secret, or one shorter than MIN_LENGTH, nothing is served.

const MIN_LENGTH = 12;
const REALM = 'Acorn studio';
const HEADERS = {
  'X-Acornjar': 'studio',            // lets tools/check_workers.py recognize this Worker
  'Cache-Control': 'private, no-store',
  'X-Robots-Tag': 'noindex, nofollow',
  'Referrer-Policy': 'no-referrer',
  'X-Content-Type-Options': 'nosniff',
};

const page = (status, title, text, extra = {}) => new Response(
  `<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">` +
  `<meta name="robots" content="noindex,nofollow"><title>${title}</title>` +
  `<style>:root{color-scheme:light dark}body{font:16px/1.5 system-ui,sans-serif;max-width:440px;margin:15vh auto;padding:0 16px;text-align:center}</style>` +
  `<h1>${title}</h1><p>${text}</p>`,
  {status, headers: {...HEADERS, 'Content-Type': 'text/html; charset=utf-8', ...extra}});

// Compare without leaking, through timing, how much of a guess was right.
async function samePassword(given, real) {
  const enc = new TextEncoder();
  const [a, b] = await Promise.all([given, real].map(s => crypto.subtle.digest('SHA-256', enc.encode(s))));
  return crypto.subtle.timingSafeEqual(a, b);
}

function givenPassword(request) {
  const auth = request.headers.get('Authorization') || '';
  if (!auth.startsWith('Basic ')) return '';
  try {
    const bytes = Uint8Array.from(atob(auth.slice(6).trim()), c => c.charCodeAt(0));
    const pair = new TextDecoder().decode(bytes);
    return pair.slice(pair.indexOf(':') + 1);
  } catch (e) {
    return '';
  }
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.protocol === 'http:') {  // never send the password in the clear
      url.protocol = 'https:';
      return Response.redirect(url.toString(), 301);
    }
    const real = env.STUDIO_PASSWORD || '';
    if (real.length < MIN_LENGTH) {
      return page(503, 'Studio locked', "This private page isn't set up yet, so it shows nothing.");
    }
    const given = givenPassword(request);
    if (!given || !(await samePassword(given, real))) {
      return page(401, 'Password needed', 'This page is private.',
                  {'WWW-Authenticate': `Basic realm="${REALM}", charset="UTF-8"`});
    }
    const res = await env.ASSETS.fetch(request);
    const out = new Response(res.body, res);
    for (const [k, v] of Object.entries(HEADERS)) out.headers.set(k, v);
    return out;
  },
};
