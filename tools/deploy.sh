#!/usr/bin/env bash
# Publish acorns, then refresh the gallery's home page and the private studio:
#   ./tools/deploy.sh <name> [<name>...]     deploy those published acorns from site/, then home and studio
#   ./tools/deploy.sh --all                  deploy every published acorn, then home and studio
#   ./tools/deploy.sh --home                 deploy only the home page and the studio
#   add --build-only to any of these         build into dist/ without deploying
# Drafts (acorn.json "published": false) never get their own Worker and never
# show on the home page. Unlisted acorns ("unlisted": true) deploy like any published
# acorn, but the home page leaves them out. Drafts go only to the studio Worker named in gallery.json,
# which asks for a password (the STUDIO_PASSWORD secret) before serving anything,
# and only once that secret is set; until then the studio is a locked placeholder. --build-only always builds the full
# studio into dist/ for previewing on your own computer.
# Settings (workers.dev subdomain, home and studio names, repo link, wrangler version) live in gallery.json.
# Locally, run npx wrangler@<version in gallery.json> login once. In CI, wrangler reads
# CLOUDFLARE_API_TOKEN and CLOUDFLARE_ACCOUNT_ID from the environment instead.
set -euo pipefail
cd "$(dirname "$0")/.."
read -r HOME_NAME WRANGLER COMPAT DOMAIN STUDIO < <(python3 tools/build.py config)
[ "$STUDIO" = "-" ] && STUDIO=""

NAMES=() BUILD_ONLY=false TARGET=false
for arg in "$@"; do
  case "$arg" in
    --build-only) BUILD_ONLY=true ;;
    --home) TARGET=true ;;
    --all) TARGET=true
      while read -r n; do [ -n "$n" ] && NAMES+=("$n"); done < <(python3 tools/build.py published) ;;
    -*) echo "Unknown option $arg" >&2; exit 1 ;;
    *) TARGET=true; NAMES+=("$arg") ;;
  esac
done
if [ "$TARGET" = false ]; then
  echo "Usage: ./tools/deploy.sh <name>... | --all | --home  [--build-only]" >&2; exit 1
fi

DRAFTS=" $(python3 tools/build.py drafts | tr '\n' ' ') "
for n in ${NAMES[@]+"${NAMES[@]}"}; do
  if ! [[ "$n" =~ ^[a-z0-9]+(-[a-z0-9]+)*$ ]]; then
    echo "Acorn name \"$n\" must be lowercase letters, digits and single dashes (it becomes a subdomain)." >&2; exit 1
  fi
  if [ "$BUILD_ONLY" = false ] && [[ "$DRAFTS" == *" $n "* ]]; then
    echo "\"$n\" is a draft (\"published\": false in site/$n/acorn.json), so it isn't deployed on its own. Publish it first." >&2; exit 1
  fi
done

if [ "$BUILD_ONLY" = false ] && [ -n "$(git status --porcelain site shared gallery gallery.json tools)" ]; then
  echo "Uncommitted changes in site/, shared/, gallery/, gallery.json or tools/. Commit first so the repo matches what is live." >&2
  exit 1
fi

for n in ${NAMES[@]+"${NAMES[@]}"}; do python3 tools/build.py acorn "$n" "dist/$n"; done
python3 tools/build.py home "dist/$HOME_NAME"

if [ "$BUILD_ONLY" = true ]; then
  [ -n "$STUDIO" ] && python3 tools/build.py studio "dist/$STUDIO"
  echo "Not deployed. Preview with: python3 -m http.server --directory dist/<name>"
  exit 0
fi

deploy() {
  npx --yes "wrangler@$WRANGLER" deploy --name "$1" --assets "dist/$1" --compatibility-date "$COMPAT" --keep-vars
  echo "Live: https://$1.$DOMAIN/"
}
for n in ${NAMES[@]+"${NAMES[@]}"}; do deploy "$n"; done
deploy "$HOME_NAME"

if [ -n "$STUDIO" ]; then
  # The studio is a Worker (gallery/studio-worker.js) that asks for the STUDIO_PASSWORD secret
  # before serving any file. Drafts go up only when that secret exists; the Worker
  # itself also refuses everything without it.
  if npx --yes "wrangler@$WRANGLER" secret list --name "$STUDIO" --format json 2>/dev/null | grep -q '"STUDIO_PASSWORD"'; then
    python3 tools/build.py studio "dist/$STUDIO"
  else
    echo "The studio has no STUDIO_PASSWORD secret yet, so it gets a locked placeholder with no drafts. See the README's studio section."
    python3 tools/build.py studio "dist/$STUDIO" --locked
  fi
  cat > dist/studio.wrangler.json <<JSON
{
  "name": "$STUDIO",
  "main": "../gallery/studio-worker.js",
  "compatibility_date": "$COMPAT",
  "workers_dev": true,
  "assets": {"directory": "$STUDIO", "binding": "ASSETS", "run_worker_first": true}
}
JSON
  npx --yes "wrangler@$WRANGLER" deploy --config dist/studio.wrangler.json --keep-vars
  echo "Live (password needed): https://$STUDIO.$DOMAIN/"
fi
