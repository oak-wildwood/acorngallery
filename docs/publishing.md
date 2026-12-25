# Publishing an acorn

How to turn a single-page HTML app into an acorn, and how to ship later
changes to one. This is written for whoever does the work: a person at a
terminal, or any coding agent (Claude Code, Codex, Cursor, Copilot, Gemini CLI
and others). The rules in [`AGENTS.md`](../AGENTS.md) apply throughout; read
it and the [README](../README.md) before the first publish.

Every acorn is a folder `site/<name>/`, deployed as its own Cloudflare Worker
at `https://<name>.<subdomain>.workers.dev/`. The subdomain, the gallery's
name and the wrangler version are in `gallery.json`; use that wrangler version
wherever this guide says `wrangler@<version>`. Publishing touches content
only. The home page (`gallery/`) is platform: it rebuilds itself from `site/`
on every deploy, so never edit it while publishing.

Claude Code users get this as the `publish-acorn` skill
([`.claude/skills/publish-acorn/SKILL.md`](../.claude/skills/publish-acorn/SKILL.md)),
which points here. Other agents can be told "follow docs/publishing.md".

## Drafts first

A new acorn starts as a **draft** (`"published": false` in its `acorn.json`).
Merging a draft puts it only in the owner's private studio
(`https://<studio>.<subdomain>.workers.dev`, behind the owner's password), where
they preview it and press Publish when they're ready. So "publish this as an
acorn" normally means: import it as a draft and tell the owner to publish it
from the studio. Pass `--publish` to `add_acorn.py` only when the owner clearly
asks for it to go public now. If `gallery.json` has no `"studio"`, there is no
studio: use `--publish`. The privacy read (step 4) applies to drafts too,
because the repo itself may be public.

If the owner wants a page live but not shown in the gallery, make it
**unlisted**: add `--unlisted` in step 3, or have them press **Publish unlisted**
in the studio. It gets its own address, and the home page leaves it out. Tell
the owner that anyone with the link can still open it, and that a public repo
still shows its folder. For an acorn that is already published, use the studio's
**Unlist** and **List** buttons, or `python3 tools/listing.py unlist <name>` in a
pull request. The privacy read and stamp are the same as for any other acorn.

If the owner wants people to install an acorn or use it offline, make it an
**app**: have them press **Make app** in the studio, or run
`python3 tools/pwa.py on <name>` in a pull request. The page doesn't change and
the stamp stays valid. Don't write a service worker into the page.

## The browser-only data rule

Whatever a visitor types, checks or saves in an acorn stays in that visitor's
own browser, private to them. An acorn has no backend, shared storage, network
calls, cookies or analytics. Use `localStorage`, `sessionStorage` or
`IndexedDB`, and offer a file download if people need to move their data.
Google Fonts is the only outside host a page may load from. Copy any other
library, image or font into the page or its folder.

Two things enforce this, and neither needs an AI:

- **The scan.** `python3 tools/privacy.py scan <name>` flags network calls,
  forms that submit to a server, cookies, loads from and redirects to other
  sites, dynamic code loads and chat app storage (such as `window.claude` and `window.storage`).
  Stamping, pull request checks and the Publish workflow all refuse an acorn
  with a flag nobody accepted.
- **The browser.** `tools/build.py` adds a Content-Security-Policy header to
  every published acorn, so the visitor's browser refuses these connections even
  if the scan missed one. The studio's draft previews and a local
  `http.server` don't send it, so a page that needs them can look fine there
  and break once it's live.

Use `--accept` for one of these flags only when it's a false alarm, such as the
word appearing in the page's text, or when the owner approved an exception (below).
An app that really needs its own server doesn't belong in the gallery.

**Exceptions** are the owner's call, one acorn at a time. They are listed in
`EXCEPTIONS` in `tools/build.py` and again in `tools/test_privacy.py`, never in the
acorn's own files. Today there is one: `tide-chart` may ask for the visitor's
location and call two addresses: NOAA's tide predictions and the National Weather
Service's active alerts. It works out the nearest station in the browser, then
sends only the station number and dates, and points around the station, never the
visitor's location. In the checklist below, those are the only extra requests it
should make.

The browser doesn't stop a page from putting data into a link or redirect to
another site, or from opening a WebRTC connection. The scan catches only the
plain cases of these, so check for them by hand.

**Checklist**, for a person with any browser:

1. Run the scan. It should report no data flags.
2. Serve the build (step 6), open the page, then open the browser's developer
   tools on the **Network** tab and reload. Every request should go to
   `localhost`, `fonts.googleapis.com` or `fonts.gstatic.com`.
3. Use every feature: type, save, reset, export. No new request should appear.
4. In the **Application** (or **Storage**) tab, saved data should be under
   Local storage, Session storage or IndexedDB, and Cookies should be empty.
5. Reload: the data is still there. Open the page in a private window: it
   isn't.
6. Search the source for `RTC`, which shouldn't be there. Then search for
   `location` and `window.open`, and look at links the
   page builds itself. None should carry what the visitor entered.
7. Text about saving should be true, such as "Saved in this browser only".

## Where pages come from

Pages usually start as an artifact or canvas in a chat with an AI assistant,
changed there until the owner is happy. Only some become acorns. Once one is
imported, **the repo holds what is published**, and the chat copy is where
the next round of changes is worked on (see
[Shipping a change](#shipping-a-change-to-an-existing-acorn)).

## Steps

A person can do every step by hand; the commands need only Python 3, git and,
for deploys, Node.js.

1. **Find the source.** Use the HTML file on disk. If the page only exists in
   a chat, save it to a file first: copy it out of the chat, or, in Claude
   Code, read the claude.ai artifact URL with the Artifact tool
   (`action: "read"`) and use the file it saves.
2. **Pick a name** with the owner: short, lowercase, dashes (`tip-calc`). It
   becomes a public subdomain, so no personal names in it. For a new acorn,
   check that no Worker already uses the name, because a deploy would replace
   it: `npx wrangler@<version> deployments list --name <name>` should report
   that the Worker does not exist.
3. **Build it:**
   ```bash
   python3 tools/add_acorn.py <source.html> <name> --title "<Title>" --blurb "<one plain sentence for the gallery>"
   ```
   Write the blurb with the owner; it shows under the title on the home page
   and is saved in `site/<name>/acorn.json` with today's date and
   `"published": false` (add `--publish` only if the owner wants it public
   now; see [Drafts first](#drafts-first)). Add `--update` when replacing an
   existing acorn (the date is kept), `--short "<Name>"` for a shorter name
   under the app icon, `--color "#hex"` for the icon. Keep the
   script's report for step 4.

   **Links to other sites open in a new tab.** If the report lists external
   links without `target="_blank" rel="noopener noreferrer"`, add both
   attributes to each of those links in the source page (or, when the page
   is someone else's to change, tell the owner) and run the step again.
   The build adds a script that opens them in a new tab anyway, but the
   page should behave the same wherever it runs. Mark a link that must stay
   in the same tab with `data-same-tab`. The script also saves `site/<name>/preview.jpg`,
   a screenshot of the page's first screen that the gallery shows as the
   work's thumbnail. It needs Chrome (or Chromium, Edge or Brave) installed;
   without one it says so and the gallery draws a poster instead.

   A full page that already ships its own `manifest.webmanifest` and
   `icon.svg` skips the wrapping, which would replace them: copy its files into
   `site/<name>/`, add an `acorn.json` (`{"blurb": "...", "gathered": "YYYY-MM-DD"}`),
   and run only the report with
   `python3 tools/add_acorn.py site/<name>/index.html <name> --report-only`,
   then take the thumbnail with `python3 tools/preview.py <name>`.
4. **Privacy read: read the page for what it reveals.** The script only
   catches patterns. Now read all of `site/<name>/index.html` yourself,
   including scripts, comments, hidden elements, default values, seeded data
   arrays, `data:` URIs and alt text, and judge it as a stranger would see it.
   Look at `site/<name>/preview.jpg` too: it goes public on the gallery with the
   page. It's taken with an empty browser profile, so it should show only what
   a first-time visitor sees.
   Look for:
   - **Personal details:** real names of the owner, family or friends; home or
     work address, city or neighborhood; employer; health, legal or family
     situations; routines, travel plans, schools.
   - **Financial details:** income, salary, tax figures, balances, debts,
     account, routing, card, policy or member numbers (even partial), and
     real budgets or transactions used as sample data.
   - **Account identifiers and secrets:** usernames, account or customer IDs,
     API keys, tokens, passwords, private URLs (dashboards, shared docs,
     calendars), local file paths.
   - **Anything else** the owner would likely not want public, or that
     identifies a specific private person.

   Report every finding with a short quote and where it is, together with the
   script's flags. For each one, propose the fix (usually remove it or swap in
   an obviously fake example) and ask before changing content. If the page's
   whole purpose is private, say so and recommend not publishing it, or
   Cloudflare Access. If nothing turns up, say what you checked. This step is
   never skipped, including for `--update`.

   **Data check: what visitors enter stays with them.** Go through the
   checklist in [The browser-only data rule](#the-browser-only-data-rule),
   and fix the page if it fails. Do this for every new acorn and every update.

   **Stamp the check** once the owner has seen the result and every fix is in:
   `python3 tools/privacy.py stamp <name>`. It refuses while the pattern scan
   still flags something; for a flag the owner confirmed is meant to be public
   (say, a support email), pass it with `--accept "<flag, copied exactly>"`.
   The stamp records a fingerprint of the acorn's files and its blurb, so any
   later change, including `add_acorn.py --update`, clears or invalidates it.
   Do this before the draft is committed: the studio hides Publish, and the
   Publish workflow and pull request checks refuse, for an acorn without a
   current stamp. A draft is one tap from public, so this read is the last one
   it gets. Never stamp without doing the read.
5. **Act on the other flags.** Features of a chat app's runtime (such as
   `window.claude` on claude.ai) won't work on the open web, so tell the owner
   which part breaks. Anything it saved through the chat app has to move to
   the browser's own storage before the acorn can be stamped.
6. **Look at it once** as it will go live: `./tools/deploy.sh <name> --build-only`
   builds the acorn and the home page into `dist/`. Serve `dist/<name>/`
   (`python3 -m http.server --directory dist/<name>`) and open it in a browser
   at laptop and phone width; the build adds the floating acorn bar, so check
   it doesn't cover anything important. Glance at the home build too to see
   the new entry.
7. **Confirm before publishing.** Publishing makes the page reachable by
   anyone with the link, and a public repo lists it. If the owner's request
   already said to ship or publish this page to the gallery, that is the
   go-ahead, unless step 4 or 5 found something: then show the findings and
   ask. If the owner only asked what it would take, show `git diff --stat`,
   the privacy result and the URL it will get, and ask.
8. **Publish with a pull request.** Check how this repo deploys:
   `gh secret list --env production` (or plain `gh secret list`), or ask the
   owner. If `CLOUDFLARE_API_TOKEN` is set, merging to `main` deploys:
   1. Work on a branch off the latest `main`. A separate worktree keeps
      another checkout's work out of the way:
      ```bash
      git fetch && git worktree add -b feat/<name> ../<repo-folder>-<name> origin/main
      ```
      Build there (steps 3 to 6) or copy the built `site/<name>/` in.
   2. Commit, push and open the pull request with a conventional-commit
      title: `feat: add the <name> acorn` for a new one,
      `feat(<name>): <what changed>` or `fix(<name>): ...` for an update.
   3. Wait for the checks (`gh pr checks <number> --watch`). If a check fails,
      fix it and push again, or stop and tell the owner why.
   4. Merge when the owner has said to (a request to "ship it" counts):
      `gh pr merge <number> --squash --delete-branch`.
   5. Watch the Deploy run on `main` (`gh run list --workflow deploy.yml`,
      then `gh run watch <id> --exit-status`). If it fails, read the log
      (`gh run view <id> --log-failed`) and report the error; don't fall back
      to a local deploy without asking.
   6. For a published acorn, load the live URL and confirm the change is
      there. For a draft, there is no public URL: it's in the studio.
   7. Remove the worktree. Tell the owner it is merged, with the pull request
      link, and either the live URLs or, for a draft, the studio link and that
      pressing Publish there makes it public.

   Without the secret, deploy from your own computer instead, after a yes.
   One command deploys the acorn, then the home page:
   ```bash
   git add site && git commit -m "feat: add the <name> acorn" && ./tools/deploy.sh <name>
   ```
   (`deploy.sh` refuses a draft by name; for a draft run `./tools/deploy.sh --home`,
   which refreshes the studio.) Push only if the owner asks. Report the live
   URLs.

   `gh` is the GitHub CLI. Without it, do the same in the GitHub web UI: open
   the pull request, wait for its checks, merge it, and watch **Actions**,
   **Deploy**.

## Shipping a change to an existing acorn

**Develop outside the repo.** When the owner starts changing an acorn, begin
from the repo: copy the page from `site/<name>/index.html` on `origin/main`
into a local working file (not a temporary folder that can be wiped), and
take out what the build added (the `<head>` wrapper, and the acorn bar if
present) so it is the bare page again. Make the changes there, or in the chat
tool the page came from (in Claude Code, publish it back to the acorn's
claude.ai artifact so the owner can preview it). Don't ship anything yet.

**Ship when the owner says so** ("ship it", "deploy it"):

1. On a branch off the latest `main` (step 8.1), re-import the working file with
   `python3 tools/add_acorn.py <working file> <name> --title "<Title>" --update`
   and the same `--short` and `--color` as before. This retakes the gallery screenshot, so
   check `preview.jpg` still looks right.
2. Check `git diff`: it should hold only the changes made this round. If it
   drops or reverts something that is on `main` (someone else changed the
   repo meanwhile), merge that back into the working file and re-import
   before going on.
3. Do the privacy read (step 4) on the changed parts, and stamp again.
4. Publish with step 8: pull request, checks, merge, Deploy run, live check,
   report.

## Rules

- Anyone with the link can open an acorn. Private content gets Cloudflare
  Access (set up by the owner in the dashboard) or stays unpublished.
- An acorn keeps visitors' data in their own browser and sends it nowhere
  ([the rule](#the-browser-only-data-rule)).
- Never put data a page saved (localStorage) or secrets into the repo.
- Deploying from your own computer needs `npx wrangler@<version> login`, which
  the owner runs once.
- To take an acorn down, after asking: `npx wrangler@<version> delete --name <name>`,
  remove `site/<name>/`, commit, and run `./tools/deploy.sh --home` so the
  gallery stops listing it.
