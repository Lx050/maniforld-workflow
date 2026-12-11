#!/usr/bin/env bash
# 部署后核对线上固件：清单里每个文件逐个下载算 SHA-256，再看缓存头。只读，随时可跑。
#   ./verify-live-firmware.sh [站点]       默认 https://quspirit.maniforld.com
# 注意：用 curl，不用 Python urllib —— Cloudflare 会对 urllib 默认 UA 返回 403（会话里踩过）。
set -uo pipefail
SITE=${1:-https://quspirit.maniforld.com}
T=$(mktemp -d); bad=0
curl -fsS "$SITE/firmware/manifest.json" -o "$T/m.json"
while read -r path sha; do
  got=$(curl -fsS "$SITE/firmware/$path" | sha256sum | cut -c1-64)
  if [ "$got" = "$sha" ]; then echo "OK  $path"; else echo "BAD $path"; bad=1; fi
done < <(python3 -c "
import json,sys
for k,d in json.load(open('$T/m.json')).items():
    for p in d['parts']: print(p['path'], p['sha256'])")
first=$(python3 -c "import json;print(next(iter(json.load(open('$T/m.json')).values()))['parts'][0]['path'])")
for p in "firmware/$first" firmware/manifest.json firmware/mirrors.json; do
  echo "== $p"; curl -s -o /dev/null -D - "$SITE/$p" | grep -iE "^HTTP/2|cache-control|cf-cache-status"
done
echo "== health: $(curl -s "$SITE/api/health")"
exit $bad
