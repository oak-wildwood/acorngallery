#!/usr/bin/env bash
# Publish acorns, then refresh the gallery's home page so it lists them:
#   ./tools/deploy.sh <name> [<name>...]     deploy those acorns from site/, then the home page
#   ./tools/deploy.sh --all                  deploy every acorn, then the home page (after a platform change)
#   ./tools/deploy.sh --home                 deploy only the home page
#   add --build-only to any of these         build into dist/ without deploying
# Settings (workers.dev subdomain, home page name, repo link, wrangler version) live in jar.json.
# Locally, run npx wrangler@<version in jar.json> login once. In CI, wrangler reads
# CLOUDFLARE_API_TOKEN and CLOUDFLARE_ACCOUNT_ID from the environment instead.
set -euo pipefail
cd "$(dirname "$0")/.."
read -r HOME_NAME WRANGLER COMPAT DOMAIN < <(python3 tools/build.py config)

NAMES=() BUILD_ONLY=false TARGET=false
for arg in "$@"; do
  case "$arg" in
    --build-only) BUILD_ONLY=true ;;
    --home) TARGET=true ;;
    --all) TARGET=true
      for d in site/*/; do [ -f "$d/index.html" ] && NAMES+=("$(basename "$d")"); done ;;
    -*) echo "Unknown option $arg" >&2; exit 1 ;;
    *) TARGET=true; NAMES+=("$arg") ;;
  esac
done
if [ "$TARGET" = false ]; then
  echo "Usage: ./tools/deploy.sh <name>... | --all | --home  [--build-only]" >&2; exit 1
fi

for n in ${NAMES[@]+"${NAMES[@]}"}; do
  if ! [[ "$n" =~ ^[a-z0-9]+(-[a-z0-9]+)*$ ]]; then
    echo "Acorn name \"$n\" must be lowercase letters, digits and single dashes (it becomes a subdomain)." >&2; exit 1
  fi
done

if [ "$BUILD_ONLY" = false ] && [ -n "$(git status --porcelain site shared jar jar.json tools)" ]; then
  echo "Uncommitted changes in site/, shared/, jar/, jar.json or tools/. Commit first so the repo matches what is live." >&2
  exit 1
fi

for n in ${NAMES[@]+"${NAMES[@]}"}; do python3 tools/build.py acorn "$n" "dist/$n"; done
python3 tools/build.py home "dist/$HOME_NAME"

if [ "$BUILD_ONLY" = true ]; then
  echo "Not deployed. Preview with: python3 -m http.server --directory dist/<name>"
  exit 0
fi

deploy() {
  npx --yes "wrangler@$WRANGLER" deploy --name "$1" --assets "dist/$1" --compatibility-date "$COMPAT" --keep-vars
  echo "Live: https://$1.$DOMAIN/"
}
for n in ${NAMES[@]+"${NAMES[@]}"}; do deploy "$n"; done
deploy "$HOME_NAME"
