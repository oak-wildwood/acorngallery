# Agent instructions

Instructions for AI coding agents working in this repository. Humans should
read the README.

## What this project is, and why it constrains you

From the source this looks like a static site. It is really a publishing
pipeline: every folder under `site/` becomes a live public URL, and this repo
is meant to be public too, so anything committed here is effectively
published, and stays published in git history and forks after you delete it.

Content and platform are separate. **Content** is the acorns in `site/<name>/`
(one folder each; `acorn.json` holds the home page blurb, date and
`published`, `unlisted` and `pwa` flags). **Platform**
is everything that serves them: `gallery/` (the home page template and the acorn
bar), `shared/` (headers, robots, 404), `tools/` and `gallery.json` (gallery name,
subdomain, home page Worker name, repo link, wrangler version). Publishing an acorn never edits
platform files; a platform change is ordinary development, previewed with
`./tools/deploy.sh --home --build-only` and shipped with `./tools/deploy.sh --home`.
Nothing in `gallery/` or `tools/` may hard-code the owner's subdomain, repo or
names: read them from `gallery.json` (the build fills `{{NAME}}`, `{{DOMAIN}}`, `{{REPO}}`,
`{{HOME_URL}}`, `{{STUDIO_URL}}`, `{{ACORNS}}` and `{{FEATURED}}`).

## Hard rules

- **Ask before every deploy, push, or Worker delete.** A deploy makes a page
  reachable by anyone with the link; a push to a public repo can't be taken
  back (forks and archives keep it).
- **Check what a change reveals before committing it.** Look for emails, phone
  numbers, addresses, local paths, account IDs, tokens, and personal details
  about the owner or their family: names, locations, health, finances, job
  search, and personal habits or infrastructure (backups, home setup). Run
  `tools/add_acorn.py` on every new or updated page, then do the privacy
  read in `docs/publishing.md` (step 4). When
  unsure whether something should be public, ask and leave it out.
- **Stamp an acorn only after that read.** `python3 tools/privacy.py stamp
  <name>` records that the check ran on exactly the current files. Pull
  request checks, the studio's Publish button and the Publish workflow all
  refuse an acorn without a current stamp, and drafts get it too, because the
  studio publishes with one tap and nobody reads the page again. Never stamp a
  page you haven't read, never `--accept` a scan flag the owner hasn't
  confirmed is meant to be public, and never weaken `privacy.py verify`.
- **Visitor data stays in the visitor's browser.** An acorn has no backend,
  shared storage, network calls, cookies or analytics (see "The browser-only
  data rule" in `docs/publishing.md`). `tools/privacy.py` flags violations and
  `tools/build.py` sends a Content-Security-Policy that blocks them. Never
  loosen either one to make a page work; fix the page. The only exceptions are the
  ones the owner approved, listed in `EXCEPTIONS` in `tools/build.py`.
- **No personal names in acorn names.** The name becomes a public subdomain.
- **Never commit data a page saved** (localStorage exports, filled-in forms) or
  anything from `.wrangler/`.
- **Private acorns don't belong here.** The public repo lists every acorn's
  URL. Something meant for a few people needs Cloudflare Access or a different
  home. Drafts (`"published": false`) are hidden from the site, not from the
  repo, so the privacy checks apply to them too.
- **Drafts never get their own Worker.** They go only to the studio Worker,
  and only while it has its `STUDIO_PASSWORD` secret; `gallery/studio-worker.js`
  checks that password before serving any file.
  Don't weaken that check or deploy a draft by hand; publishing is the owner's
  call, made from the studio or by setting `"published": true` in a PR they
  asked for.
- **Don't change Cloudflare account settings** (subdomain, Access, domains)
  from the CLI; describe the dashboard steps to the owner instead.

## How changes go live

Merging to `main` deploys (`.github/workflows/deploy.yml`, when the repo has the
`CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID` secrets). So work on a branch
and open a pull request; never push to `main` directly. The four exceptions are
workflows the owner triggers from the studio, which commit to `main` and start a
deploy: `.github/workflows/publish.yml` flips an acorn's `published` flag,
`.github/workflows/listing.yml` flips its `unlisted` flag,
`.github/workflows/app.yml` flips its `pwa` flag, and
`.github/workflows/feature.yml` saves the featured acorn in `site/featured.json`. Pull requests only
build, print the privacy report and require a current privacy stamp for each
changed acorn. `./tools/deploy.sh` still works locally for
repos without the secrets, and the same ask-first rule applies to both paths.

## Invariants that are easy to break by accident

- `tools/deploy.sh <name>` overwrites any Worker on the account with the same
  name, acorn or not. Check the name is unused before a first deploy
  (`npx wrangler@4.169.1 deployments list --name <name>` should say it does
  not exist).
- Keep the wrangler version pinned in `gallery.json`, and use that version in docs.
- Links from an acorn to another site open in a new tab: write them with
  `target="_blank" rel="noopener noreferrer"` in every new or changed page
  (`tools/add_acorn.py` lists the ones missing it). The build backs this up
  with `gallery/external-links.html` for every acorn; keep that script in
  the build, and don't remove the attributes from a page.
- The home page's acorn list is generated from `site/` at build time. Never
  hand-edit a list into `gallery/index.html`; change `acorn.json` or the manifest.
- The "Now showing" acorn is the owner's pick in `site/featured.json`, or the newest
  acorn. Change it only when the owner asks, with `python3 tools/feature.py`.
- An unlisted acorn (`"unlisted": true`) is public at its own address, but nothing
  on the home page may mention it: no name, blurb or screenshot. It isn't
  private, so every privacy rule applies. List or unlist one only when the owner
  asks, with `python3 tools/listing.py`.
- An acorn is an app (`"pwa": true`) only when the owner asks, with
  `python3 tools/pwa.py`. The offline worker is the gallery's (`gallery/acorn-sw.js`);
  pages never bring their own. Never add it to the studio, whose drafts must not
  stay on a device after signing out. Keep `gallery/acorn-sw-off.js` in the build of
  every other acorn, or one that stops being an app leaves its old worker behind.
- Each acorn's content can be owned by whoever built it; change the publishing
  setup around a page without rewriting the page itself unless asked.

## Publishing an acorn

Follow `docs/publishing.md` step by step. It is the one recipe for every
agent; the Claude Code `publish-acorn` skill only points to it.

## Working in this repo

Write American English everywhere: code, comments, docs and commit messages.
