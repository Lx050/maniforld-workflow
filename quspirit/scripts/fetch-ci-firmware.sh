#!/usr/bin/env bash
# 下载 GitHub Actions「firmware」构建的记忆站固件，核对分段地址和版本号；加 --stage 时放进网页固件目录并重新生成清单。
#   ./fetch-ci-firmware.sh <run_id> <版本号> [--stage]     例：./fetch-ci-firmware.sh 47678978745 1.3.1 --stage
# 在 QuSpirit 仓库根目录运行。不加 run_id 时等待本分支最近一次运行结束。
set -euo pipefail
REPO=lx050/quspirit
RUN=${1:-}; VER=${2:?需要版本号，如 1.3.1}; STAGE=${3:-}
if [ -z "$RUN" ] || [ "$RUN" = latest ]; then
  RUN=$(gh api "repos/$REPO/actions/runs?branch=claude/new-session-72427s&per_page=1" --jq '.workflow_runs[0].id')
fi
for i in $(seq 1 60); do
  s=$(gh api "repos/$REPO/actions/runs/$RUN" --jq '.status+" "+(.conclusion//"")')
  case "$s" in completed\ success) break;; completed*) echo "CI 失败：$s"; exit 1;; esac; sleep 10
done
S=$(mktemp -d)
gh api "repos/$REPO/actions/runs/$RUN/artifacts" --jq '.artifacts[]|"\(.id) \(.name)"' | while read -r id name; do
  mkdir -p "$S/$name" && gh api "repos/$REPO/actions/artifacts/$id/zip" > "$S/$name.zip" && unzip -o -q "$S/$name.zip" -d "$S/$name"
done
# 合并镜像 merged.bin 里各分段的位置就是烧录地址：经典 ESP32 引导程序在 0x1000，C3 在 0x0
python3 - "$S" "$VER" <<'PY'
import sys
S, ver = sys.argv[1], sys.argv[2].encode()
for chip, boot in [('esp32c3', 0x0), ('esp32', 0x1000)]:
    d = f'{S}/memory_station-{chip}/'
    m = open(d + 'memory_station.ino.merged.bin', 'rb').read()
    for n, o in [('memory_station.ino.bootloader.bin', boot), ('memory_station.ino.partitions.bin', 0x8000),
                 ('boot_app0.bin', 0xe000), ('memory_station.ino.bin', 0x10000)]:
        b = open(d + n, 'rb').read(); assert m[o:o+len(b)] == b, (chip, n)
    assert ver in open(d + 'memory_station.ino.bin', 'rb').read(), (chip, '版本号不在固件里')
    print(chip, '地址与版本号 OK')
PY
gh api "repos/$REPO/actions/runs/$RUN/jobs" --jq '.jobs[].id' | while read -r j; do
  gh api "repos/$REPO/actions/jobs/$j/logs" | grep -E "Sketch uses|memory_station.ino:[0-9]+:.*warning" | head -3 || true
done
if [ "$STAGE" = --stage ]; then
  for c in esp32c3 esp32; do
    mkdir -p "web/public/firmware/station-$VER-$c"
    cp "$S/memory_station-$c/"{memory_station.ino.bootloader.bin,memory_station.ino.partitions.bin,boot_app0.bin,memory_station.ino.bin} "web/public/firmware/station-$VER-$c/"
  done
  echo "已放入 web/public/firmware/station-$VER-*。接着：改 tools/firmware-manifest.py 里的目录和版本 → python3 tools/firmware-manifest.py → git rm 旧版本目录 → 跑自检"
fi
echo "下载目录：$S"
