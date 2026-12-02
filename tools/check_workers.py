#!/usr/bin/env python3
"""Safety checks before CI deploys acorns. Used by .github/workflows/deploy.yml.

  python3 tools/check_workers.py NAME...

Needs CLOUDFLARE_API_TOKEN and CLOUDFLARE_ACCOUNT_ID in the environment.

1. Refuses to deploy an acorn whose name is already taken by a Worker on the
   account that isn't this gallery's: deploying would silently replace it. A Worker
   counts as the gallery's when the live home page lists it, or its page carries
   the acorn bar. ACORNJAR_ADOPT="name ..." overrides this for names you have
   checked by hand (the workflow's "Run workflow" button takes it as input).
   The studio's name (gallery.json "studio") gets the same check; the studio counts
   as this project's when its responses carry the X-Acornjar: studio header
   (gallery/studio-worker.js) or its page carries the studio marker.
2. Warns about acorns removed from site/, or turned back into drafts, whose
   Worker is still live. Nothing deletes Workers automatically; delete them
   from the Cloudflare dashboard.
"""
import json, os, re, subprocess, sys, urllib.error, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import ROOT, acorns, config  # noqa: E402

NAME = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")


def get(url, headers=None):
    req = urllib.request.Request(url, headers={"User-Agent": "acorngallery-deploy", **(headers or {})})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read().decode("utf-8", "replace")


def studio_header(url):
    """True when the Worker at url answers with gallery/studio-worker.js's marker, even on a 401."""
    req = urllib.request.Request(url, headers={"User-Agent": "acorngallery-deploy"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.headers.get("X-Acornjar") == "studio"
    except urllib.error.HTTPError as e:
        return e.headers.get("X-Acornjar") == "studio"
    except (urllib.error.URLError, OSError):
        return False


def page(url):
    try:
        return get(url)
    except (urllib.error.URLError, OSError):
        return ""


def workers():
    token, account = os.environ["CLOUDFLARE_API_TOKEN"], os.environ["CLOUDFLARE_ACCOUNT_ID"]
    body = json.loads(get(f"https://api.cloudflare.com/client/v4/accounts/{account}/workers/scripts",
                          {"Authorization": f"Bearer {token}"}))
    if not body.get("success"):
        sys.exit(f"Could not list Workers: {body.get('errors')}")
    return {w["id"] for w in body["result"]}


def removed_acorns():
    out = subprocess.run(["git", "log", "--no-renames", "--diff-filter=D", "--name-only", "--format=", "--",
                          "site/*/index.html"], cwd=ROOT, capture_output=True, text=True, check=True)
    names = {p.split("/")[1] for p in out.stdout.split() if p.count("/") == 2}
    return sorted(n for n in names if not (ROOT / "site" / n / "index.html").exists())


def main():
    names, c = sys.argv[1:], config()
    adopt = set(re.split(r"[\s,]+", os.environ.get("ACORNJAR_ADOPT", "").strip())) - {""}
    errors = []
    for n in names:
        if not NAME.fullmatch(n):
            errors.append(f"site/{n}: acorn names must be lowercase letters, digits and single dashes")
    live = workers()
    home = page(c["home_url"])
    for n in names:
        if n not in live or n in adopt or n == c["home"]:
            continue
        if re.search(rf'"name":\s*"{re.escape(n)}"', home) or "acorn-bar" in page(f"https://{n}.{c['domain']}/"):
            continue
        errors.append(f"{n}: a Worker with this name already exists on the account and isn't one of "
                      "this gallery's acorns, so deploying would replace it. Rename the acorn, or if that "
                      f"Worker really is this acorn, use Run workflow with adopt: {n}")
    studio = c["studio"]
    if studio and studio in live and studio not in adopt and not studio_header(c["studio_url"]) \
            and 'content="studio"' not in page(c["studio_url"]):
        errors.append(f"{studio}: a Worker with this name already exists on the account and isn't this "
                      "gallery's studio. Change \"studio\" in gallery.json, or if it really is the studio, use "
                      f"Run workflow with adopt: {studio}")
    for a in acorns():
        if not a["published"] and a["name"] in live:
            print(f"::warning::Acorn '{a['name']}' is a draft but its public Worker is still live at "
                  f"https://{a['name']}.{c['domain']}/. Delete it in the Cloudflare dashboard if it should go.")
    for n in removed_acorns():
        if n in live and n != c["home"]:  # site/home/ once held the home page itself
            print(f"::warning::Acorn '{n}' was removed from site/ but its Worker is still live at "
                  f"https://{n}.{c['domain']}/. Delete it in the Cloudflare dashboard if it should go.")
    for e in errors:
        print(f"::error::{e}")
    if errors:
        sys.exit(1)
    print(f"Checked {len(names)} acorn name(s) against {len(live)} Worker(s) on the account.")


if __name__ == "__main__":
    main()
