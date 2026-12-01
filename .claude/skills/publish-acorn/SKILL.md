---
name: publish-acorn
description: Publish a single-page HTML app (usually a Claude artifact built in this session or an earlier one) to the user's acornjar on Cloudflare Workers (<name>.<subdomain>.workers.dev), so it gets a plain web URL they control and can be installed as an app. Use when the user says "publish this as an acorn", "publish this as an applet", "webify this", "put this on my site", "give this a real URL", "add it to acorns", "make it an acorn", or wants to share an artifact outside claude.ai. Not for full projects with a backend or build step (those get their own repo), and not for the claude.ai artifact itself.
---

# Publish an acorn

The acornjar repo is the one this skill lives in, at `.claude/skills/publish-acorn/`.
If this file was reached through a symlink (for example from `~/.claude/skills/`),
find the repo with `realpath` on this file and go up three folders. Read the
repo's `README.md` and `AGENTS.md` before the first publish in a session; the
AGENTS.md hard rules apply throughout.

Every acorn is a folder `site/<name>/`, deployed as its own Cloudflare Worker
at `https://<name>.<subdomain>.workers.dev/`.

## Steps

1. **Find the source.** Use the local HTML file the artifact was published
   from. If only a claude.ai artifact URL is known, read it with the Artifact
   tool (`action: "read"`) and use the saved file it names.
2. **Pick a name** with the user: short, lowercase, dashes (`tip-calc`). It
   becomes a public subdomain, so no personal names in it. For a new acorn,
   check that no Worker already uses the name, because a deploy would replace it:
   `npx wrangler@4.159.0 deployments list --name <name>` should report that the
   Worker does not exist.
3. **Build it:**
   ```bash
   python3 tools/add_acorn.py <source.html> <name> --title "<Title>"
   ```
   Add `--update` when replacing an existing acorn, `--color "#hex"` for the
   icon. Keep the script's report for step 4.

   A hand-built full page that ships its own `manifest.webmanifest` and
   `icon.svg` (like `site/home/`) skips the wrapping, which would replace them:
   copy its files into `site/<name>/` and run only the report with
   `python3 tools/add_acorn.py site/<name>/index.html <name> --report-only`.
   When a new acorn goes live, also add its line to the `ACORNS` list in
   `site/home/index.html` and redeploy `home` (ask first).
4. **AI safeguards: read the page for what it reveals.** The script only
   catches patterns. Now read all of `site/<name>/index.html` yourself,
   including scripts, comments, hidden elements, default values, seeded data
   arrays, `data:` URIs and alt text, and judge it as a stranger would see it.
   Look for:
   - **Personal details:** real names of the user, family or friends; home or
     work address, city or neighborhood; employer; health, legal or family
     situations; routines, travel plans, schools.
   - **Financial details:** income, salary, tax figures, balances, debts,
     account, routing, card, policy or member numbers (even partial), and
     real budgets or transactions used as sample data.
   - **Account identifiers and secrets:** usernames, account or customer IDs,
     API keys, tokens, passwords, private URLs (dashboards, shared docs,
     calendars), local file paths.
   - **Anything else** the user would likely not want public, or that
     identifies a specific private person.

   Report every finding with a short quote and where it is, together with the
   script's flags. For each one, propose the fix (usually remove it or swap in
   an obviously fake example) and ask before changing content. If the page's
   whole purpose is private, say so and recommend not publishing it, or
   Cloudflare Access. If nothing turns up, say what you checked. This step is
   never skipped, including for `--update`.
5. **Act on the other flags:** claude.ai runtime features won't work off
   claude.ai, so tell the user which part breaks. If the private-terms file
   `~/.config/acornjar/private-terms.txt` is missing, suggest creating it (one
   term per line, never committed).
6. **Look at it once** as it will go live: `./tools/deploy.sh <name> --build-only`,
   then serve `dist/<name>/` (`python3 -m http.server --directory dist/<name>`)
   in the browser pane at laptop and phone width. The build adds the floating
   acorn bar (`tools/acorn-bar.html`) to every acorn except `home`; check it
   doesn't cover anything important.
7. **Show the user `git diff --stat`, the safeguards result and the URL it will
   get, then ask** before the commit and deploy. Publishing makes it reachable
   by anyone with the link, and a public repo lists it.
8. **Commit and deploy** after a yes:
   ```bash
   git add site && git commit -m "Add <name> acorn" && ./tools/deploy.sh <name>
   ```
   Push only if the user asks. Report the live URL from wrangler's output.

## Rules

- Anyone with the link can open an acorn. Private content gets Cloudflare
  Access (set up by the user in the dashboard) or stays unpublished.
- Never put data a page saved (localStorage) or secrets into the repo.
- First deploy needs `npx wrangler@4.159.0 login`, which the user runs.
- To take an acorn down: `npx wrangler@4.159.0 delete --name <name>`, after
  asking.
