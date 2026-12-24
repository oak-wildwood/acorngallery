#!/usr/bin/env python3
"""Choose the acorn in the home page's "Now showing" spot.

  python3 tools/feature.py show
  python3 tools/feature.py set NAME [--until YYYY-MM-DD]
  python3 tools/feature.py clear                 # back to the newest acorn
  python3 tools/feature.py title "TITLE"         # what the Feature workflow runs

The choice is saved in site/featured.json as {"name": ..., "until": ...}. "until"
is optional and is the last day the acorn is featured. The home page checks it in
the visitor's browser, so the newest acorn takes over the next day without a
deploy. No file means the newest acorn is always the one showing.

`title` reads the issue titles the studio's Save button fills in:
"Feature NAME", "Feature NAME until YYYY-MM-DD" or "Feature the newest acorn".
"""
import argparse, datetime, json, re, sys

import build

FILE = build.SITE / "featured.json"
NAME = r"[a-z0-9]+(?:-[a-z0-9]+)*"


def pretty(day):
    d = datetime.date.fromisoformat(day)
    return f"{d:%B} {d.day}, {d.year}"


def save(name, until=None):
    acorn = next((a for a in build.published() if a["name"] == name), None)
    if not acorn:
        sys.exit(f'"{name}" isn\'t a published acorn, so nothing changed.')
    if acorn["unlisted"]:
        sys.exit(f'"{name}" is unlisted, so the home page can\'t feature it. List it first. Nothing changed.')
    choice = {"name": name}
    if until:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", until):
            sys.exit("The end date must look like 2026-12-31, so nothing changed.")
        try:
            day = datetime.date.fromisoformat(until)
        except ValueError:
            sys.exit(f"{until} isn't a real date, so nothing changed.")
        # A day of slack: CI runs on UTC, where the owner's today may already be yesterday.
        if day < datetime.date.today() - datetime.timedelta(days=1):
            sys.exit(f"{until} has already passed, so nothing changed.")
        choice["until"] = until
    FILE.write_text(json.dumps(choice, indent=2) + "\n")
    print(f'{acorn["title"]} is featured' + (f" through {pretty(until)}. After that, the newest acorn takes over."
                                             if until else " until you change it."))


def clear():
    if FILE.exists():
        FILE.unlink()
    print("The newest acorn is showing.")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("show")
    s = sub.add_parser("set")
    s.add_argument("name")
    s.add_argument("--until")
    sub.add_parser("clear")
    sub.add_parser("title").add_argument("title")
    a = p.parse_args()
    if a.cmd == "show":
        print(json.dumps(build.featured()) if build.featured() else "The newest acorn is showing.")
    elif a.cmd == "set":
        save(a.name, a.until)
    elif a.cmd == "clear" or a.title.strip() == "Feature the newest acorn":
        clear()
    else:
        m = re.fullmatch(rf"Feature ({NAME})(?: until (\S+))?", a.title.strip())
        if not m:
            sys.exit('The title must be "Feature NAME", "Feature NAME until YYYY-MM-DD" or '
                     '"Feature the newest acorn", so nothing changed.')
        save(m[1], m[2])


if __name__ == "__main__":
    main()
