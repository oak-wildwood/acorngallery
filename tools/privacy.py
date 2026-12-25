#!/usr/bin/env python3
"""The privacy check an acorn must pass before it can go public.

  python3 tools/privacy.py scan NAME                 # pattern scan only
  python3 tools/privacy.py stamp NAME [--accept FLAG ...]
  python3 tools/privacy.py verify NAME [NAME ...] [--public]
                                                     # exit 1 unless stamped and unchanged

The check has two halves. The pattern scan below catches the obvious things:
personal details (emails, phone numbers, local paths, key-shaped strings), and
code that breaks the browser-only data rule (network calls, cookies, code or
images from other sites, a chat app's shared storage). What a visitor types
must stay in that visitor's own browser. The other half is a
careful read of the whole page for anything personal, done by whoever adds
the acorn (see step 4 of docs/publishing.md). Only after
that read, and after fixing what it found, does `stamp` record the check in
site/NAME/acorn.json:

  "checked": {"date": "2026-12-01", "sha256": "<fingerprint of the acorn>",
              "accepted": ["<scan flags the reviewer decided are fine>"]}

The fingerprint covers every file in site/NAME/ that git would commit, plus
the public parts of acorn.json (everything but "checked", "published",
"unlisted" and "pwa", so an edited blurb counts as a change). `verify` fails when the stamp is missing,
when the fingerprint changed, or when the scan finds something that wasn't
accepted. Pull request checks, deploys from main and the Publish workflow run
`verify`, so a page that skipped the check, or changed after it, can't go
public. `--public` leaves the matched text out of the output, for logs and
issue comments anyone can read. The stamp proves the check ran on exactly
these files; it can't judge the page by itself.
"""
import argparse, datetime, hashlib, json, os, pathlib, re, subprocess, sys

# PRIVACY_ROOT lets CI run a trusted copy of this script against a pull request's site/.
ROOT = pathlib.Path(os.environ.get("PRIVACY_ROOT") or pathlib.Path(__file__).resolve().parent.parent)
SITE = ROOT / "site"
VOLATILE = ("checked", "published", "unlisted", "pwa")  # acorn.json keys that may change without a new check

PATTERNS = [
    ("email address", r"(?i)[\w.+-]+@[\w-]+(?:\.[\w-]+)*\.[a-z]{2,}"),
    ("phone-like number", r"\(?\b\d{3}\)?[-. ]\d{3}[-. ]\d{4}\b"),
    ("local file path", r"(?<![\w/.:-])(?:~/|/Users/|/home/)[\w.-]+|\b[A-Za-z]:\\Users\\[\w.-]+"),
    ("key- or token-shaped string",
     r"\b(?:sk-[A-Za-z0-9_-]{16,}|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_\w{20,}|AKIA[0-9A-Z]{16}"
     r"|xox[abpr]-[A-Za-z0-9-]{10,}|AIza[0-9A-Za-z_-]{30,})"),
    ("secret-looking assignment",
     r"""(?i)(?:api[_-]?key|secret|token|passw(?:or)?d)\w*["']?\s*[:=]\s*["'][^"'\s]{8,}["']"""),
]

# The browser-only data rule: an acorn keeps what a visitor enters in that visitor's own
# browser (localStorage and the like) and sends it nowhere. These catch the usual ways to
# break it. Deliberately hidden code can get past patterns, so tools/build.py also sends a
# Content-Security-Policy that makes the browser refuse the connections.
# Google Fonts is the one outside host allowed: it serves styles and fonts, never code.
OUTSIDE = r"(?:https?:)?//(?!fonts\.(?:googleapis|gstatic)\.com\b(?![.@:]))[\w.-]+"
DATA_PATTERNS = [
    ("network call",
     r"\bfetch\s*\(|\b(?:window|self|globalThis)\s*\??\.\s*fetch\b|\bXMLHttpRequest\b|\bsendBeacon\b"
     r"|\bnew\s+(?:WebSocket|WebSocketStream|WebTransport|EventSource)\b|\b(?:webkit)?RTCPeerConnection\b"),
    ("form that submits to a server", r"(?i)<form\b[^<>]*\saction\s*=|\bformaction\s*="),
    ("cookie", r"\bdocument\s*\.\s*cookie\b|\bcookieStore\b"),
    ("load from another site",
     r"(?i)<(?:script|link|img|image|use|iframe|frame|source|video|audio|track|embed|object|input)\b[^<>]*?"
     r"\s(?:src|srcset|href|xlink:href|data|poster)\s*=\s*[\"']?\s*" + OUTSIDE +
     r"|\burl\(\s*[\"']?" + OUTSIDE + r"|@import\s+[\"']" + OUTSIDE +
     r"|\.src(?:set)?\s*=\s*[\"'`]" + OUTSIDE +
     r"|\b(?:from|import)\s*[\"']" + OUTSIDE),
    ("redirect to another site",
     r"(?i)<meta\b[^<>]*\burl\s*=\s*[\"']?" + OUTSIDE +
     r"|\blocation(?:\s*\.\s*href)?\s*=\s*[\"'`]" + OUTSIDE +
     r"|\blocation\s*\.\s*(?:assign|replace)\s*\(\s*[\"'`]" + OUTSIDE),
    ("dynamic code load", r"\bimport\s*\(|\bimportScripts\s*\(|\bserviceWorker\s*\.\s*register\b"),
    ("message to another page", r"\b(?:parent|opener|top)\s*\??\.\s*postMessage\b"),
    # Storage and services that chat apps give their pages; some of it is shared between people.
    ("chat app storage or service call", r"\bwindow\s*\??\.\s*storage\b|\bclaude\s*\??\.\s*(?!(?:hot|ai|com)\b)[A-Za-z]\w*"),
]


def files(name):
    """The files git would commit for site/NAME/ (tracked or new, not ignored), minus acorn.json."""
    d = SITE / name
    try:
        out = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", "."],
                             cwd=d, capture_output=True, check=True).stdout
        found = [d / p for p in out.decode().split("\0") if p]
    except (OSError, subprocess.CalledProcessError):  # not a git checkout
        found = [p for p in d.rglob("*") if p.is_file() and p.name != ".DS_Store"]
    return sorted(p for p in found if p.is_file() and p.relative_to(d).as_posix() != "acorn.json")


def load(name):
    p = SITE / name / "acorn.json"
    return json.loads(p.read_text()) if p.exists() else {}


def public_meta(name):
    return json.dumps({k: v for k, v in load(name).items() if k not in VOLATILE}, sort_keys=True, ensure_ascii=False)


def fingerprint(name):
    """One hash over the acorn's files (names and contents, line endings normalized) and its public metadata."""
    h = hashlib.sha256()
    d = SITE / name
    for p in files(name):
        h.update(p.relative_to(d).as_posix().encode() + b"\0" + p.read_bytes().replace(b"\r\n", b"\n") + b"\0")
    h.update(b"acorn.json\0" + public_meta(name).encode())
    return h.hexdigest()


def near_at(text):
    """The text with every word that doesn't touch an "@" blanked out. An email address can't be in
    those, and the email pattern takes minutes on a page with big embedded pictures without this."""
    def keep(m):
        return m[0] if text[m.end():m.end() + 1] == "@" or text[max(m.start() - 1, 0):m.start()] == "@" else " "
    return re.sub(r"[\w.+-]+", keep, text)


def scan_text(text, where=""):
    flags = []
    for label, rx in PATTERNS + DATA_PATTERNS:
        searched = near_at(text) if label == "email address" else text
        for m in sorted({" ".join(m.split()) for m in re.findall(rx, searched)}):
            flags.append(f"{label}: {m}" + (f" ({where})" if where else ""))
    return flags


def scan(name):
    d, flags = SITE / name, []
    for p in files(name):
        try:
            text = p.read_bytes().decode("utf-8")
        except UnicodeDecodeError:  # images and other binary files
            continue
        rel = p.relative_to(d).as_posix()
        flags += scan_text(text, "" if rel == "index.html" else rel)
    return flags + scan_text(public_meta(name), "acorn.json")


def redact(flag):
    """'email address: x@y.z (data.json)' -> 'an email address (data.json)'."""
    label, _, rest = flag.partition(": ")
    where = re.search(r" \(([^()]*)\)$", rest)
    article = "an" if label[0] in "aeiou" else "a"
    return f"{article} {label} in {where.group(1) if where else 'index.html'}"


def stamp_of(name):
    s = load(name).get("checked")
    return s if isinstance(s, dict) else None


def problems(name, public=False):
    """Why NAME can't go public yet; an empty list means it passed."""
    if not (SITE / name / "index.html").exists():
        return [f"there's no site/{name}/index.html"]
    stamp = stamp_of(name)
    if not stamp:
        return ["it hasn't had its privacy check yet"]
    if stamp.get("sha256") != fingerprint(name):
        return [f"it changed after the privacy check on {stamp.get('date', '?')}, so it needs checking again"]
    new = [f for f in scan(name) if f not in stamp.get("accepted", [])]
    return [f"the scan found {redact(f) if public else f}, which nobody accepted" for f in new]


def checked_on(name):
    """The date of a still-valid check, or ''."""
    return "" if problems(name) else str(stamp_of(name).get("date", ""))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("action", choices=["scan", "stamp", "verify"])
    ap.add_argument("names", nargs="+", metavar="NAME")
    ap.add_argument("--accept", action="append", default=[], metavar="FLAG",
                    help="a scan flag, copied exactly, that the reviewer decided is fine to publish")
    ap.add_argument("--public", action="store_true", help="verify: don't print what a flag matched")
    a = ap.parse_args()

    if a.action == "verify":
        failed = False
        for name in a.names:
            why = problems(name, a.public)
            if why:
                failed = True
                print(f"{name} can't go public: " + "; ".join(why) + ".")
            else:
                print(f"{name} passed its privacy check on {checked_on(name)}.")
        sys.exit(1 if failed else 0)

    if len(a.names) != 1:
        sys.exit(f"{a.action} takes one acorn name")
    name = a.names[0]
    if not (SITE / name / "index.html").exists():
        sys.exit(f"No site/{name}/index.html")
    if a.action == "scan":
        flags = scan(name)
        print("\n".join("  - " + f for f in flags) if flags else "  Pattern scan: nothing found.")
        return

    flags = scan(name)
    unknown = [x for x in a.accept if x not in flags]
    if unknown:
        sys.exit("These --accept values don't match a current scan flag: " + "; ".join(unknown))
    left = [f for f in flags if f not in a.accept]
    if left:
        sys.exit("Fix these first, or pass each one with --accept if it's meant to be public\n(or, for a data rule flag, if it's a false alarm):\n"
                 + "\n".join("  - " + f for f in left))
    meta = load(name)
    meta["checked"] = {"date": datetime.date.today().isoformat(), "sha256": fingerprint(name)}
    if a.accept:
        meta["checked"]["accepted"] = a.accept
    (SITE / name / "acorn.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n")
    print(f"Stamped site/{name}/acorn.json: privacy check passed on {meta['checked']['date']}.")


if __name__ == "__main__":
    main()
