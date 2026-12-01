# Agent instructions

Instructions for AI coding agents working in this repository. Humans should
read the README.

## What this project is, and why it constrains you

From the source this looks like a static site. It is really a publishing
pipeline: every folder under `site/` becomes a live public URL, and this repo
is meant to be public too, so anything committed here is effectively
published, and stays published in git history and forks after you delete it.

## Hard rules

- **Ask before every deploy, push, or Worker delete.** A deploy makes a page
  reachable by anyone with the link; a push to a public repo can't be taken
  back (forks and archives keep it).
- **Check what a change reveals before committing it.** Look for emails, phone
  numbers, addresses, local paths, account IDs, tokens, and personal details
  about the owner or their family: names, locations, health, finances, job
  search, and personal habits or infrastructure (backups, home setup). Run
  `tools/add_acorn.py` on every new or updated page, then do the AI
  safeguards read in `.claude/skills/publish-acorn/SKILL.md` (step 4). When
  unsure whether something should be public, ask and leave it out.
- **No personal names in acorn names.** The name becomes a public subdomain.
- **Never commit `~/.config/acornjar/private-terms.txt`** or copy its terms
  anywhere in the repo, including commit messages. The file exists to keep
  those words off the web.
- **Never commit data a page saved** (localStorage exports, filled-in forms) or
  anything from `.wrangler/`.
- **Private acorns don't belong here.** The public repo lists every acorn's
  URL. Something meant for a few people needs Cloudflare Access or a different
  home.
- **Don't change Cloudflare account settings** (subdomain, Access, domains)
  from the CLI; describe the dashboard steps to the owner instead.

## Invariants that are easy to break by accident

- `tools/deploy.sh <name>` overwrites any Worker on the account with the same
  name, acorn or not. Check the name is unused before a first deploy
  (`npx wrangler@4.159.0 deployments list --name <name>` should say it does
  not exist).
- Keep the wrangler version pinned to the one in `tools/deploy.sh`.
- Each acorn's content can be owned by whoever built it; change the publishing
  setup around a page without rewriting the page itself unless asked.

## Working in this repo

Write American English everywhere: code, comments, docs and commit messages.
