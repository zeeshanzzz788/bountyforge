#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$ROOT/dist"
mkdir -p "$OUT"
ZIP="$OUT/bountyforge-premium.zip"
rm -f "$ZIP"
(
  cd "$ROOT"
  zip -r "$ZIP" premium \
    -x "premium/.DS_Store" \
    >/dev/null
)
echo "Created $ZIP ($(du -h "$ZIP" | awk '{print $1}'))"
