#!/usr/bin/env python3
"""The privacy check an acorn must pass before it can go public.

  python3 tools/privacy.py scan NAME                 # pattern scan only
  python3 tools/privacy.py stamp NAME [--accept FLAG ...]
  python3 tools/privacy.py verify NAME               # exit 1 unless stamped and unchanged

The check has two halves. The pattern scan below catches the obvious things
(emails, phone numbers, local paths, key-shaped strings). The other half is a
careful read of the whole page for anything personal, done by whoever adds
the acorn (see step 4 of .claude/skills/publish-acorn/SKILL.md). Only after
that read, and after fixing what it found, does `stamp` record the check in
site/NAME/acorn.json:

  "checked": {"date": "2026-12-01", "sha256": "<fingerprint of the folder>",
              "accepted": ["<scan flags the reviewer decided are fine>"]}

`verify` fails when the stamp is missing, when any file in site/NAME/ changed
after it was stamped, or when the scan finds something that wasn't accepted.
The Publish workflow and pull request checks run `verify`, so a page that
skipped the check, or changed after it, can't go public. The stamp proves the
check ran on exactly these files; it can't judge the page by itself.
"""
import argparse, datetime, hashlib, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
TEXT = {".html", ".htm", ".js", ".mjs", ".css", ".json", ".webmanifest", ".svg", ".txt", ".md", ".csv"}

PATTERNS = [
    ("email address", r"[\w.+-]+@[\w-]+(?:\.[\w-]+)*\.[a-z]{2,}"),
    ("phone-like number", r"\(?\b\d{3}\)?[-. ]\d{3}[-. ]\d{4}\b"),
    ("local file path", r"(?:/Users/|/home/)[\w.-]+|[A-Za-z]:\\Users\\[\w.-]+"),
    ("key- or token-shaped string",
     r"\b(?:sk-[A-Za-z0-9_-]{16,}|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_\w{20,}|AKIA[0-9A-Z]{16}"
     r"|xox[abpr]-[A-Za-z0-9-]{10,}|AIza[0-9A-Za-z_-]{30,})"),
    ("secret-looking assignment",
     r"""(?i)\b(?:api[_-]?key|secret|token|password|passwd)\b["']?\s*[:=]\s*["'][^"'\s]{8,}["']"""),
]


def files(name):
    d = SITE / name
    return sorted(p for p in d.rglob("*") if p.is_file() and p.name != "acorn.json")


def fingerprint(name):
    """One hash over every file in site/NAME/ except acorn.json (names and contents)."""
    h = hashlib.sha256()
    d = SITE / name
    for p in files(name):
        h.update(p.relative_to(d).as_posix().encode() + b"\0" + p.read_bytes() + b"\0")
    return h.hexdigest()


def scan_text(text, where=""):
    flags = []
    for label, rx in PATTERNS:
        for m in sorted(set(re.findall(rx, text))):
            flags.append(f"{label}: {m}" + (f" ({where})" if where else ""))
    return flags


def scan(name):
    d, flags = SITE / name, []
    for p in files(name):
        if p.suffix.lower() in TEXT:
            rel = p.relative_to(d).as_posix()
            flags += scan_text(p.read_text(errors="replace"), "" if rel == "index.html" else rel)
    return flags


def meta_path(name):
    return SITE / name / "acorn.json"


def load(name):
    p = meta_path(name)
    return json.loads(p.read_text()) if p.exists() else {}


def problems(name):
    """Why NAME can't go public yet; an empty list means it passed."""
    if not (SITE / name / "index.html").exists():
        return [f"there's no site/{name}/index.html"]
    stamp = load(name).get("checked")
    if not stamp:
        return ["it hasn't had its privacy check yet"]
    if stamp.get("sha256") != fingerprint(name):
        return [f"its files changed after the privacy check on {stamp.get('date', '?')}, so it needs checking again"]
    new = [f for f in scan(name) if f not in stamp.get("accepted", [])]
    return [f"the scan found something nobody accepted: {f}" for f in new]


def checked_on(name):
    """The date of a still-valid check, or ''."""
    return "" if problems(name) else load(name)["checked"].get("date", "")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("action", choices=["scan", "stamp", "verify"])
    ap.add_argument("name")
    ap.add_argument("--accept", action="append", default=[], metavar="FLAG",
                    help="a scan flag, copied exactly, that the reviewer decided is fine to publish")
    a = ap.parse_args()
    if not (SITE / a.name / "index.html").exists():
        sys.exit(f"No site/{a.name}/index.html")

    if a.action == "scan":
        flags = scan(a.name)
        print("\n".join("  - " + f for f in flags) if flags else "  Pattern scan: nothing found.")
        return
    if a.action == "verify":
        why = problems(a.name)
        if why:
            print(f"{a.name} can't go public: " + "; ".join(why) + ".")
            sys.exit(1)
        print(f"{a.name} passed its privacy check on {checked_on(a.name)}.")
        return

    flags = scan(a.name)
    unknown = [x for x in a.accept if x not in flags]
    if unknown:
        sys.exit("These --accept values don't match a current scan flag: " + "; ".join(unknown))
    left = [f for f in flags if f not in a.accept]
    if left:
        sys.exit("Fix these first, or pass each one with --accept if it's meant to be public:\n"
                 + "\n".join("  - " + f for f in left))
    meta = load(a.name)
    meta["checked"] = {"date": datetime.date.today().isoformat(), "sha256": fingerprint(a.name)}
    if a.accept:
        meta["checked"]["accepted"] = a.accept
    meta_path(a.name).write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n")
    print(f"Stamped site/{a.name}/acorn.json: privacy check passed on {meta['checked']['date']}.")


if __name__ == "__main__":
    main()
