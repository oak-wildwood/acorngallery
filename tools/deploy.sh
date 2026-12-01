#!/usr/bin/env bash
# Deploy one acorn as its own Worker: ./tools/deploy.sh <name>
# Preview exactly what would go live, without deploying: ./tools/deploy.sh <name> --build-only
# It goes live at https://<name>.<account-subdomain>.workers.dev/
# First time only: npx wrangler@4.169.1 login, and register a workers.dev subdomain.
set -euo pipefail
cd "$(dirname "$0")/.."
NAME="${1:?Usage: ./tools/deploy.sh <name>   (a folder in site/)}"
[ -d "site/$NAME" ] || { echo "No site/$NAME folder." >&2; exit 1; }
if [ -n "$(git status --porcelain "site/$NAME" shared tools/acorn-bar.html)" ]; then
  echo "site/$NAME, shared/ or tools/acorn-bar.html has uncommitted changes. Commit first so the repo matches what is live." >&2
  exit 1
fi
OUT="$(mktemp -d)"; trap 'rm -rf "$OUT"' EXIT
cp -R shared/. "$OUT/"; cp -R "site/$NAME/." "$OUT/"
# Every acorn except the home page gets the floating "back to the jar" bar,
# added here so page content in site/ stays untouched.
if [ "$NAME" != "home" ] && [ -f tools/acorn-bar.html ]; then
  python3 - "$OUT/index.html" tools/acorn-bar.html <<'PY'
import sys
page_path, bar_path = sys.argv[1], sys.argv[2]
page, bar = open(page_path).read(), open(bar_path).read()
i = page.lower().rfind("</body>")  # last one: the bar's own comment mentions </body>
page = page[:i] + bar + page[i:] if i >= 0 else page + bar
open(page_path, "w").write(page)
PY
fi
if [ "${2:-}" = "--build-only" ]; then
  rm -rf "dist/$NAME"; mkdir -p dist; cp -R "$OUT" "dist/$NAME"
  echo "Built dist/$NAME (not deployed). Preview: python3 -m http.server --directory dist/$NAME"
  exit 0
fi
npx --yes wrangler@4.169.1 deploy --name "$NAME" --assets "$OUT" \
  --compatibility-date 2026-11-01 --keep-vars "${@:2}"
