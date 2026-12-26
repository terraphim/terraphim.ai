#!/usr/bin/env bash
# Rebuild the minified assemble bootstrap served as /js/assemble.js.
#
# The bootstrap must stay <= 3 KB gzip -9; the readable source lives in
# scripts/assemble/assemble.src.js and this script writes the minified
# artefact to themes/WarpDrive/static/js/assemble.js (same layout as
# build-wasm.sh -> static/assemble/wasm/).
#
# Usage: ./scripts/assemble/build-js.sh
set -euo pipefail

SITE="$(cd "$(dirname "$0")/../.." && pwd)"
SRC="$SITE/scripts/assemble/assemble.src.js"
OUT="$SITE/themes/WarpDrive/static/js/assemble.js"

{
  echo '// Generated from scripts/assemble/assemble.src.js by scripts/assemble/build-js.sh - do not edit.'
  bun build --minify "$SRC"
} > "$OUT"

GZ=$(gzip -9 -c "$OUT" | wc -c)
echo "assemble.js: $(wc -c < "$OUT") B, gzip -9 $GZ B (budget 3072)"
if [ "$GZ" -gt 3072 ]; then
  echo "error: bootstrap over 3 KB gzip budget" >&2
  exit 1
fi
