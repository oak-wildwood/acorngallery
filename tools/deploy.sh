#!/usr/bin/env bash
# Publish one acorn, then refresh the jar's home page so it lists it:
#   ./tools/deploy.sh <name>                 deploy site/<name>, then the home page
#   ./tools/deploy.sh --home                 deploy only the home page (after a platform change)
#   add --build-only to either               build into dist/ without deploying
# Settings (workers.dev subdomain, home page name, repo link, wrangler version) live in jar.json.
# First time only: npx wrangler@<version in jar.json> login, and register a workers.dev subdomain.
set -euo pipefail
cd "$(dirname "$0")/.."
read -r HOME_NAME WRANGLER COMPAT DOMAIN < <(python3 tools/build.py config)

NAME="" BUILD_ONLY=false
for arg in "$@"; do
  case "$arg" in
    --build-only) BUILD_ONLY=true ;;
    --home) NAME="" ;;
    -*) echo "Unknown option $arg" >&2; exit 1 ;;
    *) NAME="$arg" ;;
  esac
done
if [ $# -eq 0 ]; then
  echo "Usage: ./tools/deploy.sh <name> | --home  [--build-only]" >&2; exit 1
fi

if [ "$BUILD_ONLY" = false ] && [ -n "$(git status --porcelain site shared jar jar.json tools)" ]; then
  echo "Uncommitted changes in site/, shared/, jar/, jar.json or tools/. Commit first so the repo matches what is live." >&2
  exit 1
fi

if [ -n "$NAME" ]; then python3 tools/build.py acorn "$NAME" "dist/$NAME"; fi
python3 tools/build.py home "dist/$HOME_NAME"

if [ "$BUILD_ONLY" = true ]; then
  echo "Not deployed. Preview with: python3 -m http.server --directory dist/<name>"
  exit 0
fi

deploy() {
  npx --yes "wrangler@$WRANGLER" deploy --name "$1" --assets "dist/$1" --compatibility-date "$COMPAT" --keep-vars
}
if [ -n "$NAME" ]; then deploy "$NAME"; fi
deploy "$HOME_NAME"
echo "Live: ${NAME:+https://$NAME.$DOMAIN/ and }https://$HOME_NAME.$DOMAIN/"
