#!/usr/bin/env python3
"""Build what goes live, into a folder. Used by tools/deploy.sh.

  python3 tools/build.py acorn NAME OUT   # site/NAME + shared/ + the acorn bar
  python3 tools/build.py home OUT         # jar/ + shared/, with the acorn list filled in

Settings come from jar.json at the repo root. The home page lists every folder
in site/, using the "name" in its manifest.webmanifest and the "blurb" and
"gathered" date in its acorn.json.
"""
import json, pathlib, shutil, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE, JAR, SHARED = ROOT / "site", ROOT / "jar", ROOT / "shared"


def config():
    c = json.loads((ROOT / "jar.json").read_text())
    c["domain"] = f'{c["subdomain"]}.workers.dev'
    c["home_url"] = f'https://{c["home"]}.{c["domain"]}/'
    return c


def fill(text, c, **extra):
    values = {"DOMAIN": c["domain"], "REPO": c["repo"], "HOME_URL": c["home_url"], **extra}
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
    """Every acorn in site/, newest first, as the home page wants them."""
    found = []
    for d in sorted(p for p in SITE.iterdir() if (p / "index.html").exists()):
        meta = {}
        if (d / "acorn.json").exists():
            meta = json.loads((d / "acorn.json").read_text())
        title = d.name
        if (d / "manifest.webmanifest").exists():
            title = json.loads((d / "manifest.webmanifest").read_text()).get("name", d.name)
        found.append({"name": d.name, "title": title,
                      "blurb": meta.get("blurb", ""), "gathered": meta.get("gathered", "")})
    return sorted(found, key=lambda a: a["gathered"], reverse=True)


def build_acorn(name, out, c):
    if name == c["home"]:
        sys.exit(f'"{name}" is the home page\'s Worker name in jar.json; pick another acorn name')
    src = SITE / name
    if not (src / "index.html").exists():
        sys.exit(f"No site/{name}/index.html")
    out = fresh(out)
    shutil.copytree(src, out, dirs_exist_ok=True, ignore=shutil.ignore_patterns("acorn.json"))
    page = (out / "index.html").read_text()
    bar = fill((JAR / "acorn-bar.html").read_text(), c)
    i = page.lower().rfind("</body>")  # the last one: a page may mention </body> in a comment
    page = page[:i] + bar + page[i:] if i >= 0 else page + bar
    (out / "index.html").write_text(page)
    print(f"Built acorn {name} -> {out.relative_to(ROOT)}")


def build_home(out, c):
    out = fresh(out)
    shutil.copytree(JAR, out, dirs_exist_ok=True, ignore=shutil.ignore_patterns("acorn-bar.html"))
    listing = json.dumps(acorns(), ensure_ascii=False, indent=1).replace("</", "<\\/")
    (out / "index.html").write_text(fill((out / "index.html").read_text(), c, ACORNS=listing))
    print(f'Built home ({len(acorns())} acorns) -> {out.relative_to(ROOT)}')


def main():
    c = config()
    if len(sys.argv) == 4 and sys.argv[1] == "acorn":
        build_acorn(sys.argv[2], ROOT / sys.argv[3], c)
    elif len(sys.argv) == 3 and sys.argv[1] == "home":
        build_home(ROOT / sys.argv[2], c)
    elif len(sys.argv) == 2 and sys.argv[1] == "config":  # for deploy.sh
        print(c["home"], c["wrangler"], c["compatibility_date"], c["domain"])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
