---
name: publish-acorn
description: Publish a single-page HTML app (usually a Claude artifact built in this session or an earlier one) to the user's Acorn Gallery on Cloudflare Workers (<name>.<subdomain>.workers.dev), so it gets a plain web URL they control and can be installed as an app, and ship later changes to an acorn that is already published. Use when the user says "publish this as an acorn", "ship it to the gallery", "ship it to acornjar", "make it an acorn", "add it to acorns", "publish this as an applet", or says "ship it" / "deploy it" about a page that is already an acorn. When they say "ship it", "deploy it", "webify this" or "give this a real URL" about a page that is not an acorn yet, ask first whether it goes to the gallery, because not every artifact does. Not for full projects with a backend or build step (those get their own repo), and not for the claude.ai artifact itself.
---

# Publish an acorn

The acorngallery repo is the one this skill lives in, at `.claude/skills/publish-acorn/`.
If this file was reached through a symlink (for example from `~/.claude/skills/`),
find the repo with `realpath` on this file and go up three folders. Read the
repo's `README.md` and `AGENTS.md` before the first publish in a session; the
AGENTS.md hard rules apply throughout.

Every acorn is a folder `site/<name>/`, deployed as its own Cloudflare Worker
at `https://<name>.<subdomain>.workers.dev/`. The subdomain, the home page's
name and the wrangler version are in `gallery.json`; use that wrangler version
wherever this skill says `wrangler@<version>`. This skill publishes content
only. The home page (`gallery/`) is platform: it rebuilds itself from `site/` on
every publish, so never edit it here.

## Drafts first

A new acorn starts as a **draft** (`"published": false` in its `acorn.json`).
Merging a draft puts it only in the owner's private studio
(`https://<studio>.<subdomain>.workers.dev`, behind the owner's password), where
they preview it and press Publish when they're ready. So "publish this as an
acorn" normally means: import it as a draft and tell the user to publish it
from the studio. Pass `--publish` to `add_acorn.py` only when the user clearly
asks for it to go public now. If `gallery.json` has no `"studio"`, there is no
studio: use `--publish` and treat it as before. The safeguards read (step 4)
applies to drafts too, because the repo itself may be public.

## The workflow this serves

An idea gets brainstormed and built as a Claude artifact, and changed there
until the user is happy. Only some artifacts become acorns. When the user says
to ship one to the gallery, this skill imports it with a pull request.

After that, **the repo holds what is published** and the artifact is where
changes are developed. A round of changes starts from the repo copy, is
worked on and previewed as the artifact, and ships back to the repo through a
pull request when the user is happy (see "Shipping a change to an existing
acorn").

## Steps

1. **Find the source.** Use the local HTML file the artifact was published
   from. If only a claude.ai artifact URL is known, read it with the Artifact
   tool (`action: "read"`) and use the saved file it names.
2. **Pick a name** with the user: short, lowercase, dashes (`tip-calc`). It
   becomes a public subdomain, so no personal names in it. For a new acorn,
   check that no Worker already uses the name, because a deploy would replace it:
   `npx wrangler@<version> deployments list --name <name>` should report that the
   Worker does not exist.
3. **Build it:**
   ```bash
   python3 tools/add_acorn.py <source.html> <name> --title "<Title>" --blurb "<one plain sentence for the gallery>"
   ```
   Write the blurb with the user; it shows under the title on the home page and
   is saved in `site/<name>/acorn.json` with today's date and
   `"published": false` (add `--publish` only if the user wants it public now;
   see "Drafts first"). Add `--update` when
   replacing an existing acorn (the date is kept), `--color "#hex"` for the
   icon. Keep the script's report for step 4. The script also saves
   `site/<name>/preview.jpg`, a screenshot of the page's first screen that the
   gallery shows as the work's thumbnail. It needs Chrome (or Chromium/Edge/Brave)
   installed; without one it says so and the gallery draws a poster instead.

   A full page that already ships its own `manifest.webmanifest` and
   `icon.svg` skips the wrapping, which would replace them: copy its files into
   `site/<name>/`, add an `acorn.json` (`{"blurb": "...", "gathered": "YYYY-MM-DD"}`),
   and run only the report with
   `python3 tools/add_acorn.py site/<name>/index.html <name> --report-only`,
   then take the thumbnail with `python3 tools/preview.py <name>`.
4. **AI safeguards: read the page for what it reveals.** The script only
   catches patterns. Now read all of `site/<name>/index.html` yourself,
   including scripts, comments, hidden elements, default values, seeded data
   arrays, `data:` URIs and alt text, and judge it as a stranger would see it.
   Look at `site/<name>/preview.jpg` too: it goes public on the gallery with the
   page. It's taken with an empty browser profile, so it should show only what
   a first-time visitor sees.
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

   **Stamp the check** once the user has seen the result and every fix is in:
   `python3 tools/privacy.py stamp <name>`. It refuses while the pattern scan
   still flags something; for a flag the user confirmed is meant to be public
   (say, a support email), pass it with `--accept "<flag, copied exactly>"`.
   The stamp records a fingerprint of the acorn's files and its blurb, so any
   later change, including `add_acorn.py --update`, clears or invalidates it. Do this before
   the draft is committed: the studio hides Publish, and the Publish workflow
   and pull request checks refuse, for an acorn without a current stamp. A
   draft is one tap from public, so this read is the last one it gets. Never
   stamp without doing the read.
5. **Act on the other flags:** claude.ai runtime features won't work off
   claude.ai, so tell the user which part breaks.
6. **Look at it once** as it will go live: `./tools/deploy.sh <name> --build-only`
   builds the acorn and the home page into `dist/`. Serve `dist/<name>/`
   (`python3 -m http.server --directory dist/<name>`) in the browser pane at
   laptop and phone width; the build adds the floating acorn bar, so check it
   doesn't cover anything important. Glance at the home build too to see the
   new entry.
7. **Confirm before publishing.** Publishing makes the page reachable by
   anyone with the link, and a public repo lists it. If the user's request
   already said to ship or publish this page to the gallery, that is the go-ahead,
   unless step 4 or 5 found something: then show the findings and ask. If the
   user only asked what it would take, show `git diff --stat`, the safeguards
   result and the URL it will get, and ask.
8. **Publish with a quick pull request.** Check how this project deploys:
   `gh secret list --env production` (or plain `gh secret list`). If it shows
   `CLOUDFLARE_API_TOKEN`, merging to `main` deploys, so do all of this
   without stopping:
   1. Work in a separate worktree off `origin/main`, because another session
      may have the main checkout on another branch:
      ```bash
      git fetch && git worktree add -b feat/<name> ../acorngallery-<name> origin/main
      ```
      Build there (steps 3 to 6) or copy the built `site/<name>/` in.
   2. Commit, push and open the PR with a conventional-commit title (the
      `pr-title` check enforces it): `feat: add the <name> acorn` for a new
      one, `feat(<name>): <what changed>` or `fix(<name>): ...` for an update.
   3. Wait for the checks (`gh pr checks <number> --watch`). No review bots
      or extra reviews. If a check fails, fix it and push again, or stop and
      tell the user why.
   4. Squash-merge: `gh pr merge <number> --squash --delete-branch`.
   5. Watch the Deploy run on `main` (`gh run list --workflow deploy.yml`,
      then `gh run watch <id> --exit-status`). If it fails, read the log
      (`gh run view <id> --log-failed`) and report the error; don't fall back
      to a local deploy without asking.
   6. For a published acorn, load the live URL and confirm the change is
      there. For a draft, there is no public URL: it's in the studio.
   7. Remove the worktree. Tell the user it is merged, with the PR link, and
      either the live URLs or, for a draft, the studio link and that pressing
      Publish there makes it public.

   Without the secret, deploy from here instead after a yes; one command
   deploys the acorn, then the home page:
   ```bash
   git add site && git commit -m "Add <name> acorn" && ./tools/deploy.sh <name>
   ```
   (`deploy.sh` refuses a draft by name; for a draft run `./tools/deploy.sh --home`,
   which refreshes the studio.)
   Push only if the user asks. Report the live URLs.

## Shipping a change to an existing acorn

**Develop in the artifact.** When the user starts changing an acorn, begin
from the repo: copy the page from `site/<name>/index.html` on `origin/main`
into a local working file (not a temporary scratch folder, which can be
wiped), take out what the build added (the `<head>` wrapper, and the acorn bar
if present) so it is an artifact fragment again, and publish it to the acorn's
claude.ai artifact. Make every change there and republish so the user can
preview it. Don't ship anything yet.

**Ship when the user says so** ("ship it", "deploy it"):

1. In a worktree off `origin/main` (step 8.1), re-import the working file with
   `python3 tools/add_acorn.py <working file> <name> --title "<Title>" --update`
   and the same `--short` and `--color` as before. This retakes the gallery
   screenshot, so check `preview.jpg` still looks right.
2. Check `git diff`: it should hold only the changes made this round. If it
   drops or reverts something that is on `main` (someone else changed the
   repo meanwhile), merge that back into the working file, republish the
   artifact, and re-import before going on.
3. Run the safeguards read (step 4) on the changed parts.
4. Publish with step 8: PR, checks, merge, Deploy run, live check, report.

## Rules

- Anyone with the link can open an acorn. Private content gets Cloudflare
  Access (set up by the user in the dashboard) or stays unpublished.
- Never put data a page saved (localStorage) or secrets into the repo.
- First deploy needs `npx wrangler@<version> login`, which the user runs.
- To take an acorn down, after asking: `npx wrangler@<version> delete --name <name>`,
  remove `site/<name>/`, commit, and run `./tools/deploy.sh --home` so the gallery
  stops listing it.
