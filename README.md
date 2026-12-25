<div align="center">

# 🌰 The Acorn Gallery

**Keep the single-page apps you make with AI. Give each one its own web address.**

Turn an artifact you built in a chat (a checklist, a calculator, a little
guide) into a real web page you own, at its own URL, installable on your
phone, hosted free on Cloudflare. Fork it, give it your own name, and run your
own gallery.

[![Hosted on Cloudflare Workers](https://img.shields.io/badge/hosted_on-Cloudflare_Workers-F38020?logo=cloudflare&logoColor=white)](https://developers.cloudflare.com/workers/static-assets/)
[![Hosting cost: $0](https://img.shields.io/badge/hosting-%240-2ea44f)](#-what-it-costs)
[![Works with any coding agent](https://img.shields.io/badge/setup-any_coding_agent-6f42c1)](#-start-your-own-gallery)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

**🖼️ [Visit the live gallery](https://home.acorngallery.workers.dev)** ·
**🚀 [Start your own](#-start-your-own-gallery)**

<a href="https://home.acorngallery.workers.dev"><img src="docs/gallery.png" alt="The Acorn Gallery home page: a giant wordmark, a 'Now showing' poster for the newest work, and the collection below" width="820"></a>

</div>

---

## 🌱 What it is

You made something useful in a chat with an AI assistant. Maybe it's a packing
list, a budget calculator, or a step-by-step guide for a relative. It works
great, but it lives inside that conversation, and you don't decide where it
lives, what it looks like, or how long it sticks around.

This repo moves those pages out onto the open web, on your own terms:

- 🔗 **Its own address.** Each page gets a plain link like
  `https://packing-list.your-subdomain.workers.dev`, which you can text to anyone.
- 📱 **Works like an app.** It opens on any phone and can be added to the home
  screen.
- 🖼️ **One home for all of them.** A gallery home page hangs a poster for
  everything you've published.
- 🧪 **Drafts and a private studio.** New pages wait in a password-protected
  studio until you press **Publish**.
- 🛡️ **A privacy check first.** Before anything goes live, your agent reads the
  page for names, money details and account numbers you might not want public,
  and CI refuses pages that skipped the check.
- 💸 **Free to host.** Cloudflare serves pages like these at no cost.

Each published page is called an **acorn**. The gallery is where they're on
show. Right now it holds one: **Identity Lockdown Quest**, a storybook-style
checklist for locking down your identity after someone opens credit in your
name.

It's plain HTML, Python 3 and a shell script. There is no npm project and no
framework, and the only tool it downloads is Cloudflare's `wrangler` CLI,
through `npx`.

## 💸 What it costs

| What | Cost |
|---|---|
| Hosting on Cloudflare (`*.workers.dev` address) | Free |
| GitHub account (keeps your copy and runs deploys) | Free |
| A coding agent (optional; you can run the commands yourself) | Depends on the agent you use |
| Your own domain, like `mygallery.com` (optional; not set up for you) | Roughly $10–15 a year |

Cloudflare's free plan doesn't charge for serving static pages like acorns.
Check [their pricing](https://developers.cloudflare.com/workers/platform/pricing/)
for current limits.

## 🗺️ How it works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/architecture-dark.png">
  <img src="docs/architecture.png" alt="How an acorn gets onto the web. An AI-made page is wrapped and privacy-checked on your computer, then opened as a pull request. Merging to main starts a GitHub Actions deploy, which uses a secret Cloudflare API token to put each acorn and the home page on Cloudflare Workers. A password-protected studio holds drafts and publishes them back to main. This copy's blog, hosted on Vercel, links to the gallery." width="900">
</picture>

## 🚀 Start your own gallery

### Give it your own name

"The Acorn Gallery" is this copy's name, and its look is this copy's look.
Please give yours its own: a name, and ideally a theme that fits what you'll
keep in it. The name is one setting, `"name"` in [`gallery.json`](gallery.json); the
build puts it into the page title, the heading, the posters, the "back to the
gallery" button on every page and the install name. The look lives in
`gallery/` and is yours to restyle. The word *acorn* is just what the code
calls a published page, so you can keep it or not.

### What you need

- **A free [GitHub](https://github.com/signup) account.** Your copy lives
  here, and GitHub Actions deploys it.
- **A free [Cloudflare](https://dash.cloudflare.com/sign-up) account.** Your
  pages are hosted here.
- **A coding agent** such as Claude Code, Codex, Cursor, GitHub Copilot or
  Gemini CLI, or just a terminal. Nothing here depends on one agent: the rules
  every agent follows are in [`AGENTS.md`](AGENTS.md), and the steps are
  ordinary commands.
- **On your computer:** git, Python 3 and Node.js (for `npx wrangler`). Your
  agent can check these and help you install what's missing.

### The easy way: hand it to your agent

Open your coding agent in an empty folder and paste this:

```text
Help me set up my own copy of https://github.com/oak-wildwood/acorngallery,
a gallery that gives each single-page HTML app I make its own address on
Cloudflare Workers.

Read README.md and AGENTS.md first, and follow AGENTS.md's rules the whole
way, including asking me before every push and every deploy.

1. Help me pick my own name and theme for my gallery. Don't reuse "The Acorn
   Gallery" or its look. Ask me what I plan to keep in it and suggest a few
   ideas.
2. Make my copy: a new repository on my GitHub account created from this one
   (ask me whether it should be public or private), cloned to my computer.
3. Edit gallery.json: "name" and "short_name" for my gallery, "repo" for my new
   repository, and "subdomain" for my workers.dev subdomain. Ask me for the
   subdomain and tell me where to find it in the Cloudflare dashboard.
4. Remove the example acorn in site/, and adjust gallery/ to my theme if I
   want a different look. Keep the build placeholders such as {{NAME}} and
   {{ACORNS}}.
5. Walk me through the Cloudflare API token, the account ID, the GitHub
   "production" environment and the studio password, following the README.
   I'll paste secrets into the dashboards myself; never ask me for them in chat.
6. Do the first deploy, show me my gallery's address, then help me publish
   my first page as a draft.
```

### Or do it by hand

1. **Make your copy.** On GitHub, press **Use this template**, then **Create a
   new repository**. If you don't see that button, clone this repo and push
   it to a new empty repository of your own. A template copy starts with a
   clean history; a fork of a public repo has to stay public.
   *Public or private?* Either works. In a public repo anyone can read every
   page in `site/`, drafts included, so keep anything personal out of it.
2. **Pick your workers.dev subdomain.** In the Cloudflare dashboard, open
   **Workers & Pages**. The first time, it asks you to choose a subdomain.
   Your pages will live at `<page>.<your-subdomain>.workers.dev`.
3. **Edit [`gallery.json`](gallery.json).** Set `name`, `short_name`, `subdomain` and
   `repo` (details under [Settings](#settings-galleryjson)).
4. **Remove the example acorn**: `git rm -r site/lockdown-quest`.
5. **Connect GitHub to Cloudflare** so merges deploy (next section), or
   deploy from your own computer with `npx wrangler@4.169.1 login` and
   `./tools/deploy.sh --all`.
6. **Deploy.** Commit and merge to `main`, or run **Actions**, **Deploy**,
   **Run workflow** on `main`. Your gallery is at
   `https://home.<your-subdomain>.workers.dev`.
7. **Set the studio password** ([below](#-drafts-and-your-private-studio)) so
   your drafts have somewhere private to wait.

### Connect GitHub to Cloudflare

Merging to `main` deploys everything, through
[`.github/workflows/deploy.yml`](.github/workflows/deploy.yml). Until you add
these two secrets, it quietly skips the deploy.

1. **Make a Cloudflare API token** that can only deploy Workers. In the
   Cloudflare dashboard, open your profile icon, then **API Tokens**,
   **Create Token**, and **Create Custom Token**. Add two permissions:
   **Account / Workers Scripts / Edit** and **Account / Account Settings /
   Read**. Under **Account Resources**, pick your one account. Leave out zones.
   Create it and copy the token. It's shown only once. (If the first deploy
   says the token lacks a permission, add **User / User Details / Read**.)
2. **Find your account ID.** It's on the right side of the **Workers & Pages**
   overview page, under **Account ID**.
3. **Add both to a `production` environment on GitHub.** In your repo, open
   **Settings**, then **Environments**, then **production** (or **New
   environment** named `production` if it isn't there yet). Under
   **Deployment branches and tags**, choose **Selected branches and tags** and
   add `main`. Then, under **Environment secrets**, add
   `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID`. Keeping them in the
   environment, not in the repo's general secrets, means only `main` can
   read them, so a branch with an edited workflow can't.

Every merge to `main` redeploys every published acorn and then the home page
and the studio, so what's live always matches `main`, even after a failed run.
Before deploying, the workflow refuses an acorn name that's already taken by
some other Worker on your account, and warns about acorns you removed whose
Worker is still live (delete those in the dashboard). Pull requests only build
and check, with no secrets, so a stranger's pull request can never deploy
anything.

## 🌰 Publish a page

Give your agent the page (an HTML file, or the artifact itself in a chat that
can write files) and say:

> Publish this as an acorn.

The agent imports it as a draft with `tools/add_acorn.py`, runs the privacy
checks, shows you what it found and the address it will get, and opens a pull
request. Merging it puts the draft in your studio, where you press **Publish**.

The full recipe is [`docs/publishing.md`](docs/publishing.md), written for
any agent or for doing it by hand. Most coding agents read
[`AGENTS.md`](AGENTS.md) on their own, and it points them there; if yours
doesn't, tell it to read both files first.

Claude Code also gets the recipe as a skill,
[`publish-acorn`](.claude/skills/publish-acorn/SKILL.md). To use it from any
Claude Code chat, not only inside this folder, link it into your personal
skills (`~/.claude/skills`).

## 🧪 Drafts and your private studio

New acorns start as **drafts**. A draft doesn't get its own address and
doesn't show in the gallery. It shows only in your **studio**, a private page
at `https://studio.<your-subdomain>.workers.dev` that only you can open. There
you can preview each draft and press **Publish** when it's ready.

Publish opens a GitHub issue that's already filled in ("Publish tip-calc").
Pressing **Submit new issue** runs the `Publish acorn` workflow
([`.github/workflows/publish.yml`](.github/workflows/publish.yml)), which marks
the acorn published on `main` and starts a deploy. The issue gets a comment
with the live link and closes itself. Only the repo's owner and collaborators
with write access can publish this way; issues from anyone else are ignored. A
draft can only be published once it has passed the privacy check (see
[Before you publish](#-before-you-publish)). You can also run **Actions**,
**Publish acorn**, **Run workflow** with the acorn's name. Publishing this way
needs the deploy secrets from the section above.

**Set a password first.** The studio is a small Worker
(`gallery/studio-worker.js`) that asks for a password before it serves anything,
drafts included. The password is a secret on that Worker, so it never goes in
the repo, and nothing besides Cloudflare is needed. Until it's set, the studio
shows "Studio locked", and deploys leave drafts out of it. To set it, after the
first deploy:

1. In the Cloudflare dashboard, open **Workers & Pages**, then the `studio`
   Worker, then **Settings**, then **Variables and Secrets**.
2. **Add** a variable of type **Secret** named `STUDIO_PASSWORD`. Use at least
   12 characters; a shorter one keeps the studio locked. (Or run
   `npx wrangler@4.169.1 secret put STUDIO_PASSWORD --name studio`.)
3. Run **Actions**, **Deploy**, **Run workflow** on `main`, or merge anything,
   so the drafts go up.

The studio then shows a sign-in page with one field, **Studio secret**. The
right secret keeps that browser signed in for 30 days (**Sign out** is at the
bottom of the studio). It only works over HTTPS. Deploys keep the secret. To
change the password, edit the secret, which also signs everyone out; to lock
the studio again, delete it. The Worker answers nothing without it, even
before the next deploy. Each wrong guess takes a second, but there's no hard
limit on guesses, so pick a long password, such as a few random words.

Some details:

- In `site/<name>/acorn.json`, `"published": false` makes a draft. An acorn
  without the flag counts as published, so older copies keep working.
  `add_acorn.py --publish` skips the draft stage.
- Drafts are hidden from the website, **not from the repo**. If your repo is
  public, anyone can read drafts there, so the privacy check applies to them
  too.
- Drafts in the studio share one address (`studio.../<name>/`), so data they
  save in your browser while you preview is shared between them.
- To unpublish, set `"published": false` and merge. The gallery stops listing it,
  but its own address stays live until you delete that Worker in the
  dashboard. The deploy reminds you.
- `./tools/deploy.sh --all --build-only` builds the full studio into
  `dist/studio/` too, so you can look at drafts on your own computer with
  `python3 -m http.server --directory dist/studio`.
- Set `"studio"` in `gallery.json` to `""` to turn the studio off.

### Unlisted acorns

An **unlisted** acorn is live at its own address, but the gallery's home page
doesn't show it. Use it for a page you want to hand out by link without
hanging it on the wall. In the studio, press **Publish unlisted** on a draft, or
**Unlist** on a published acorn. The **Unlisted** tab holds them, and **List**
puts one back on the home page. Like Publish, each button opens a filled-in
GitHub issue ("Unlist tip-calc"), and submitting it runs
[`.github/workflows/listing.yml`](.github/workflows/listing.yml), which saves the
choice and deploys.

Unlisted isn't private. Anyone with the link can open the page, and if your
repo is public, its folder and the issue are there for anyone to read. For
something private, see [Before you publish](#-before-you-publish).

The setting is `"unlisted": true` in `site/<name>/acorn.json`. From a terminal,
use `python3 tools/listing.py unlist tip-calc` or
`python3 tools/listing.py list tip-calc`, then commit;
`add_acorn.py --unlisted` sets it on a new acorn. Unlisted acorns go through the
same privacy check as any other, and changing the setting doesn't clear the
stamp. An unlisted acorn can't be the featured one. If you unlist the featured
acorn, the newest listed one takes its place.

### Acorns as apps

Any acorn can be an **app** (a PWA) that people install and open offline. In the
studio, press **Make app** on a published acorn; **Remove app** makes it
a plain page again. Each opens a filled-in GitHub issue ("Turn on app for
tip-calc"), and submitting it runs
[`.github/workflows/app.yml`](.github/workflows/app.yml), which saves the choice
and deploys. To install one, open the acorn, then use **Install** in Chrome or
Edge, or **Share**, **Add to Home Screen** on an iPhone.

- The build draws the app's icons from `icon.svg` and adds a small offline worker
  (`gallery/acorn-sw.js`) at that acorn's own address. Online, visitors always
  get the current page; the saved copy is for when there's no connection, or a
  very slow one.
- On an iPhone, the installed app keeps its own data, apart from Safari's, so
  things saved in the browser don't carry over.
- Turning it off deletes the offline copy the next time each visitor opens the
  acorn online. What they saved in it stays. Turn it off and deploy before you
  delete an acorn's Worker, or installed copies keep opening offline.
- Unlisted acorns can be apps too. A draft can have the setting, but it starts
  working once the draft is published. The studio itself never keeps offline
  copies, since those would outlast signing out.

The setting is `"pwa": true` in `site/<name>/acorn.json`, and changing it doesn't
clear the privacy stamp. From a terminal, use `python3 tools/pwa.py on tip-calc`
or `python3 tools/pwa.py off tip-calc`, then commit.

### Choose the featured acorn

The home page's **Now showing** spot holds the newest acorn unless you pick
one. In the studio, choose an acorn under **Now showing on the home page**, add
a last day if you want one, and press **Save**. As with Publish, that opens a
filled-in GitHub issue ("Feature tip-calc until 2026-12-31"), and submitting it
runs [`.github/workflows/feature.yml`](.github/workflows/feature.yml), which
saves the choice in `site/featured.json` and deploys.

The acorn stays featured through its last day, by the visitor's own calendar.
The next day the newest acorn takes over, with no deploy needed. To go back
sooner, save **The newest acorn (automatic)**. From a terminal, use
`python3 tools/feature.py set tip-calc --until 2026-12-31` or
`python3 tools/feature.py clear`, then commit.

## 🔒 Before you publish

> [!IMPORTANT]
> **Anyone with the link can open an acorn.** Search engines are asked not to
> list them, but that isn't a lock. If your copy of this repo is public, its
> `site/` folder lists every acorn, and your gallery's home page links all but
> the [unlisted](#unlisted-acorns) ones.
> Anything private needs
> [Cloudflare Access](https://developers.cloudflare.com/cloudflare-one/applications/)
> in front of it, or shouldn't be published.

Pages made in a chat are often made from real life: a budget with your actual
numbers, a checklist with your family's names, a tracker seeded with your
account IDs. It's easy to forget those are in there. So there are two checks
before anything goes live.

### 🔍 Pattern report

`tools/add_acorn.py` prints a report every time it builds a page. It lists
email addresses and phone-like numbers, code that sends data out of the browser,
claude.ai-only features that won't work outside Claude, and storage that
clashes with another acorn.

### 🧠 AI safeguards read

Patterns can't tell a sample number from your real salary. So your agent also
reads the whole page the way a stranger would, including scripts, comments,
hidden parts and sample data, and looks for:

| Looks for | Examples |
|---|---|
| 👤 Personal details | real names, addresses, employer, health, legal or family situations, routines |
| 💰 Financial details | income, tax figures, balances, account, routing, card or policy numbers (even partial) |
| 🔑 Account IDs and secrets | usernames, customer IDs, API keys, tokens, private links, file paths |

It quotes each finding, suggests a fix (usually removing it or swapping in an
obviously fake example), and waits for your yes. It's a second pair of eyes,
not a guarantee, so give the page your own read too.

### 🔏 The check is enforced

Once the page is clean, `python3 tools/privacy.py stamp <name>` writes a
`"checked"` stamp into `acorn.json`: the date, and a fingerprint of every
file in the acorn's folder plus its blurb. Nothing goes public without a
current stamp:

- **Pull requests fail** for any changed acorn that has no stamp, has changed
  since it was stamped, or has a pattern flag nobody accepted. They run
  `main`'s copy of the checker, so a pull request can't loosen its own check,
  and they warn when one changes the checker or a workflow.
- **Deploys from `main` stop** if any published acorn fails the same check.
- **The studio** shows "Privacy checked" on each draft, and hides
  **Publish** until there is one.
- **The Publish workflow** checks again on `main` and refuses, with a comment
  on the issue saying why. Comments and logs name the kind of finding and the
  file, never the matched text, since anyone can read them.

Changing an acorn (including `add_acorn.py --update`) clears the stamp, so it
gets checked again. If a flag is meant to be public, such as a support email,
accept it explicitly: `privacy.py stamp <name> --accept "email address: help@example.com"`.
The stamp proves the check ran on these exact files; it can't judge a page on
its own. To make the pull request check a real gate, require the **check**
job in a branch protection rule for `main`.

### 🏠 Visitor data stays in the browser

Data a page saves (checkmarks, hours and so on) stays in each visitor's own
browser, and it doesn't carry over from the copy in your chat. Acorns have no
backend, shared storage, network calls, cookies or analytics. The same scan
flags pages that break this rule, and every published acorn is served with a
Content-Security-Policy that tells the browser to refuse outside connections
(Google Fonts is the one exception for every acorn; the owner can approve others
for a single acorn, such as the tide chart's calls to NOAA and the National Weather Service). No AI is involved in either. The rule and
a checklist you can do by hand are in
[docs/publishing.md](docs/publishing.md#the-browser-only-data-rule).

---

## 🔧 For developers

Everything below is what your agent does for you. It's here for anyone who
wants to run it by hand or change how the gallery works. It needs git, Python 3
and Node.js (for `npx`); there are no other dependencies and no build step
beyond filling in a few placeholders.

### Content and platform

The repo splits into two kinds of files:

- **Content is the acorns.** Each is one folder in `site/<name>/`. Publishing
  adds or updates a folder there and nothing else.
- **Platform is what serves them.** That's the gallery's home page, the floating
  acorn bar, the studio, shared headers, the tools and the config. Changing
  these is ordinary development, not publishing.

```
site/<name>/              CONTENT: one folder per acorn
  index.html              the page
  manifest.webmanifest    install info; its "name" is the title in the gallery
  icon.svg                generated letter icon
  acorn.json              {"blurb", "gathered", "published", "unlisted", "pwa", "checked"}; "published" false = draft, studio only
  preview.jpg             screenshot of its first screen, the gallery's thumbnail
site/featured.json        the home page's featured acorn and its last day (optional)
gallery/                  PLATFORM: the home page template, the acorn bar and the studio
  index.html              the gallery; its name and list of published acorns are filled in at build time
  acorn-bar.html          floating "back to the gallery" acorn added to every acorn
  acorn-app.html, acorn-sw.js  added to acorns that are apps: starts and runs the offline worker
  acorn-sw-off.js         removes the offline worker from an acorn that used to be an app
  external-links.html     script added to every acorn so links to other sites open in a new tab
  fonts/                  self-hosted fonts for the gallery (SIL OFL, see OFL.txt)
  studio.html             the private studio: drafts, previews, Publish, Unlist and app buttons, the featured acorn
  studio-locked.html      the studio's placeholder until its password is set
  studio-worker.js        the studio's password check, in front of every file
shared/                   copied into every Worker: _headers, robots.txt, 404.html
tools/
  add_acorn.py            artifact HTML -> site/<name>/, plus the pattern report
  privacy.py              the privacy stamp: scan, stamp and verify
  test_privacy.py         tests for the scan and the header that blocks outside connections
  feature.py              picks the home page's featured acorn
  listing.py              lists or unlists a published acorn
  test_listing.py         tests for unlisted acorns
  pwa.py                  makes an acorn an installable, offline app, or turns that off
  app_icons.py            draws an app's PNG icons from icon.svg with headless Chrome
  test_pwa.py             tests for acorns that are apps
  preview.py              screenshots an acorn's first screen with headless Chrome
  build.py                builds an acorn, the home page or the studio into dist/
  deploy.sh               publishes acorns, then refreshes the home page and the studio
  check_workers.py        CI safety checks on Worker names before a deploy
gallery.json              your settings (below)
docs/publishing.md        the publishing recipe ("publish this as an acorn"), for any agent
.claude/skills/publish-acorn/  the same recipe as a Claude Code skill
AGENTS.md                 rules for any AI coding agent in this repo
```

### Settings: `gallery.json`

```json
{
  "name": "The Acorn Gallery",
  "short_name": "Acorn Gallery",
  "subdomain": "acorngallery",
  "home": "home",
  "studio": "studio",
  "repo": "https://github.com/oak-wildwood/acorngallery",
  "wrangler": "4.169.1",
  "compatibility_date": "2026-11-01"
}
```

| Key | What it is |
|---|---|
| `name` | Your gallery's name, used in the title, heading, posters, acorn bar and install prompt |
| `short_name` | A shorter name for the home screen icon (optional; defaults to `name`) |
| `subdomain` | Your Cloudflare workers.dev subdomain |
| `home` | The home page's Worker name, and so its address (`home.<subdomain>.workers.dev`) |
| `studio` | The private studio's Worker name; `""` turns the studio off |
| `repo` | Your copy on GitHub; linked from the home page and used by the studio's Publish button |
| `wrangler` | The pinned Cloudflare CLI version every script and doc uses |
| `compatibility_date` | Cloudflare Workers compatibility date for every Worker |

Nothing in `gallery/` or `tools/` hard-codes these. The build fills
`{{NAME}}`, `{{DOMAIN}}`, `{{REPO}}`, `{{HOME_URL}}`, `{{STUDIO_URL}}`,
`{{ACORNS}}` and `{{FEATURED}}` into the templates.

### Commands

```bash
python3 tools/add_acorn.py page.html tip-calc --title "Tip Calculator" --blurb "Splits a bill fairly."
python3 tools/privacy.py stamp tip-calc     # after the privacy read: record that it passed
python3 tools/privacy.py verify tip-calc    # what CI and the Publish workflow run
./tools/deploy.sh tip-calc --build-only     # build the acorn and home into dist/ to preview
./tools/deploy.sh tip-calc                  # deploy the acorn, then the home page
./tools/deploy.sh --home                    # deploy only the home page
./tools/deploy.sh --all                     # every acorn and the home page, after a platform change
npx wrangler@4.169.1 login                  # once, for deploying from your own computer
```

- `add_acorn.py` names must be lowercase letters, digits and single dashes.
  They become public addresses, so don't use people's names.
  `--update` replaces an acorn and keeps its date, and `--color "#hex"` sets
  the icon color. For a full page that already has its own manifest and icon,
  copy it into `site/<name>/` with an `acorn.json` and run `--report-only`.
- With the GitHub secrets set, merging to `main` runs `./tools/deploy.sh --all`
  after checking names against the Workers on your account. **Actions**,
  **Deploy**, **Run workflow** (on `main`) does the same by hand; its `adopt`
  box lets a name replace an existing Worker you've checked is really that
  acorn.
- `deploy.sh` refuses to run with uncommitted changes, so what's live always
  matches the repo. Deploying a name that already exists on your Cloudflare
  account replaces that Worker, so pick names you haven't used elsewhere.
- To take an acorn down, run `npx wrangler@4.169.1 delete --name <name>`,
  remove its folder, commit, and run `./tools/deploy.sh --home`.

### The acorn bar

Every acorn gets a small acorn button in the bottom-right corner that pulses
for a few seconds when the page opens. Tapping it opens a pill that links back
to the gallery; Escape, the collapse button or a tap elsewhere folds it back.
Visitors can drag it anywhere or hide it for a week, and it hides itself
inside the home page's side panel. It's added at build time, so pages in
`site/` stay exactly as saved.

Beside the button, a **Make this your own** link opens
[Start your own gallery](#-start-your-own-gallery) in your `repo`'s README, in a
new tab. Its × dismisses the link for good on that acorn, in that browser. If
you rename that heading, update the link in `gallery/acorn-bar.html`; if your
repo is private, visitors can't open it.

### Links to other sites

Every link from an acorn to another site opens in a new tab, so the acorn
stays open behind it. Pages should say so themselves, with
`target="_blank" rel="noopener noreferrer"` on each such link, and
`tools/add_acorn.py` lists the ones that don't. The build also adds a small
script (`gallery/external-links.html`) to every acorn and studio draft that
does the same for any link the page missed or a script added later. A link
with its own `target`, or with `data-same-tab`, is left alone.

### Limits

- Each acorn has its own subdomain, so their saved data never mixes.
- Install icons are SVG only. Most browsers accept that, but some may want PNG
  icons before they offer "Install app".
- Acorns use `workers.dev` addresses. A custom domain works too, but setting
  it up is up to you.

## 🤝 Contributing

Issues and pull requests for the platform (the gallery, studio, tools and
docs) are welcome. Please don't send acorns here; publish them in your own
gallery. Coding agents should read [`AGENTS.md`](AGENTS.md) first.

## 📜 License

The code is MIT; see [LICENSE](LICENSE). The fonts in `gallery/fonts/` are
under the SIL Open Font License; see `gallery/fonts/OFL.txt`. Please give your
gallery its own name rather than calling it The Acorn Gallery. 🌰
