#!/usr/bin/env bash
# 用吧唧固件的真实封面代码验证网页生成的城灵封面：协议逐包写入、CRC、tjpgd 完整解码 360×360。
# 依赖：gcc、git、curl、node、Playwright（云端环境已预装）。输出解码后的屏幕图像 PPM 到 $OUT。
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"; root="$(cd "$here/../.." && pwd)"
work="${WORK:-$(mktemp -d)}"; OUT="${OUT:-$work/out}"; mkdir -p "$OUT" "$work/src/libs/tjpgd"
FW_REPO="${FW_REPO:-https://github.com/Akira-TL/Xian-frim}"
[ -d "$work/fw" ] || git clone -q --depth 1 "$FW_REPO" "$work/fw"
for f in tjpgd.c tjpgd.h tjpgdcnf.h; do
  [ -f "$work/src/libs/tjpgd/$f" ] || curl -sfSL -o "$work/src/libs/tjpgd/$f" "https://raw.githubusercontent.com/lvgl/lvgl/v9.3.0/src/libs/tjpgd/$f"
done
printf '#pragma once\n#define LV_USE_TJPGD 1\n' > "$work/src/lv_conf_internal.h"
cover="$work/fw/main/services/cover"
gcc -O1 -I"$work" -I"$cover" -o "$work/harness" "$here/harness.c" "$cover/cover_transfer.c" "$cover/cover_jpeg.c" "$work/src/libs/tjpgd/tjpgd.c"
port="${PORT:-5179}"
(cd "$root/web" && npx vite --port "$port" --strictPort >"$work/vite.log" 2>&1) & vite=$!
trap 'kill $vite 2>/dev/null' EXIT
for _ in $(seq 60); do curl -sf "localhost:$port" >/dev/null && break; sleep 0.5; done
NODE_PATH="$(npm root -g)" node "$here/check.mjs" "$work/harness" "$OUT" "http://localhost:$port/"
echo "解码图像：$OUT"
