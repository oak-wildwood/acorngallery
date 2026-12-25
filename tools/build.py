#!/usr/bin/env python3
"""Build what goes live, into a folder. Used by tools/deploy.sh.

  python3 tools/build.py acorn NAME OUT     # site/NAME + shared/ + the acorn bar and the external-links script
  python3 tools/build.py home OUT           # gallery/ + shared/, listing the published acorns that aren't unlisted
  python3 tools/build.py studio OUT         # the private studio: every acorn, drafts included
  python3 tools/build.py studio OUT --locked  # a placeholder studio with no drafts in it
  python3 tools/build.py published | unlisted | drafts  # acorn names, one per line (published includes unlisted)

Settings come from gallery.json at the repo root. The home page lists every folder
in site/ whose acorn.json doesn't say "published": false, using the "name" in
its manifest.webmanifest, the "blurb" and "gathered" date in its acorn.json,
and its preview.jpg screenshot when it has one (made by tools/preview.py). Only
the screenshots of listed acorns are copied to the home page, as
previews/NAME.jpg. site/featured.json (tools/feature.py) picks the "Now showing"
acorn, with an optional end date. Drafts ("published": false) only go to the studio, which
gallery/studio-worker.js puts behind a password (see tools/deploy.sh). An unlisted acorn
("unlisted": true, set with tools/listing.py) is published at its own address like any
other, but the home page leaves it out completely: name, blurb and screenshot. An acorn
with "pwa": true (tools/pwa.py) also gets app icons and an offline worker, at its own address only.
"""
import datetime, hashlib, html, json, pathlib, re, shutil, sys, urllib.parse

import app_icons, privacy

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE, JAR, SHARED = ROOT / "site", ROOT / "gallery", ROOT / "shared"
# The acorn mark that sits inside the home page's wordmark (see wordmark())
MARK = ('<svg viewBox="-56 -62 112 170" aria-hidden="true"><path d="M-44 8C-44 60-14 92 0 104 14 92 44 60 44 8Z" fill="var(--nut)"/>'
        '<path d="M-52 0A52 44 0 0 1 52 0Z" fill="var(--cap)"/><rect x="-5" y="-60" width="10" height="20" rx="3" fill="var(--cap)"/></svg>')

# Sent with every acorn that gets its own Worker (not studio drafts), so the visitor's browser enforces the browser-only data rule
# (docs/publishing.md) even if something slipped past tools/privacy.py: no
# connections, form posts, frames, or code and images from other sites. Google Fonts is allowed.
ACORN_CSP = "; ".join([
    "default-src 'none'",
    "script-src 'self' 'unsafe-inline'",
    "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com",
    "font-src 'self' data: https://fonts.gstatic.com",
    "img-src 'self' data: blob:",
    "media-src 'self' data: blob:",
    "manifest-src 'self'",
    "connect-src 'none'",
    "form-action 'none'",
    "base-uri 'none'",
])

# An app's offline worker fetches its own copy of the acorn, which "connect-src 'none'" would block.
# This policy covers that one file; the page itself keeps the strict one above.
SW_CSP = "default-src 'none'; connect-src 'self' https://fonts.googleapis.com https://fonts.gstatic.com"

# Exceptions to the rule above, each approved by the owner. They live here, not in
# acorn.json, so adding or changing an acorn can never grant one. "connect" is the only
# address or addresses that page may call; "geolocation" lets it ask for the visitor's location (the
# browser still shows its own prompt). tools/test_privacy.py lists them too, on purpose.
EXCEPTIONS = {
    "tide-chart": {"connect": "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter https://api.weather.gov/alerts/active",
                   "geolocation": True},
}


def acorn_csp(name):
    to = EXCEPTIONS.get(name, {}).get("connect")
    return ACORN_CSP.replace("connect-src 'none'", f"connect-src {to}") if to else ACORN_CSP


def permissions(headers, name):
    """The shared Permissions-Policy line, with location allowed if the acorn has that exception."""
    line = next((x for x in headers.splitlines() if x.strip().startswith("Permissions-Policy:")), "")
    if "geolocation=()" not in line:
        sys.exit("shared/_headers must turn geolocation off in its Permissions-Policy")
    return line, line.replace("geolocation=()", "geolocation=(self)") if EXCEPTIONS.get(name, {}).get("geolocation") else line


def config():
    c = json.loads((ROOT / "gallery.json").read_text())
    c["domain"] = f'{c["subdomain"]}.workers.dev'
    c["home_url"] = f'https://{c["home"]}.{c["domain"]}/'
    c.setdefault("studio", "")
    c["studio_url"] = f'https://{c["studio"]}.{c["domain"]}/' if c["studio"] else ""
    c.setdefault("name", "The Acorn Gallery")
    return c


def wordmark(name):
    """The home page's big heading: one word per line, the acorn mark after the second-to-last
    word (after the only word for a one-word name), and a leading "The" set small."""
    words = [html.escape(w) for w in name.split()] or ["Gallery"]
    mark_at = max(len(words) - 2, 0)
    if len(words) > 2 and words[0].lower() == "the":
        mark_at = max(mark_at, 1)
    out = []
    for i, w in enumerate(words):
        if i == 0 and w.lower() == "the" and len(words) > 1:
            out.append(f'<span class="the">{w}</span>')
        else:
            out.append(f"<span>{w}{MARK if i == mark_at else ''}</span>")
    return "".join(out)


def fill(text, c, **extra):
    values = {"DOMAIN": c["domain"], "REPO": c["repo"], "HOME_URL": c["home_url"],
              "STUDIO_URL": c["studio_url"], "NAME": html.escape(c["name"]),
              "NAME_JS": listing(html.escape(c["name"])), **extra}
    for k, v in values.items():
        text = text.replace("{{" + k + "}}", v)
    return text


def fresh(out):
    out = pathlib.Path(out)
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(SHARED, out)
    return out


def acorns():
    """Every acorn in site/, newest first. Acorns without a "published" flag are published."""
    found = []
    for d in sorted(p for p in SITE.iterdir() if (p / "index.html").exists()):
        meta = {}
        if (d / "acorn.json").exists():
            meta = json.loads((d / "acorn.json").read_text())
        for flag in ("unlisted", "pwa"):
            if not isinstance(meta.get(flag, False), bool):  # "yes" or 1 must not quietly count as off
                sys.exit(f'"{flag}" in site/{d.name}/acorn.json must be true or false')
        title = d.name
        if (d / "manifest.webmanifest").exists():
            title = json.loads((d / "manifest.webmanifest").read_text()).get("name", d.name)
        a = {"name": d.name, "title": title, "blurb": meta.get("blurb", ""),
             "gathered": meta.get("gathered", ""), "published": meta.get("published", True) is not False,
             "unlisted": meta.get("unlisted", False), "pwa": meta.get("pwa", False),
             "checked": privacy.checked_on(d.name)}
        shot = d / "preview.jpg"
        if shot.exists():  # the ?v= changes with the picture, so browsers don't keep an old one
            a["preview"] = f"previews/{d.name}.jpg?v={hashlib.sha256(shot.read_bytes()).hexdigest()[:10]}"
        found.append(a)
    return sorted(found, key=lambda a: a["gathered"], reverse=True)


def published():
    """Every acorn with its own public address, unlisted ones included."""
    return [a for a in acorns() if a["published"]]


def listed():
    """The published acorns the home page shows."""
    return [a for a in published() if not a["unlisted"]]


def featured():
    """The owner's "Now showing" pick from site/featured.json, or None for the newest acorn.
    The end date is passed along, not applied: the pages check it in the browser."""
    p = SITE / "featured.json"
    if not p.exists():
        return None
    pick = json.loads(p.read_text())
    name, until = pick.get("name"), pick.get("until", "")
    if until:
        try:
            if datetime.date.fromisoformat(until).isoformat() != until:
                raise ValueError
        except (TypeError, ValueError):
            sys.exit('"until" in site/featured.json must be a date like 2026-12-31')
    if name not in [a["name"] for a in listed()]:
        print(f'site/featured.json names "{name}", which isn\'t listed in the gallery, so the newest acorn shows instead', file=sys.stderr)
        return None
    return {"name": name, "until": until}


def listing(items):
    return json.dumps(items, ensure_ascii=False, indent=1).replace("</", "<\\/")


def add_before_body_end(page, snippet):
    i = page.lower().rfind("</body>")  # the last one: a page may mention </body> in a comment
    return page[:i] + snippet + page[i:] if i >= 0 else page + snippet


def external_links():
    """The script that opens links to other sites in a new tab (gallery/external-links.html)."""
    return (JAR / "external-links.html").read_text()


def app_problem(src):
    """Why the acorn in folder src can't be an app, or ''."""
    for f in ("manifest.webmanifest", "icon.svg"):
        if not (src / f).exists():
            return f"site/{src.name}/ has no {f}, which an app needs."
    if (src / "sw.js").exists():
        return f"site/{src.name}/ has its own sw.js, which the gallery's offline worker would replace."
    if not re.search(r"""<link\b[^>]*\brel=["']?manifest\b""", (src / "index.html").read_text(), re.I):
        return f"site/{src.name}/index.html doesn't link its manifest.webmanifest, which an app needs."
    return ""


def add_app(src, out):
    """Turn the built acorn in out into an app: PNG icons, and an offline worker in sw.js."""
    why = app_problem(src)
    if why:
        sys.exit(why)
    manifest = json.loads((out / "manifest.webmanifest").read_text())
    page = (out / "index.html").read_text()
    try:
        icons = app_icons.draw((src / "icon.svg").read_bytes(), manifest.get("background_color", "#ece8dc"))
    except RuntimeError as e:  # still an offline app, just with the SVG icon only
        print(f"::warning title=App icons::{src.name} has no PNG app icons, so phones may show a plain one: {e}")
        icons = {}
    for name, png in icons.items():
        (out / name).write_bytes(png)
    if icons:
        manifest["icons"] = [
            {"src": "app-icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
            {"src": "app-icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
            {"src": "app-icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
        ] + manifest.get("icons", [])
        if not re.search(r"""\brel=["']?apple-touch-icon\b""", page, re.I):
            link = '<link rel="apple-touch-icon" href="apple-touch-icon.png">\n'
            page = re.sub(r"(?=<link\b[^>]*\brel=[\"']?manifest\b)", lambda m: link, page, count=1, flags=re.I)
        (out / "manifest.webmanifest").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    (out / "index.html").write_text(add_before_body_end(page, (JAR / "acorn-app.html").read_text()))
    # Everything the acorn serves, with "./" for the page itself: Cloudflare redirects index.html there.
    skip = {"_headers", "robots.txt", "404.html", "index.html", "sw.js"}
    files = {p.relative_to(out).as_posix(): p for p in sorted(out.rglob("*")) if p.is_file()}
    keep = [f for f in files if f not in skip and not f.endswith(".html") and not f.split("/")[-1].startswith(".")]
    worker = (JAR / "acorn-sw.js").read_text()
    h = hashlib.sha256(worker.encode())
    for f in ["index.html", *keep]:
        h.update(f.encode() + b"\0" + files[f].read_bytes() + b"\0")
    urls = ["./", *(urllib.parse.quote(f) for f in keep)]
    (out / "sw.js").write_text(worker.replace("{{VERSION}}", json.dumps(h.hexdigest()[:12])).replace("{{FILES}}", json.dumps(urls)))


def build_acorn(name, out, c):
    if name in (c["home"], c["studio"]):
        sys.exit(f'"{name}" is the home page\'s or the studio\'s Worker name in gallery.json; pick another acorn name')
    src = SITE / name
    if not (src / "index.html").exists():
        sys.exit(f"No site/{name}/index.html")
    out = fresh(out)
    shutil.copytree(src, out, dirs_exist_ok=True, ignore=shutil.ignore_patterns("acorn.json", "preview.jpg"))
    page = (out / "index.html").read_text()
    bar = fill((JAR / "acorn-bar.html").read_text(), c)
    page = add_before_body_end(page, external_links() + bar)
    (out / "index.html").write_text(page)
    headers = (out / "_headers").read_text()
    if not headers.startswith("/*\n"):
        sys.exit("shared/_headers must start with the /* rule, which gets each acorn's Content-Security-Policy")
    headers = headers.replace(*permissions(headers, name))
    app = next(a["pwa"] for a in acorns() if a["name"] == name)
    csp = acorn_csp(name) + ("; worker-src 'self'" if app else "")
    headers = headers.replace("/*\n", f"/*\n  Content-Security-Policy: {csp}\n", 1)
    if app:
        add_app(src, out)
        # "!" drops the page's policy for this file; without it Cloudflare would send both
        headers = headers.rstrip("\n") + f"\n\n/sw.js\n  ! Content-Security-Policy\n  Content-Security-Policy: {SW_CSP}\n"
    elif not (out / "sw.js").exists():  # cleans up after an acorn that used to be an app
        shutil.copyfile(JAR / "acorn-sw-off.js", out / "sw.js")
    (out / "_headers").write_text(headers)
    print(f"Built acorn {name}{' (app)' if app else ''} -> {out.relative_to(ROOT)}")


def build_home(out, c):
    out = fresh(out)
    shutil.copytree(JAR, out, dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("acorn-*", "external-links.html", "studio*"))
    shown = listed()  # never drafts or unlisted acorns: their screenshots and names stay out of the public home
    for a in shown:  # only listed acorns' screenshots go public
        if "preview" in a:
            (out / "previews").mkdir(exist_ok=True)
            shutil.copyfile(SITE / a["name"] / "preview.jpg", out / "previews" / f'{a["name"]}.jpg')
    items = [{k: v for k, v in a.items() if k not in ("published", "unlisted", "pwa")} for a in shown]
    (out / "index.html").write_text(fill((out / "index.html").read_text(), c, ACORNS=listing(items), FEATURED=listing(featured()),
                                         WORDMARK=wordmark(c["name"])))
    (out / "manifest.webmanifest").write_text(fill((out / "manifest.webmanifest").read_text(), c,
        NAME=json.dumps(c["name"], ensure_ascii=False),
        SHORT_NAME=json.dumps(c.get("short_name") or c["name"], ensure_ascii=False)))
    print(f'Built home ({len(items)} listed) -> {out.relative_to(ROOT)}')


def build_studio(out, c, locked=False):
    """The owner's private gallery: drafts at /<name>/, links to published acorns, Publish buttons."""
    if not c["studio"]:
        sys.exit('No "studio" Worker name in gallery.json')
    out = fresh(out)
    for f in ("favicon.svg", "icon.svg", "apple-touch-icon.png"):
        if (JAR / f).exists():
            shutil.copy(JAR / f, out / f)
    if (JAR / "fonts").exists():  # the gallery's fonts; the sign-in page may load these without a session
        shutil.copytree(JAR / "fonts", out / "fonts")
    if locked:
        (out / "index.html").write_text(fill((JAR / "studio-locked.html").read_text(), c))
        print(f"Built a locked studio (no drafts) -> {out.relative_to(ROOT)}")
        return
    items = acorns()
    for a in items:
        if not a["published"]:
            shutil.copytree(SITE / a["name"], out / a["name"], ignore=shutil.ignore_patterns("acorn.json"))
            draft = out / a["name"] / "index.html"
            draft.write_text(add_before_body_end(draft.read_text(), external_links()))
            headers = (out / "_headers").read_text()
            shared, own = permissions(headers, a["name"])
            if own != shared:  # "!" drops the shared line for this draft's folder, so its preview can ask for location too
                (out / "_headers").write_text(headers.rstrip("\n") + f'\n\n/{a["name"]}/*\n  ! Permissions-Policy\n{own}\n')
        if "preview" in a:  # every acorn's screenshot, drafts too; the studio is behind its password
            (out / "previews").mkdir(exist_ok=True)
            shutil.copyfile(SITE / a["name"] / "preview.jpg", out / "previews" / f'{a["name"]}.jpg')
    (out / "index.html").write_text(fill((JAR / "studio.html").read_text(), c, ACORNS=listing(items),
                                         FEATURED=listing(featured())))
    drafts = sum(not a["published"] for a in items)
    unlisted = sum(a["published"] and a["unlisted"] for a in items)
    print(f"Built studio ({drafts} drafts, {len(items) - drafts} published, {unlisted} of them unlisted) -> {out.relative_to(ROOT)}")


def main():
    c, a = config(), sys.argv[1:]
    if len(a) == 3 and a[0] == "acorn":
        build_acorn(a[1], ROOT / a[2], c)
    elif len(a) == 2 and a[0] == "home":
        build_home(ROOT / a[1], c)
    elif len(a) in (2, 3) and a[0] == "studio" and a[2:] in ([], ["--locked"]):
        build_studio(ROOT / a[1], c, locked=a[2:] == ["--locked"])
    elif a == ["published"]:
        print("\n".join(x["name"] for x in published()))
    elif a == ["unlisted"]:
        print("\n".join(x["name"] for x in published() if x["unlisted"]))
    elif a == ["drafts"]:
        print("\n".join(x["name"] for x in acorns() if not x["published"]))
    elif a == ["config"]:  # for deploy.sh
        print(c["home"], c["wrangler"], c["compatibility_date"], c["domain"], c["studio"] or "-")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
