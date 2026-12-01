<div align="center">

# 🌰 acornjar

**Tiny web apps, each with its own address, hosted for free.**

Turn a single-page [Claude](https://claude.ai) artifact into a real web app you
own, at its own URL, installable on your phone, in about a minute.

[![Hosted on Cloudflare Workers](https://img.shields.io/badge/hosted_on-Cloudflare_Workers-F38020?logo=cloudflare&logoColor=white)](https://developers.cloudflare.com/workers/static-assets/)
[![Hosting cost: $0](https://img.shields.io/badge/hosting-%240-2ea44f)](#-costs-and-limits)
[![No build step](https://img.shields.io/badge/build_step-none-6f42c1)](#-how-it-works)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

**🫙 [Visit the jar](https://home.acornjar.workers.dev)**

</div>

---

## 🌱 Where it came from

Most acorns start life as a Claude artifact: a one-file HTML page built in a
chat, like a checklist, a calculator or a little guide. Artifacts are great
inside claude.ai, but sharing one means sharing a claude.ai link, and you don't
control where it lives or what it looks like.

acornjar is the smallest setup that fixes that:

- 🌰 **One folder per acorn.** Plain static files, nothing to compile.
- 🔗 **One URL per acorn.** Each deploys as its own Cloudflare Worker at
  `https://<name>.<your-subdomain>.workers.dev/`.
- 📱 **Installable.** Every page gets a web app manifest and icon, so it can
  live on a home screen.
- 🛡️ **Privacy checks built in.** A pattern report plus an AI read-through
  catch personal details before anything goes live.
- 💸 **Free to host.** Requests for static assets on Workers cost nothing.

### 🫙 The home page

`site/home/` is the jar itself: a shelf with one acorn per page. Pick one and
it opens in a panel right there, or pops out into its own tab. It's a
hand-built page, and each new acorn is one line in its `ACORNS` list.

### 🗺️ The first acorn

**Identity Lockdown Quest** (`site/lockdown-quest/`) is a storybook-style
checklist for locking down your identity after someone opens credit in your
name.

## 🔧 How it works

```mermaid
flowchart LR
  A["Claude artifact<br/>(one HTML file)"] --> B["tools/add_acorn.py<br/>wrap + manifest + icon"]
  B --> C{"Privacy checks<br/>pattern report + AI read"}
  C -->|looks good| D["git commit"]
  D --> E["tools/deploy.sh<br/>one Worker per acorn"]
  E --> F["🌰 name.subdomain.workers.dev"]
```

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
  acorn-bar.html        floating "back to the jar" bar, added at deploy time
.claude/skills/publish-acorn/  Claude Code skill that runs the whole flow
AGENTS.md               rules for AI coding agents working in the repo
```

At deploy time, every acorn except the home page also gets the **acorn bar**
(`tools/acorn-bar.html`): a small floating pill that links back to the jar.
Visitors can drag it anywhere or close it for a week, and it hides itself
inside the home page's panel. It's added on the way out, so pages in `site/`
stay exactly as you saved them. Forking? Point its `HOME` constant at your own
home page. To see exactly what will go live, run
`./tools/deploy.sh <name> --build-only` and serve `dist/<name>/`.

Every acorn gets its own subdomain, so each one's browser storage (saved
checkmarks and so on) stays separate from the others.

## 🫙 Make your own jar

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
   or `--update` to replace an acorn you already added. Built a full page by
   hand, with its own manifest and icon? Copy its files into `site/<name>/`
   and run just the checks with `--report-only`.

6. **Read the report it prints**, and fix anything it flags before going on
   (see [Publishing](#-publishing)).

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

   Wrangler prints the live URL. 🎉 If you keep a home page like
   `site/home/`, add the new acorn to its `ACORNS` list and deploy `home` too. The deploy script refuses to run with
   uncommitted changes, so the repo always matches what is live.

> [!WARNING]
> Deploying a name that already exists on your Cloudflare account replaces
> that Worker. Pick names you haven't used for anything else.

To take an acorn down, delete its Worker in the dashboard (**Workers & Pages**,
pick the Worker, then **Settings**) or run
`npx wrangler@4.159.0 delete --name <name>`.

### 🤖 Using Claude Code?

The repo ships a [Claude Code skill](.claude/skills/publish-acorn/SKILL.md)
that runs this whole flow, safeguards included. Just say **"publish this as an
acorn"**. It loads automatically when Claude Code runs inside this repo. To use
it from any folder (handy when the artifact was built in another project), link
it into your personal skills:

```bash
mkdir -p ~/.claude/skills && ln -s "$PWD/.claude/skills/publish-acorn" ~/.claude/skills/publish-acorn
```

The skill stops and asks before every deploy. [AGENTS.md](AGENTS.md) holds the
rules any coding agent should follow in this repo.

## 🔒 Publishing

> [!IMPORTANT]
> **Anyone with the link can open an acorn.** The headers and robots.txt ask
> search engines not to index anything, but that is not access control. If
> your copy of this repo is public, `site/` lists every acorn, and a home page
> that links them makes them easy to find. For anything
> private, put
> [Cloudflare Access](https://developers.cloudflare.com/cloudflare-one/applications/)
> in front of that Worker, or don't publish it.

Artifacts are often made from real life: a budget with your actual numbers, a
checklist with your family's names, a tracker seeded with your account IDs.
It's easy to forget those are in there when you hit publish. So there are two
checks before anything goes live.

### 🔍 Pattern report

`add_acorn.py` prints a report every time it builds a page. It lists:

- email addresses and phone-like numbers in the page
- private terms you list yourself in `~/.config/acornjar/private-terms.txt`
  (one per line: family names, your street, your employer). The file lives
  outside the repo so it is never committed.
- scripts or styles loaded from hosts other than the usual CDNs
- claude.ai-only features (`window.claude`) that won't work off claude.ai
- storage keys that clash with another acorn

### 🧠 AI safeguards

Patterns can't tell a sample number from your real salary. So when you publish
with the Claude Code skill, Claude also reads the whole page, including
scripts, comments, hidden elements and seeded data, the way a stranger would,
and looks for:

| Looks for | Examples |
|---|---|
| 👤 Personal details | real names, addresses, employer, health, legal or family situations, routines |
| 💰 Financial details | income, tax figures, balances, account, routing, card or policy numbers (even partial) |
| 🔑 Account IDs and secrets | usernames, customer IDs, API keys, tokens, private links, local file paths |

It quotes each finding, suggests a fix (usually removing it or swapping in an
obviously fake example), and waits for your yes before it changes anything or
deploys. It's a second pair of eyes, not a guarantee, so give the page your own
read too.

Data a page saves (localStorage) lives only in each visitor's browser. It does
not carry over from the claude.ai copy of the same artifact.

## 💸 Costs and limits

- Static asset requests on Workers are free. Check
  [Cloudflare's Workers pricing](https://developers.cloudflare.com/workers/platform/pricing/)
  for current limits.
- Install icons are SVG only. Most browsers accept that, but some may want PNG
  icons before they offer "Install app".
- Acorns use `workers.dev` addresses; there's no custom domain setup yet.

## 📜 License

MIT. See [LICENSE](LICENSE). Fork it, fill your own jar. 🌰
