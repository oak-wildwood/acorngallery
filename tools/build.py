#!/usr/bin/env python3
"""Build what goes live, into a folder. Used by tools/deploy.sh.

  python3 tools/build.py acorn NAME OUT     # site/NAME + shared/ + the acorn bar
  python3 tools/build.py home OUT           # gallery/ + shared/, listing the published acorns
  python3 tools/build.py studio OUT         # the private studio: every acorn, drafts included
  python3 tools/build.py studio OUT --locked  # a placeholder studio with no drafts in it
  python3 tools/build.py published | drafts # acorn names, one per line

Settings come from jar.json at the repo root. The home page lists every folder
in site/ whose acorn.json doesn't say "published": false, using the "name" in
its manifest.webmanifest, the "blurb" and "gathered" date in its acorn.json,
and its preview.jpg screenshot when it has one (made by tools/preview.py). Only
the screenshots of listed acorns are copied to the home page, as
previews/NAME.jpg. Drafts ("published": false) only go to the studio, which
gallery/studio-worker.js puts behind a password (see tools/deploy.sh).
"""
import hashlib, json, pathlib, shutil, sys

import privacy

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE, JAR, SHARED = ROOT / "site", ROOT / "gallery", ROOT / "shared"


def config():
    c = json.loads((ROOT / "jar.json").read_text())
    c["domain"] = f'{c["subdomain"]}.workers.dev'
    c["home_url"] = f'https://{c["home"]}.{c["domain"]}/'
    c.setdefault("studio", "")
    c["studio_url"] = f'https://{c["studio"]}.{c["domain"]}/' if c["studio"] else ""
    return c


def fill(text, c, **extra):
    values = {"DOMAIN": c["domain"], "REPO": c["repo"], "HOME_URL": c["home_url"],
              "STUDIO_URL": c["studio_url"], **extra}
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
        title = d.name
        if (d / "manifest.webmanifest").exists():
            title = json.loads((d / "manifest.webmanifest").read_text()).get("name", d.name)
        a = {"name": d.name, "title": title, "blurb": meta.get("blurb", ""),
             "gathered": meta.get("gathered", ""), "published": meta.get("published", True) is not False,
             "checked": privacy.checked_on(d.name)}
        shot = d / "preview.jpg"
        if shot.exists():  # the ?v= changes with the picture, so browsers don't keep an old one
            a["preview"] = f"previews/{d.name}.jpg?v={hashlib.sha256(shot.read_bytes()).hexdigest()[:10]}"
        found.append(a)
    return sorted(found, key=lambda a: a["gathered"], reverse=True)


def published():
    return [a for a in acorns() if a["published"]]


def listing(items):
    return json.dumps(items, ensure_ascii=False, indent=1).replace("</", "<\\/")


def build_acorn(name, out, c):
    if name in (c["home"], c["studio"]):
        sys.exit(f'"{name}" is the home page\'s or the studio\'s Worker name in jar.json; pick another acorn name')
    src = SITE / name
    if not (src / "index.html").exists():
        sys.exit(f"No site/{name}/index.html")
    out = fresh(out)
    shutil.copytree(src, out, dirs_exist_ok=True, ignore=shutil.ignore_patterns("acorn.json", "preview.jpg"))
    page = (out / "index.html").read_text()
    bar = fill((JAR / "acorn-bar.html").read_text(), c)
    i = page.lower().rfind("</body>")  # the last one: a page may mention </body> in a comment
    page = page[:i] + bar + page[i:] if i >= 0 else page + bar
    (out / "index.html").write_text(page)
    print(f"Built acorn {name} -> {out.relative_to(ROOT)}")


def build_home(out, c):
    out = fresh(out)
    shutil.copytree(JAR, out, dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("acorn-bar.html", "studio*"))
    listed = published()  # never drafts: their screenshots and names stay out of the public home
    for a in listed:  # only listed acorns' screenshots go public
        if "preview" in a:
            (out / "previews").mkdir(exist_ok=True)
            shutil.copyfile(SITE / a["name"] / "preview.jpg", out / "previews" / f'{a["name"]}.jpg')
    items = [{k: v for k, v in a.items() if k != "published"} for a in listed]
    (out / "index.html").write_text(fill((out / "index.html").read_text(), c, ACORNS=listing(items)))
    print(f'Built home ({len(items)} published) -> {out.relative_to(ROOT)}')


def build_studio(out, c, locked=False):
    """The owner's private gallery: drafts at /<name>/, links to published acorns, Publish buttons."""
    if not c["studio"]:
        sys.exit('No "studio" Worker name in jar.json')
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
        if "preview" in a:  # every acorn's screenshot, drafts too; the studio is behind its password
            (out / "previews").mkdir(exist_ok=True)
            shutil.copyfile(SITE / a["name"] / "preview.jpg", out / "previews" / f'{a["name"]}.jpg')
    (out / "index.html").write_text(fill((JAR / "studio.html").read_text(), c, ACORNS=listing(items)))
    drafts = sum(not a["published"] for a in items)
    print(f"Built studio ({drafts} drafts, {len(items) - drafts} published) -> {out.relative_to(ROOT)}")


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
    elif a == ["drafts"]:
        print("\n".join(x["name"] for x in acorns() if not x["published"]))
    elif a == ["config"]:  # for deploy.sh
        print(c["home"], c["wrangler"], c["compatibility_date"], c["domain"], c["studio"] or "-")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
