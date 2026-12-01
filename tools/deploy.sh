#!/usr/bin/env bash
# Deploy site/ as static assets on Cloudflare Workers (settings in wrangler.jsonc).
# First time only: npx wrangler@4.159.0 login
set -euo pipefail
cd "$(dirname "$0")/.."
if [ -n "$(git status --porcelain site wrangler.jsonc)" ]; then
  echo "site/ or wrangler.jsonc has uncommitted changes. Commit first so the repo matches what is live." >&2
  exit 1
fi
npx --yes wrangler@4.159.0 deploy "$@"
