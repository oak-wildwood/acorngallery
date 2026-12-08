#!/usr/bin/env python3
"""Turn a single-page HTML app (a Claude artifact fragment or a full page)
into site/<name>/ ready to deploy.

  python3 tools/add_acorn.py SOURCE.html NAME --title "Shown Name" --blurb "One line for the gallery" [--update]
  python3 tools/add_acorn.py site/NAME/index.html NAME --report-only

It wraps fragments in a full HTML document, adds noindex and an install
manifest, takes the screenshot the gallery shows (tools/preview.py; skipped
with a note if Chrome isn't installed), and prints a privacy and portability
report. It never deploys, and it clears any earlier privacy stamp (see
tools/privacy.py), since the page changed.
A new acorn starts as a draft ("published": false in acorn.json), which only
the private studio shows; pass --publish to make it public right away.
"""
import argparse, datetime, html, json, pathlib, re, sys

import privacy

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
ALLOWED_HOSTS = {"fonts.googleapis.com", "fonts.gstatic.com", "cdnjs.cloudflare.com",
                 "cdn.jsdelivr.net", "unpkg.com"}

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="robots" content="noindex,nofollow">
<meta name="referrer" content="no-referrer">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icon.svg" type="image/svg+xml">
<style>body{{margin:0}}[hidden]{{display:none!important}}img{{max-width:100%}}</style>
</head>
<body>
{body}
</body>
</html>
"""

ICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">
<rect width="512" height="512" rx="96" fill="{bg}"/>
<text x="256" y="340" font-family="Georgia,serif" font-size="280" font-weight="700"
 text-anchor="middle" fill="{fg}">{letter}</text>
</svg>
"""


def same_tab_links(page):
    """Links to other sites that don't say target="_blank" rel="noopener noreferrer".
    The build makes them open a new tab anyway (gallery/external-links.html); this asks
    for the page itself to say so, so it behaves the same anywhere it runs."""
    found = []
    for tag in re.findall(r"<a\b[^>]*>", page, re.I):
        href = re.search(r"""\bhref\s*=\s*["']?(https?://[^"'\s>]+)""", tag, re.I)
        if not href or re.search(r"\bdata-same-tab\b", tag, re.I):
            continue
        target = re.search(r"""\btarget\s*=\s*["']?([^"'\s>]+)""", tag, re.I)
        rel = re.search(r"""\brel\s*=\s*["']([^"']*)""", tag, re.I)
        rels = set(rel.group(1).lower().split()) if rel else set()
        if not target or target.group(1) != "_blank" or not {"noopener", "noreferrer"} <= rels:
            found.append(href.group(1))
    return found


def report(name, page):
    """Print what a human should look at before this goes on the web."""
    flags = privacy.scan_text(page)
    hosts = set(re.findall(r'(?:src|href)="https://([^/"]+)', page))
    for h in sorted(hosts):
        kind = "loads" if re.search(rf'src="https://{re.escape(h)}', page) or \
            re.search(rf'<link[^>]+href="https://{re.escape(h)}', page) else "links to"
        if kind == "loads" and h not in ALLOWED_HOSTS:
            flags.append(f"loads code or styles from an unusual host: {h}")
    if "window.claude" in page or "claude.use(" in page:
        flags.append("uses claude.ai runtime features, which will not work off claude.ai")
    keys = set(re.findall(r"""(?:KEY\s*=\s*|localStorage\.(?:get|set)Item\()['"]([^'"]+)""", page))
    others = {}
    for other in SITE.glob("*/index.html"):
        if other.parent.name == name:
            continue
        for k in re.findall(r"""(?:KEY\s*=\s*|localStorage\.(?:get|set)Item\()['"]([^'"]+)""",
                            other.read_text()):
            others[k] = other.parent.name
    for k in keys:
        if k in others:
            flags.append(f"storage key '{k}' is also used by '{others[k]}'; rename one")
    print(f"\nStorage keys: {', '.join(sorted(keys)) or 'none found'}")
    loose = same_tab_links(page)
    if loose:
        print(f'External links without target="_blank" rel="noopener noreferrer": {len(loose)}. The build opens '
              "them in a new tab anyway; add both attributes to each in the page (docs/publishing.md, step 3):")
        for u in loose[:10]:
            print("  -", u)
        if len(loose) > 10:
            print(f"  - and {len(loose) - 10} more")
    else:
        print('External links: all open in a new tab (target="_blank" rel="noopener noreferrer").')
    print("Review before deploying:" if flags else "No privacy or portability flags.")
    for f in flags:
        print("  -", f)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("source")
    ap.add_argument("name", help="URL folder, lowercase-with-dashes")
    ap.add_argument("--title", help="name shown when installed as an app (required unless --report-only)")
    ap.add_argument("--short", help="short name under the app icon (default: title)")
    ap.add_argument("--color", default="#2a251e", help="icon background color")
    ap.add_argument("--blurb", help="one sentence shown under the title on the gallery's home page")
    ap.add_argument("--update", action="store_true", help="replace an existing acorn")
    ap.add_argument("--publish", action="store_true",
                    help="mark it published (new acorns start as drafts that only the studio shows)")
    ap.add_argument("--report-only", action="store_true",
                    help="only print the report for SOURCE; for hand-built pages copied into site/<name>/ with their own manifest and icon")
    a = ap.parse_args()
    if a.report_only:
        report(a.name, pathlib.Path(a.source).expanduser().read_text())
        return
    if not a.title:
        sys.exit("--title is required")

    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", a.name):
        sys.exit("name must be lowercase letters, digits and single dashes")
    home = json.loads((ROOT / "gallery.json").read_text())["home"]
    if a.name == home:
        sys.exit(f'"{home}" is the home page\'s name in gallery.json; pick another acorn name')
    out = SITE / a.name
    if out.exists() and not a.update:
        sys.exit(f"{out} already exists; pass --update to replace it")

    src = pathlib.Path(a.source).expanduser().read_text()
    if re.match(r"\s*<!doctype", src, re.I):
        page = src
        if 'name="robots"' not in page:
            page = re.sub(r"(<head[^>]*>)", r'\1\n<meta name="robots" content="noindex,nofollow">',
                          page, count=1, flags=re.I)
        if 'rel="manifest"' not in page:
            page = re.sub(r"(<head[^>]*>)", r'\1\n<link rel="manifest" href="manifest.webmanifest">'
                          '\n<link rel="icon" href="icon.svg" type="image/svg+xml">',
                          page, count=1, flags=re.I)
    else:
        # Artifact fragments start with <title>, <meta> and <link> tags; those belong in <head>.
        lead = re.match(r"(\s*(?:<title>.*?</title>|<meta\b[^>]*>|<link\b[^>]*>)\s*)+", src, re.S)
        head_tags = lead.group(0).strip() if lead else ""
        head_tags = re.sub(r'<meta name="claude:[^"]*"[^>]*>\s*', "", head_tags)
        body = src[lead.end():] if lead else src
        page = HEAD.format(body=body.strip()).replace("</head>", head_tags + "\n</head>", 1)

    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(page)
    (out / "manifest.webmanifest").write_text(json.dumps({
        "name": a.title, "short_name": a.short or a.title,
        "start_url": "./", "scope": "./", "display": "standalone",
        "background_color": a.color, "theme_color": a.color,
        "icons": [{"src": "icon.svg", "sizes": "any", "type": "image/svg+xml", "purpose": "any"}],
    }, indent=2) + "\n")
    (out / "icon.svg").write_text(ICON.format(bg=a.color, fg="#f6efdc",
                                              letter=html.escape(a.title.strip()[0].upper())))
    meta_path = out / "acorn.json"
    meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}
    if a.blurb is not None:
        meta["blurb"] = a.blurb
    meta.setdefault("blurb", "")
    meta.setdefault("gathered", datetime.date.today().isoformat())
    if a.publish:
        meta["published"] = True
    meta.setdefault("published", meta_path.exists())  # existing acorns without the flag are published
    meta.pop("checked", None)  # new files: the privacy check has to run again
    meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n")
    print(f"Wrote {out.relative_to(ROOT)}/ (index.html, manifest.webmanifest, icon.svg, acorn.json)")
    print("  Published: it goes in the gallery and gets its own address on the next deploy." if meta["published"]
          else "  Draft: only the studio shows it until you publish it.")
    if not meta["blurb"]:
        print("  No --blurb yet: the home page will show the title only.")
    try:
        from preview import shoot
        shot = shoot(a.name)
        print(f"Wrote {shot.relative_to(ROOT)}: the gallery's thumbnail. Look at it before committing; it goes public with the acorn.")
    except Exception as e:  # a missing browser shouldn't stop an import
        print(f"  No screenshot yet ({e}). The gallery draws a poster instead; run tools/preview.py {a.name} later.")
    report(a.name, page)
    print("\nNext: read the whole page for anything personal (docs/publishing.md, step 4), fix what\n"
          f"turns up, then record the check with: python3 tools/privacy.py stamp {a.name}\n"
          "Unchecked acorns can't be published.")


if __name__ == "__main__":
    main()
