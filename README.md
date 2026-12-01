<div align="center">

# 🌰 The Acorn Gallery

**Keep the things you make with Claude. Give each one its own web address.**

Turn a [Claude](https://claude.ai) artifact (a checklist, a calculator, a
little guide) into a real web page you own, at its own URL, installable on your
phone, hosted free on Cloudflare.

[![Hosted on Cloudflare Workers](https://img.shields.io/badge/hosted_on-Cloudflare_Workers-F38020?logo=cloudflare&logoColor=white)](https://developers.cloudflare.com/workers/static-assets/)
[![Hosting cost: $0](https://img.shields.io/badge/hosting-%240-2ea44f)](#-what-it-costs)
[![No coding needed](https://img.shields.io/badge/coding-not_required-6f42c1)](#-make-your-own-gallery)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

**🖼️ [Visit The Acorn Gallery](https://home.acorngallery.workers.dev)**

</div>

---

## 🌱 Keep what you make

You made something useful in a chat with Claude. Maybe it's a packing list, a
budget calculator, or a step-by-step guide for a relative. It works great,
but it lives inside that conversation. Sharing it means sharing a claude.ai
link, and you don't decide where it lives, what it looks like, or how long it
sticks around.

The Acorn Gallery moves those creations out into the open web, on your own terms:

- 🔗 **Its own address.** Each one gets a plain link like
  `https://packing-list.yourname.workers.dev`, which you can text to anyone.
- 📱 **Works like an app.** It opens on any phone and can be added to the home
  screen.
- 🖼️ **One home for all of them.** A home page, The Acorn Gallery, hangs a
  poster for everything you've published.
- 🛡️ **A privacy check first.** Before anything goes live, Claude reads the
  page for names, money details and account numbers you might not want public.
- 💸 **Free to host.** Cloudflare serves pages like these at no cost.

Each published page is called an **acorn**. The gallery is where they're on
show.

### 🗺️ The first acorn

**Identity Lockdown Quest** is a storybook-style checklist for locking down
your identity after someone opens credit in your name.

## 💸 What it costs

| | Cost |
|---|---|
| Hosting on Cloudflare (`*.workers.dev` address) | Free |
| GitHub account (to keep your copy) | Free |
| Claude Code (does the setup and publishing for you) | Included with a paid Claude plan |
| Your own domain, like `mygallery.com` | Optional, roughly $10–15 a year |

Cloudflare's free plan doesn't charge for serving static pages like acorns.
Check [their pricing](https://developers.cloudflare.com/workers/platform/pricing/)
for current limits.

## 🖼️ Make your own gallery

You don't need to be a developer. Claude Code runs the commands for you. You
create two free accounts and say yes at a few points.

**What you need**

- **[Claude Code](https://claude.com/claude-code):** Claude that can work with
  files on your computer. The desktop app is the easiest way in.
- **A free [GitHub](https://github.com/signup) account:** where your copy of
  the gallery lives.
- **A free [Cloudflare](https://dash.cloudflare.com/sign-up) account:** where
  your acorns are hosted.

**Steps**

1. **Pick your address.** In the Cloudflare dashboard, open **Workers & Pages**.
   The first time, it asks you to choose a subdomain. Your acorns will live at
   `<name>.<your-subdomain>.workers.dev`. Popular names are taken, so have a
   second choice ready.

2. **Get your copy.** Open Claude Code and say:

   > Clone https://github.com/oak-wildwood/acorngallery into a new folder called
   > my-gallery, save it as a new private repo on my GitHub, set jar.json up for my
   > Cloudflare subdomain `<your-subdomain>`, and remove the example acorn.

3. **Connect Cloudflare.** Say *"log me in to Cloudflare for my acorn gallery"*. A
   browser window opens, and you click **Allow**. You only do this once.

4. **Publish something.** In any chat where Claude made an artifact, or with
   the HTML file saved on your computer, say:

   > Publish this as an acorn.

   Claude wraps the page, runs the privacy check, shows you what it found and
   the address it will get, and waits for your yes. Then it publishes the acorn
   and updates your gallery's home page to show it.

That's it. Your gallery's home page is at `https://home.<your-subdomain>.workers.dev`.

### 🚀 Optional: publish by merging on GitHub

Instead of deploying from your computer, you can let GitHub do it. Claude
opens a pull request with the new acorn, you look it over on GitHub, and
pressing **Merge** publishes it. The repo's workflow
(`.github/workflows/deploy.yml`) then redeploys the gallery from `main`. Until you add
the two secrets below, it quietly skips the deploy.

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

Every merge to `main` redeploys every acorn and then the home page, so what's
live always matches `main`, even after a failed run. Before deploying, the
workflow refuses an acorn name that's already taken by some other Worker on
your account, and warns about acorns you removed whose Worker is still live
(delete those in the dashboard). Pull requests only build and check, with no
secrets, so a stranger's pull request can never deploy anything. Deploys
happen only when something lands on `main`.

> [!TIP]
> To use "publish this as an acorn" from any Claude Code chat, not only inside
> the project's folder, ask Claude to link the `publish-acorn` skill into your
> personal skills (`~/.claude/skills`).

## 🧪 Drafts and your private studio

New acorns start as **drafts**. A draft doesn't get its own address and
doesn't show in the gallery. It shows only in your **studio**, a private page
at `https://studio.<your-subdomain>.workers.dev` that only you can open. There
you can preview each draft and press **Publish** when it's ready.

Publish opens a GitHub issue that's already filled in ("Publish tip-calc").
Pressing **Submit new issue** runs the `Publish acorn` workflow
(`.github/workflows/publish.yml`), which marks the acorn published on `main`
and starts a deploy. The issue gets a comment with the live link and closes
itself. Only the repo's owner and collaborators with write access can publish
this way; issues from anyone else are ignored. A draft can only be published once it has
passed the privacy check (see [Before you publish](#-before-you-publish)). You can also run **Actions**, **Publish acorn**,
**Run workflow** with the acorn's name. Publishing this way needs the deploy
secrets from the section above.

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
bottom of the studio). It only works over HTTPS. Deploys keep the secret. To change the password,
edit the secret, which also signs everyone out; to lock the studio again, delete it. The Worker answers
nothing without it, even before the next deploy. Each wrong guess takes a second, but there's no hard limit on guesses,
so pick a long password, such as a few random words.

Some details:

- In `site/<name>/acorn.json`, `"published": false` makes a draft. An acorn
  without the flag counts as published, so older copies keep working.
  `add_acorn.py --publish` skips the draft stage.
- Drafts are hidden from the website, **not from the repo**. If your repo is
  public, anyone can read drafts there. Keep drafts for a public repo somewhere
  else until they're ready.
- Drafts in the studio share one address (`studio.../<name>/`), so data they
  save in your browser while you preview is shared between them.
- To unpublish, set `"published": false` and merge. The gallery stops listing it,
  but its own address stays live until you delete that Worker in the
  dashboard. The deploy reminds you.
- `./tools/deploy.sh --all --build-only` builds the full studio into
  `dist/studio/` too, so you can look at drafts on your own computer with
  `python3 -m http.server --directory dist/studio`.
- Set `"studio"` in `jar.json` to `""` to turn the studio off.

## 🔒 Before you publish

> [!IMPORTANT]
> **Anyone with the link can open an acorn.** Search engines are asked not to
> list them, but that isn't a lock. If your copy of this repo is public, its
> `site/` folder lists every acorn, and your gallery's home page links them all.
> Anything private needs
> [Cloudflare Access](https://developers.cloudflare.com/cloudflare-one/applications/)
> in front of it, or shouldn't be published.

Artifacts are often made from real life: a budget with your actual numbers, a
checklist with your family's names, a tracker seeded with your account IDs.
It's easy to forget those are in there. So there are two checks before
anything goes live.

### 🔍 Pattern report

`tools/add_acorn.py` prints a report every time it builds a page. It lists
email addresses and phone-like numbers, scripts loaded from unusual hosts,
claude.ai-only features that won't work outside Claude, and storage that
clashes with another acorn.

### 🧠 AI safeguards

Patterns can't tell a sample number from your real salary. So Claude also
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

Data a page saves (checkmarks and so on) stays in each visitor's own browser.
It doesn't carry over from the claude.ai copy.

---

## 🔧 For developers

Everything below is what Claude Code does for you. It's here for anyone who
wants to run it by hand or change how the gallery works. It needs git, Python 3
and Node.js (for `npx`); there are no other dependencies and no build step.

### Content and platform

The repo splits into two kinds of files:

- **Content is the acorns.** Each is one folder in `site/<name>/`. Publishing
  adds or updates a folder there and nothing else.
- **Platform is what serves them.** That's the gallery's home page, the floating
  acorn bar, shared headers, the tools and the config. Changing these is
  ordinary development, not publishing.

```
site/<name>/              CONTENT: one folder per acorn
  index.html              the page
  manifest.webmanifest    install info; its "name" is the title in the gallery
  icon.svg                generated letter icon
  acorn.json              {"blurb", "gathered", "published"}; false = draft, studio only
  preview.jpg             screenshot of its first screen, the gallery's thumbnail
gallery/                  PLATFORM: the home page template, the acorn bar and the studio
  index.html              the gallery; its list of published acorns is filled in at build time
  acorn-bar.html          floating "back to the gallery" acorn added to every acorn
  fonts/                  self-hosted fonts for the gallery (SIL OFL, see OFL.txt)
  studio.html             the private studio: drafts, previews and Publish buttons
  studio-locked.html      the studio's placeholder until its password is set
  studio-worker.js        the studio's password check, in front of every file
shared/                   copied into every Worker: _headers, robots.txt, 404.html
tools/
  add_acorn.py            artifact HTML -> site/<name>/, plus the pattern report
  preview.py              screenshots an acorn's first screen with headless Chrome
  build.py                builds an acorn, the home page or the studio into dist/
  deploy.sh               publishes acorns, then refreshes the home page and the studio
  check_workers.py        CI safety checks on Worker names before a deploy
jar.json                  your settings (below)
.claude/skills/publish-acorn/  the Claude Code skill behind "publish this as an acorn"
AGENTS.md                 rules for AI coding agents in this repo
```

```mermaid
flowchart LR
  A["Claude artifact<br/>(one HTML file)"] --> B["add_acorn.py<br/>wrap + manifest + icon"]
  B --> C{"Privacy checks<br/>pattern report + AI read"}
  C -->|looks good| D["git commit"]
  D --> E["deploy.sh name<br/>acorn Worker"]
  E --> F["home Worker<br/>rebuilt from site/"]
```

### Settings: `jar.json`

```json
{
  "subdomain": "acorngallery",
  "home": "home",
  "studio": "studio",
  "repo": "https://github.com/oak-wildwood/acorngallery",
  "wrangler": "4.169.1",
  "compatibility_date": "2026-11-01"
}
```

Change `subdomain` to your workers.dev subdomain and `repo` to your copy.
`home` is the home page's Worker name (and so its address), and `studio` the
private studio's (`""` turns it off). The build fills
these into the home page and the acorn bar, so nothing else is hard-coded.

### Commands

```bash
python3 tools/add_acorn.py page.html tip-calc --title "Tip Calculator" --blurb "Splits a bill fairly."
python3 tools/privacy.py stamp tip-calc     # after the privacy read: record that it passed
python3 tools/privacy.py verify tip-calc    # what CI and the Publish workflow run
./tools/deploy.sh tip-calc --build-only     # build the acorn and home into dist/ to preview
./tools/deploy.sh tip-calc                  # deploy the acorn, then the home page
./tools/deploy.sh --home                    # deploy only the home page
./tools/deploy.sh --all                     # every acorn and the home page, after a platform change
npx wrangler@4.169.1 login                  # once
```

- `add_acorn.py` names must be lowercase letters, digits and single dashes.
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
inside the home page's side panel. It's added at build time, so pages in `site/` stay
exactly as saved.

### Limits

- Each acorn has its own subdomain, so their saved data never mixes.
- Install icons are SVG only. Most browsers accept that, but some may want PNG
  icons before they offer "Install app".
- Acorns use `workers.dev` addresses. A custom domain works too, but setting
  it up is up to you.

## 📜 License

MIT. See [LICENSE](LICENSE). Fork it, open your own gallery. 🌰
