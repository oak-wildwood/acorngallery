#!/usr/bin/env python3
"""Is the studio behind Cloudflare Access? Used by tools/deploy.sh before it
deploys drafts.

  python3 tools/studio_access.py    # exit 0 and print "protected", or exit 1 and say why not

Drafts only ever go to the studio Worker, and only once a request without a
login is turned away to Cloudflare's sign-in page. Until then, deploy.sh puts
up a locked placeholder with no drafts in it, so a missing or switched-off
Access setting can never expose a draft.
"""
import os, sys, urllib.error, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import config  # noqa: E402


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def check(url):
    req = urllib.request.Request(url, headers={"User-Agent": "acornjar-deploy"})
    try:
        r = urllib.request.build_opener(NoRedirect).open(req, timeout=20)
        return False, f"{url} answers {r.status} without asking anyone to sign in"
    except urllib.error.HTTPError as e:
        where = e.headers.get("Location", "")
        if e.code in (301, 302, 303, 307, 308) and ".cloudflareaccess.com/" in where:
            return True, "protected"
        if e.code == 404:
            return False, f"{url} doesn't exist yet"
        return False, f"{url} answers {e.code} {where}".strip()
    except (urllib.error.URLError, OSError) as e:
        return False, f"couldn't reach {url}: {e}"


def main():
    c = config()
    if not c["studio"]:
        sys.exit('No "studio" Worker name in jar.json')
    ok, why = check(c["studio_url"])
    print(why)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
