#!/usr/bin/env bash
# 首次部署：VPS 没有 GitHub 凭据（仓库是私有的），所以把分支打成 git bundle 用 scp 传过去再 clone。
# 前提：tailscale-up.sh 已运行，~/.ssh/config 按 ssh-config.example 配好，用户已明确授权登录 manifold。
#   cd QuSpirit && /path/to/deploy-first.sh
set -euo pipefail
BRANCH=${BRANCH:-claude/new-session-72427s}
B=$(mktemp -d)/quspirit.bundle
git bundle create "$B" "$BRANCH"
scp -q "$B" manifold:/root/quspirit.bundle
ssh -o BatchMode=yes manifold "cd /root && git clone -q -b $BRANCH quspirit.bundle QuSpirit && cd QuSpirit && git remote set-url origin https://github.com/lx050/quspirit.git && git log --oneline -1"
# deploy.sh 首次运行会生成 deploy/.env 并在结尾打印两个令牌，所以输出写进日志，屏幕上滤掉令牌行
timeout 900 ssh -o BatchMode=yes manifold 'cd /root/QuSpirit && GIT_TERMINAL_PROMPT=0 bash deploy/deploy.sh > /root/quspirit-deploy.log 2>&1; echo "exit=$?"; grep -vE "QS_(ADMIN_TOKEN|TERMINAL_KEY)=" /root/quspirit-deploy.log | tail -15'
curl -s https://quspirit.maniforld.com/api/health; echo
