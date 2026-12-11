#!/usr/bin/env bash
# Render the COWVERSE launch film in resumable per-shot chunks, then join and add the synthesised score.
#   bash scripts/render-film.sh            (re-running skips chunks that are already rendered)
set -euo pipefail
cd "$(dirname "$0")/.."
OUT=out/chunks; mkdir -p "$OUT"
COMP=CowverseLaunchFilm
CONC=${CONCURRENCY:-4}
# shot boundaries from motion/film/timeline.js (inclusive frame ranges)
CHUNKS=("0-299" "300-719" "720-1109" "1110-1499" "1500-2099" "2100-2699" "2700-3059" "3060-3239")
node scripts/compose-score.mjs
for r in "${CHUNKS[@]}"; do
  f="$OUT/$r.mp4"
  if [ -s "$f" ]; then echo "[skip] $r"; continue; fi
  echo "[render] $r  $(date +%T)"
  node scripts/remotion-cli.mjs render "$COMP" "$f.tmp.mp4" --codec=h264 --crf=16 --pixel-format=yuv420p \
    --image-format=jpeg --jpeg-quality=92 --frames="$r" --concurrency="$CONC" --muted --log=error
  mv "$f.tmp.mp4" "$f"
  echo "[done] $r  $(date +%T)"
done
: > "$OUT/list.txt"
for r in "${CHUNKS[@]}"; do echo "file '$PWD/$OUT/$r.mp4'" >> "$OUT/list.txt"; done
ffmpeg -y -v error -f concat -safe 0 -i "$OUT/list.txt" -i public/audio/cowverse-score.wav \
  -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart out/cowverse-launch-film.mp4
echo "[film] out/cowverse-launch-film.mp4  $(date +%T)"
