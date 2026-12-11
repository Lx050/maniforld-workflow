#!/usr/bin/env bash
# 更新部署：只把 VPS 上没有的提交打成增量 bundle，传过去 fast-forward，再跑 deploy.sh。
#   cd QuSpirit && /path/to/deploy-update.sh          # 自动读 VPS 当前 HEAD 作为起点
# 会话里用过 4 次（16:45、16:55、17:14、17:29），每次手写起点提交；这里改成自动读。
set -euo pipefail
BRANCH=${BRANCH:-claude/new-session-72427s}
pgrep -x tailscaled >/dev/null || nohup tailscaled --tun=userspace-networking \
  --state=/var/lib/tailscale/tailscaled.state --socket=/var/run/tailscale/tailscaled.sock >/tmp/tailscaled.log 2>&1 &
sleep 2
git push -q origin "$BRANCH"            # 先推 GitHub，保证 GitHub 与 VPS 一致
BASE=$(ssh -o BatchMode=yes manifold 'git -C /root/QuSpirit rev-parse HEAD')
if [ "$BASE" = "$(git rev-parse "$BRANCH")" ]; then echo "VPS 已是最新：${BASE:0:7}"; else
  B=$(mktemp -d)/qs.bundle
  git bundle create "$B" "$BASE..$BRANCH"
  scp -q "$B" manifold:/tmp/qs.bundle
  ssh -o BatchMode=yes manifold "cd /root/QuSpirit && git fetch -q /tmp/qs.bundle $BRANCH && git merge --ff-only -q FETCH_HEAD && git log --oneline -1"
fi
timeout 590 ssh -o BatchMode=yes manifold 'cd /root/QuSpirit && bash deploy/deploy.sh > /root/quspirit-deploy.log 2>&1; echo exit=$?; grep -vE "QS_(ADMIN_TOKEN|TERMINAL_KEY)=" /root/quspirit-deploy.log | tail -3'
curl -s https://quspirit.maniforld.com/api/health; echo
