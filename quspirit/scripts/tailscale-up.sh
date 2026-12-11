#!/usr/bin/env bash
# 在云端会话容器里启动 Tailscale（容器没有 systemd、没有 TUN，只能用 userspace 模式）。
#   首次入网：TS_AUTHKEY=<一次性 auth key> ./tailscale-up.sh   （密钥只经环境变量传入，不要写进文件或聊天）
#   之后重启：./tailscale-up.sh                                 （用已保存的状态文件，不需要 auth key）
# 会话里 tailscaled 退出过三次（12-06 16:22、17:14、12-10），每次都用第二种方式恢复。
set -euo pipefail
STATE=/var/lib/tailscale/tailscaled.state
SOCK=/var/run/tailscale/tailscaled.sock
LOG=${LOG:-/tmp/tailscaled.log}

command -v tailscale >/dev/null || curl -fsSL https://tailscale.com/install.sh | sh
mkdir -p /var/lib/tailscale /var/run/tailscale
if ! pgrep -x tailscaled >/dev/null; then
  nohup tailscaled --tun=userspace-networking --state="$STATE" --socket="$SOCK" >"$LOG" 2>&1 &
  sleep 4
fi
if [ -n "${TS_AUTHKEY:-}" ]; then
  timeout 90 tailscale up --auth-key="$TS_AUTHKEY" --hostname=quspirit-claude
fi
tailscale status | grep -E "quspirit-claude|manifold" || tailscale status | head -5
