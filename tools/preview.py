#!/usr/bin/env python3
"""Take the screenshot the gallery shows for an acorn: its first screen.

  python3 tools/preview.py NAME [NAME ...]   # site/NAME/index.html -> site/NAME/preview.jpg
  python3 tools/preview.py --all             # every acorn in site/
  python3 tools/preview.py --missing         # only acorns without a preview.jpg

It opens the page in headless Chrome (or Chromium, Edge, Brave) with a fresh,
empty profile, so no saved data or sign-ins can end up in the picture, and saves
a 1100x825 JPEG of what a first-time visitor sees in light mode. No npm needed.
If Chrome isn't found, point ACORNJAR_CHROME at the browser binary.

The screenshot is public once the acorn is published (the gallery shows it), so
look at it before you commit it, like the page itself.
"""
import os, pathlib, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
WIDTH, HEIGHT = 1100, 825  # 4:3, the shape of the gallery's thumbnails

CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
    "google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "msedge",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
]


def find_browser():
    for c in [os.environ.get("ACORNJAR_CHROME")] + CANDIDATES:
        if not c:
            continue
        path = c if os.path.isabs(c) else shutil.which(c)
        if path and os.path.exists(path):
            return path
    return None


def flags(profile):
    """Chrome options shared with tools/app_icons.py: headless, with a fresh profile folder."""
    out = ["--headless=new", f"--user-data-dir={profile}", "--no-first-run",
           "--no-default-browser-check", "--disable-extensions", "--disable-sync"]
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        out.append("--no-sandbox")  # Chrome refuses to run as root otherwise (containers, CI)
    return out


def shoot(name, browser=None):
    """Write site/NAME/preview.jpg. Returns the path, or raises RuntimeError."""
    page = SITE / name / "index.html"
    if not page.exists():
        raise RuntimeError(f"No site/{name}/index.html")
    browser = browser or find_browser()
    if not browser:
        raise RuntimeError("No Chrome or Chromium found; install Chrome or set ACORNJAR_CHROME to its binary")
    out = SITE / name / "preview.jpg"
    with tempfile.TemporaryDirectory() as profile:
        shot = pathlib.Path(profile) / "shot.jpeg"
        cmd = [browser, *flags(profile),
               "--hide-scrollbars", "--mute-audio", "--force-device-scale-factor=1",
               f"--window-size={WIDTH},{HEIGHT}", "--virtual-time-budget=4000",
               f"--screenshot={shot}", page.resolve().as_uri()]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
        if not shot.exists() or shot.stat().st_size == 0:
            raise RuntimeError(f"Chrome didn't write a screenshot for {name}:\n{r.stderr[-800:]}")
        shutil.copyfile(shot, out)
    return out


def main():
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        sys.exit(__doc__)
    every = sorted(p.name for p in SITE.iterdir() if (p / "index.html").exists())
    if args == ["--all"]:
        names = every
    elif args == ["--missing"]:
        names = [n for n in every if not (SITE / n / "preview.jpg").exists()]
    else:
        names = args
    browser = find_browser()
    failed = False
    for n in names:
        try:
            out = shoot(n, browser)
            print(f"Wrote {out.relative_to(ROOT)} ({out.stat().st_size // 1024} KB). Look at it before committing.")
        except (RuntimeError, subprocess.TimeoutExpired) as e:
            print(f"{n}: {e}", file=sys.stderr)
            failed = True
    if not names:
        print("Every acorn already has a preview.jpg.")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
