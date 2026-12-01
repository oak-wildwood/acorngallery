# acorns

Small single-page tools ("acorns"), mostly built as Claude artifacts, published as static assets on Cloudflare Workers (`wrangler.jsonc`, Worker name
`acornjar`). Each applet is a folder: `site/<name>/` is served at
`https://acornjar.<account-subdomain>.workers.dev/<name>/`. A custom domain can be added later.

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
./tools/deploy.sh
```

First time: `npx wrangler@4.159.0 login`. The script refuses to deploy
uncommitted changes in `site/`.

## Things to know

- Anyone with a link can open an applet. Search engines are asked not to
  index them, and the root page lists nothing, but that is not access control.
  Put Cloudflare Access in front of the Worker for anything private.
- All applets share one origin, so browser storage is shared too. Give each
  applet its own storage key. The add script flags clashes.
- Saved data (checkmarks and so on) lives in each visitor's browser and does
  not carry over from the claude.ai copy of the same page.
