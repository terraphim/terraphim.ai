#!/usr/bin/env bash
# Rebuild the assemble WASM bundle vendored into static/assemble/wasm/.
#
# The wrapper crate (../assemble-wasm/) is copied into a terraphim-core
# checkout as crates/terraphim_rolegraph/wasm-assemble/ — a sibling of
# the existing crates/terraphim_rolegraph/wasm/ bindings — and built
# with wasm-pack for both `web` and `nodejs` targets. The script also
# stages the visitor-roles thesaurus and the policy JSON into
# static/assemble/ and records provenance in
# scripts/assemble/wasm-manifest.json.
#
# Usage: ./scripts/assemble/build-wasm.sh /path/to/terraphim-core
set -euo pipefail

CORE="${1:?path to a terraphim-core checkout}"
SITE="$(cd "$(dirname "$0")/../.." && pwd)"
DEST="$CORE/crates/terraphim_rolegraph/wasm-assemble"

CORE_COMMIT="$(git -C "$CORE" rev-parse HEAD)"
CORE_DIRTY="$(git -C "$CORE" status --porcelain -- crates/terraphim_rolegraph crates/terraphim_automata crates/terraphim_types | head -5)"
if [[ -n "$CORE_DIRTY" ]]; then
  echo "warning: terraphim-core checkout has uncommitted changes under the algorithm crates:" >&2
  echo "$CORE_DIRTY" >&2
fi

mkdir -p "$DEST"
cp -R "$SITE/scripts/assemble-wasm/"* "$DEST/"

(cd "$DEST" && wasm-pack build --target web --out-dir pkg-web --release)
(cd "$DEST" && wasm-pack build --target nodejs --out-dir pkg-node --release)

mkdir -p "$SITE/static/assemble/wasm" "$SITE/scripts/assemble/wasm-node"
cp "$DEST/pkg-web/terraphim_assemble_wasm.js" \
   "$DEST/pkg-web/terraphim_assemble_wasm_bg.wasm" \
   "$DEST/pkg-web/terraphim_assemble_wasm.d.ts" \
   "$SITE/static/assemble/wasm/"
cp "$DEST/pkg-node/terraphim_assemble_wasm.js" \
   "$DEST/pkg-node/terraphim_assemble_wasm_bg.wasm" \
   "$SITE/scripts/assemble/wasm-node/"

# Data artefacts served next to the bundle.
cp "$SITE/.terraphim/visitor-roles/thesaurus.json" "$SITE/static/assemble/thesaurus.json"
cp "$SITE/data/assemble/policy.json" "$SITE/static/assemble/policy.json"

WASM_SHA="$(shasum -a 256 "$DEST/pkg-web/terraphim_assemble_wasm_bg.wasm" | awk '{print $1}')"
RUSTC="$(rustc --version)"
WASM_PACK="$(wasm-pack --version | awk '{print $2}')"

cat > "$SITE/scripts/assemble/wasm-manifest.json" <<EOF
{
  "core_commit": "$CORE_COMMIT",
  "built_at": "$(date -u '+%Y-%m-%dT%H:%M:%SZ')",
  "rustc": "$RUSTC",
  "wasm_pack": "$WASM_PACK",
  "wasm_sha256": "$WASM_SHA",
  "note": "sibling of crates/terraphim_rolegraph/wasm; does not touch explainer/editor bundles"
}
EOF

echo "Rebuilt assemble bundle (core $CORE_COMMIT, wasm sha256 ${WASM_SHA:0:12}...)."
echo "Re-run: node scripts/assemble/check-goldens.js"
