#!/usr/bin/env python3
"""Make an acorn an app people can install and open offline, or turn that off again.

  python3 tools/pwa.py show                  # the acorns that are apps
  python3 tools/pwa.py on NAME
  python3 tools/pwa.py off NAME
  python3 tools/pwa.py title "TITLE"         # what the App workflow runs

The setting is "pwa": true in site/NAME/acorn.json. The build (tools/build.py)
then adds PNG icons and an offline worker (gallery/acorn-sw.js) to that acorn at its
own address. A draft can have the setting, but it does nothing until the draft is
published: the studio never keeps offline copies, because they would outlast
signing out. Unlisted acorns work like any other.

The setting isn't part of the privacy stamp (tools/privacy.py): it only adds the
gallery's own files, so changing it needs no new check.

`title` reads the issue titles the studio's buttons fill in: "Turn on app for
NAME" and "Turn off app for NAME".
"""
import argparse, json, re, sys

import build

NAME = r"[a-z0-9]+(?:-[a-z0-9]+)*"


def save(name, on):
    acorn = next((a for a in build.acorns() if a["name"] == name), None)
    if not acorn:
        sys.exit(f'There\'s no acorn called "{name}", so nothing changed.')
    if on:
        why = build.app_problem(build.SITE / name)
        if why:
            sys.exit(f"{why} Nothing changed.")
    path = build.SITE / name / "acorn.json"
    meta = json.loads(path.read_text()) if path.exists() else {}
    if on:
        meta["pwa"] = True
    else:
        meta.pop("pwa", None)
    path.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n")
    if not on:
        print(f'{acorn["title"]} is a plain page again. Offline copies are removed the next time each visitor opens it online.')
    else:
        print(f'{acorn["title"]} is an app people can install and open offline'
              + ("." if acorn["published"] else ", once it's published."))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("show")
    for cmd in ("on", "off"):
        sub.add_parser(cmd).add_argument("name")
    sub.add_parser("title").add_argument("title")
    a = p.parse_args()
    if a.cmd == "show":
        print("\n".join(x["name"] for x in build.acorns() if x["pwa"]) or "No acorns are apps.")
    elif a.cmd == "title":
        m = re.fullmatch(rf"Turn (on|off) app for ({NAME})", a.title.strip())
        if not m:
            sys.exit('The title must be "Turn on app for NAME" or "Turn off app for NAME", so nothing changed.')
        save(m[2], m[1] == "on")
    else:
        save(a.name, a.cmd == "on")


if __name__ == "__main__":
    main()
