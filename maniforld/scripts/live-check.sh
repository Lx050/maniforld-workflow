#!/usr/bin/env bash
# Check that maniforld.com is serving the commit you just pushed.
# Usage: bash live-check.sh [/path/to/lx050.github.io]   (default: current directory)
# Read-only: only GET/HEAD requests to the public site.
set -u
REPO=${1:-.}
SITE=https://maniforld.com
cb() { echo "cb=$(date +%s)$RANDOM"; }

echo "== 1. Response headers (who answers, how long it caches)"
for p in / /island.html /works/ /writing/; do
  echo "-- $p"
  curl -sI "$SITE$p?$(cb)" | grep -iE '^(HTTP/|server|cache-control|cf-cache-status|age|last-modified|x-github-request-id)'
done

echo "== 2. Redirects"
curl -sI "http://maniforld.com/" | grep -iE '^(HTTP/|location)'
curl -sI "https://www.maniforld.com/" | grep -iE '^(HTTP/|location)'

echo "== 3. Files that must NOT be public (expect 404)"
for p in /data/cv.private.json /docs/ /tools/run-checks.cjs /README.md /qa-results/; do
  printf '%s  %s\n' "$(curl -s -o /dev/null -w '%{http_code}' "$SITE$p?$(cb)")" "$p"
done

echo "== 4. Stamped asset versions: live HTML vs local HTML"
for page in index.html island.html works/index.html; do
  [ -f "$REPO/$page" ] || continue
  url_path=/${page%index.html}
  local_v=$(grep -oE '\?v=[0-9a-f]+' "$REPO/$page" | sort -u | md5sum | cut -c1-8)
  live_v=$(curl -s "$SITE$url_path?$(cb)" | grep -oE '\?v=[0-9a-f]+' | sort -u | md5sum | cut -c1-8)
  [ "$local_v" = "$live_v" ] && s=same || s=DIFFERENT
  echo "$page  local=$local_v live=$live_v  $s"
done
echo "If DIFFERENT: the Pages build has not finished, or Cloudflare still holds the old HTML (max-age=600). Wait and rerun."
