# acornjar

Small single-page tools ("acorns"), mostly built as Claude artifacts. Each
acorn is a folder `site/<name>/` deployed as its own Cloudflare Worker with
static assets, at `https://<name>.<account-subdomain>.workers.dev/`. Separate
subdomains keep each acorn's browser storage apart. `shared/` holds files
copied into every acorn (headers, robots.txt, 404 page).

## Add or update one

```bash
python3 tools/add_applet.py path/to/page.html my-applet --title "My Applet"
```

Pass `--update` to replace an existing applet. The script wraps a Claude
artifact fragment in a full page, adds `noindex` and an install manifest, and
prints a report: email addresses, phone numbers, terms from
`~/.config/applets/private-terms.txt` (kept outside this repo), unusual script
hosts, claude.ai-only features, and storage keys shared with another applet.

## Deploy

```bash
./tools/deploy.sh <name>
```

First time: `npx wrangler@4.159.0 login`. You also need a
workers.dev subdomain registered on the account. The script refuses to deploy
uncommitted changes.

## Things to know

- Anyone with a link can open an applet. Search engines are asked not to
  index them, and the root page lists nothing, but that is not access control.
  Put Cloudflare Access in front of that Worker for anything private.
- Saved data (checkmarks and so on) lives in each visitor's browser and does
  not carry over from the claude.ai copy of the same page.
