#!/usr/bin/env bash
# Deploy everything in site/ to one Cloudflare Pages project (default: acornjar).
# First time only: npx wrangler@4.159.0 login
set -euo pipefail
cd "$(dirname "$0")/.."
PROJECT="${ACORNS_PROJECT:-acornjar}"
WRANGLER=(npx --yes wrangler@4.159.0)
if [ -n "$(git status --porcelain site)" ]; then
  echo "site/ has uncommitted changes. Commit first so the repo matches what is live." >&2
  exit 1
fi
if ! "${WRANGLER[@]}" pages project list 2>/dev/null | grep -qw "$PROJECT"; then
  echo "Creating Cloudflare Pages project $PROJECT (address: $PROJECT.pages.dev)"
  "${WRANGLER[@]}" pages project create "$PROJECT" --production-branch main
fi
"${WRANGLER[@]}" pages deploy site --project-name "$PROJECT" --branch main
