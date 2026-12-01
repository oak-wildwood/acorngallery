#!/usr/bin/env bash
# Deploy everything in site/ to one Cloudflare Pages project.
# First time only: npx wrangler@4.159.0 login
set -euo pipefail
cd "$(dirname "$0")/.."
PROJECT="${ACORNS_PROJECT:?Set ACORNS_PROJECT to the Cloudflare project name}"
if [ -n "$(git status --porcelain site)" ]; then
  echo "site/ has uncommitted changes. Commit first so the repo matches what is live." >&2
  exit 1
fi
npx --yes wrangler@4.159.0 pages deploy site --project-name "$PROJECT" --branch main
