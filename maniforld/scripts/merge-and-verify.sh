#!/usr/bin/env bash
# Fast-forward main to the working branch, push, then wait until the live site matches.
# Run ONLY after the person has said 「合并到main」.
# Usage: bash merge-and-verify.sh WORK_BRANCH [/path/to/lx050.github.io]
set -eu
BR=$1; REPO=${2:-.}; cd "$REPO"
git fetch origin main "$BR"
git merge-base --is-ancestor origin/main "origin/$BR" || { echo "main is not an ancestor of $BR: no fast-forward, stop and ask"; exit 1; }
git push origin "origin/$BR:refs/heads/main"
want=$(git rev-parse --short "origin/$BR")
echo "main -> $want; waiting for GitHub Pages + Cloudflare"
for i in $(seq 1 30); do
  sleep 20
  if bash "$(dirname "$0")/live-check.sh" "$REPO" | grep -q DIFFERENT; then echo "try $i: not yet"; else echo "live matches $want"; exit 0; fi
done
echo "still different after 10 minutes: check the Pages build in the repo's Actions tab"; exit 1
