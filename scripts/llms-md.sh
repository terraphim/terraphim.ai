#!/usr/bin/env bash
# Usage: scripts/llms-md.sh SITE_DIR BASE_URL
# Writes a Markdown version of every built page plus llms.txt, then verifies them.
set -euo pipefail
site=$1 base=$2
tool="$(dirname "$0")/llms_md.py"
# Exclusions (not content pages):
#   json/ and json-ad/  JSON data feeds that Zola renders under an .html name
#   google*.html        search console ownership token
#   demos/*.md          transcripts, sample corpora and notes shipped as inputs
#                       to the demos under static/demos, not website pages
#   editor/vendor/*.md  third-party licence texts shipped with vendored Shoelace
excludes=(--exclude 'json/index.html' --exclude 'json-ad/index.html' --exclude 'google2c00462d1b088b8d.html'
  --exclude 'demos/*.md' --exclude 'editor/vendor/*.md')
python3 "$tool" build "$site" --base-url "$base" "${excludes[@]}" \
  --title "Terraphim AI" \
  --summary "Privacy-preserving, local-first AI assistant built on role-based knowledge graphs."
python3 "$tool" check "$site" --base-url "$base" "${excludes[@]}"
