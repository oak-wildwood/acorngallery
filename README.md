# acornjar

A jar of small, single-page web apps ("acorns"), each one published at its own
plain URL on Cloudflare's free tier.

**See the jar:** <!-- TODO: link the jar's home page once its URL is settled --> _home page link coming soon_

## What this is, and where it came from

Most acorns start life as a [Claude](https://claude.ai) artifact: a one-file
HTML page built in a chat, like a checklist, a calculator or a little guide.
Artifacts are great inside claude.ai, but sharing one means sharing a claude.ai
link, and you don't control where it lives or what it looks like.

acornjar is the smallest setup that fixes that. Each acorn is one folder of
static files. One script turns a pasted artifact into a full page that can be
installed as an app, and another deploys it as its own Cloudflare Worker at
`https://<name>.<your-subdomain>.workers.dev/`. There's no build step, no
framework, no server code and no per-page project setup.

It runs on Cloudflare Workers static assets, and requests for static assets are
free, so a jar of personal tools costs nothing to host.

The first acorn is **Identity Lockdown Quest** (`site/lockdown-quest/`), a
storybook-style checklist for locking down your identity after someone opens
credit in your name.

## How it works

```
site/<name>/            one folder per acorn
  index.html            the page
  manifest.webmanifest  lets phones and browsers install it as an app
  icon.svg              generated letter icon
shared/                 copied into every acorn at deploy time
  _headers              noindex, no-referrer, nosniff, permissions policy
  robots.txt            asks crawlers to stay out
  404.html              plain "nothing here" page
tools/
  add_acorn.py          artifact HTML -> site/<name>/, plus a privacy report
  deploy.sh             deploys one acorn as its own Worker
```

Every acorn gets its own subdomain, so each one's browser storage (saved
checkmarks and so on) stays separate from the others.

## Make your own jar

You'll need git, Python 3, Node.js (for `npx`) and a free
[Cloudflare account](https://dash.cloudflare.com/sign-up).

1. **Clone it** and remove the example acorn, or keep it to try a deploy:

   ```bash
   git clone https://github.com/oak-wildwood/acornjar.git my-jar
   cd my-jar
   git rm -r site/lockdown-quest && git commit -m "Start my own jar"
   ```

2. **Pick your workers.dev subdomain.** In the Cloudflare dashboard, open
   **Workers & Pages**. The first time, it asks you to choose a subdomain; your
   acorns will live at `<name>.<that-subdomain>.workers.dev`. Popular names are
   taken, so have a second choice ready.

3. **Log in to Wrangler**, Cloudflare's CLI. This opens a browser window, and
   no API token is needed:

   ```bash
   npx wrangler@4.159.0 login
   ```

4. **Save your page.** In Claude, open the artifact, copy its code, and save it
   as a file, for example `~/Downloads/tip-calc.html`. Any self-contained HTML
   page works, not only artifacts.

5. **Add it to the jar:**

   ```bash
   python3 tools/add_acorn.py ~/Downloads/tip-calc.html tip-calc --title "Tip Calculator"
   ```

   The name (`tip-calc`) becomes the subdomain, so use lowercase letters,
   digits and single dashes. Add `--color "#1d4ed8"` to change the icon color,
   or `--update` to replace an acorn you already added.

6. **Read the report it prints**, and fix anything it flags before going on
   (see [Before you publish](#before-you-publish)).

7. **Look at it locally:**

   ```bash
   python3 -m http.server --directory site/tip-calc
   ```

   Then open http://localhost:8000 at laptop and phone widths.

8. **Commit and deploy:**

   ```bash
   git add site && git commit -m "Add tip-calc acorn"
   ./tools/deploy.sh tip-calc
   ```

   Wrangler prints the live URL. The deploy script refuses to run with
   uncommitted changes, so the repo always matches what is live. Deploying a
   name that already exists on your Cloudflare account replaces that Worker,
   so pick names you haven't used for anything else.

To take an acorn down, delete its Worker in the dashboard (**Workers & Pages**,
pick the Worker, then **Settings**) or run
`npx wrangler@4.159.0 delete --name <name>`.

### Using Claude Code?

You can hand it the whole flow: "publish this artifact as an acorn", with this
README as the instructions. Have it stop and ask you before every deploy.

## Before you publish

**Anyone with the link can open an acorn.** The headers and robots.txt ask
search engines not to index anything, and nothing links the acorns together,
but that is not access control. For anything private, put
[Cloudflare Access](https://developers.cloudflare.com/cloudflare-one/applications/)
in front of that Worker, or don't publish it.

`add_acorn.py` helps you catch mistakes. Its report lists:

- email addresses and phone-like numbers in the page
- private terms you list yourself in `~/.config/acornjar/private-terms.txt`
  (one per line: family names, your street, your employer). The file lives
  outside the repo so it is never committed.
- scripts or styles loaded from hosts other than the usual CDNs
- claude.ai-only features (`window.claude`) that won't work off claude.ai
- storage keys that clash with another acorn

Data a page saves (localStorage) lives only in each visitor's browser. It does
not carry over from the claude.ai copy of the same artifact.

## Costs and limits

- Static asset requests on Workers are free. Check
  [Cloudflare's Workers pricing](https://developers.cloudflare.com/workers/platform/pricing/)
  for current limits.
- Install icons are SVG only. Most browsers accept that, but some may want PNG
  icons before they offer "Install app".
- Acorns use `workers.dev` addresses; there's no custom domain setup yet.

## License

MIT. See [LICENSE](LICENSE).
