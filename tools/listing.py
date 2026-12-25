#!/usr/bin/env python3
"""List a published acorn on the home page, or take it off without taking it down.

  python3 tools/listing.py show                  # the unlisted acorns
  python3 tools/listing.py unlist NAME
  python3 tools/listing.py list NAME
  python3 tools/listing.py title "TITLE"         # what the Listing workflow runs

An unlisted acorn keeps its own address, and anyone with the link can open it. The
home page doesn't mention it, and it can't be the featured acorn. It isn't
private: the repo still has its folder, and a public repo shows it to anyone.

The setting is "unlisted": true in site/NAME/acorn.json. It isn't part of the
privacy stamp (tools/privacy.py), so changing it needs no new check.

`title` reads the issue titles the studio's buttons fill in: "Unlist NAME" and
"List NAME".
"""
import argparse, json, re, sys

import build

NAME = r"[a-z0-9]+(?:-[a-z0-9]+)*"


def save(name, unlisted):
    acorn = next((a for a in build.published() if a["name"] == name), None)
    if not acorn:
        sys.exit(f'"{name}" isn\'t a published acorn, so nothing changed.')
    featured = build.featured()
    path = build.SITE / name / "acorn.json"
    meta = json.loads(path.read_text()) if path.exists() else {}
    if unlisted:
        meta["unlisted"] = True
    else:
        meta.pop("unlisted", None)
    path.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n")
    if not unlisted:
        print(f'{acorn["title"]} is listed on the home page.')
    else:
        print(f'{acorn["title"]} is unlisted. Its own address still works, but the home page doesn\'t show it.'
              + (" It was the featured acorn, so the newest listed one shows instead."
                 if featured and featured["name"] == name else ""))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("show")
    for cmd in ("list", "unlist"):
        sub.add_parser(cmd).add_argument("name")
    sub.add_parser("title").add_argument("title")
    a = p.parse_args()
    if a.cmd == "show":
        print("\n".join(x["name"] for x in build.published() if x["unlisted"]) or "No unlisted acorns.")
    elif a.cmd == "title":
        m = re.fullmatch(rf"(List|Unlist) ({NAME})", a.title.strip())
        if not m:
            sys.exit('The title must be "List NAME" or "Unlist NAME", so nothing changed.')
        save(m[2], m[1] == "Unlist")
    else:
        save(a.name, a.cmd == "unlist")


if __name__ == "__main__":
    main()
