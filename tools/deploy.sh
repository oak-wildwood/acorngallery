#!/usr/bin/env bash
# Deploy one acorn as its own Worker: ./tools/deploy.sh <name>
# It goes live at https://<name>.<account-subdomain>.workers.dev/
# First time only: npx wrangler@4.159.0 login, and register a workers.dev subdomain.
set -euo pipefail
cd "$(dirname "$0")/.."
NAME="${1:?Usage: ./tools/deploy.sh <name>   (a folder in site/)}"
[ -d "site/$NAME" ] || { echo "No site/$NAME folder." >&2; exit 1; }
if [ -n "$(git status --porcelain "site/$NAME" shared)" ]; then
  echo "site/$NAME or shared/ has uncommitted changes. Commit first so the repo matches what is live." >&2
  exit 1
fi
OUT="$(mktemp -d)"; trap 'rm -rf "$OUT"' EXIT
cp -R shared/. "$OUT/"; cp -R "site/$NAME/." "$OUT/"
npx --yes wrangler@4.159.0 deploy --name "$NAME" --assets "$OUT" \
  --compatibility-date 2026-11-01 --keep-vars "${@:2}"
