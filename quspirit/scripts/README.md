# scripts

衢灵计划（QuSpirit）用到的脚本。分两类：

- **原样复制**：`firmware-manifest.py`、`flash-page-check/`、`badge-cover-check/`。这些是 `lx050/quspirit` 仓库 `tools/` 下的文件，在会话里反复运行过。它们按 QuSpirit 仓库的目录结构写死了相对路径，**要放回 QuSpirit 仓库的 `tools/` 下才能运行**。
- **整理自会话命令**：其余脚本。会话里这些操作是一条条手写的命令，这里把它们整理成文件，逻辑和参数不变，只把手写的提交号、临时目录换成了参数或自动读取。
  - 12-10 写文档时重新跑过：`verify-live-firmware.sh`、`fetch-ci-firmware.sh`（不带 `--stage`）、`flash-speed-estimate.js`、`cf-check-tunnel-route.js`。
  - 会改动线上环境的几个（`deploy-*.sh`、`cf-add-tunnel-route.js`）只做了语法检查，没有以文件形式重新执行。

| 文件 | 作用 | 怎么用 |
|---|---|---|
| `tailscale-up.sh` | 在没有 systemd 和 TUN 的云端容器里以 userspace 模式启动 tailscaled；首次入网，或退出后用状态文件恢复 | 首次：`TS_AUTHKEY=<一次性 key> ./tailscale-up.sh`；之后：`./tailscale-up.sh` |
| `ssh-config.example` | `Host manifold`：经 `tailscale nc` 连接，使用部署专用密钥 | 复制进容器的 `~/.ssh/config`，`chmod 600` |
| `deploy-first.sh` | 首次部署：整个分支打成 git bundle → scp → VPS 上 clone → `deploy.sh`（输出滤掉令牌） | 在 QuSpirit 仓库根目录运行 |
| `deploy-update.sh` | 更新部署：读 VPS 当前 HEAD → 打增量 bundle → fast-forward → `deploy.sh`；tailscaled 没在跑时先拉起来 | 在 QuSpirit 仓库根目录运行：`/path/to/deploy-update.sh` |
| `fetch-ci-firmware.sh` | 等 GitHub Actions 的 firmware 运行完成 → 下载两种芯片的产物 → 从 merged.bin 核对 4 个分段偏移 → 确认应用里含版本号 → 打印占用和警告；`--stage` 时放进 `web/public/firmware/station-<版本>-<芯片>/` | `./fetch-ci-firmware.sh <run_id 或 latest> <版本> [--stage]` |
| `firmware-manifest.py` | 生成烧录页用的 `web/public/firmware/manifest.json`（每个分段的地址、大小、SHA-256）。换固件时改文件里的 `DEVICES` | `python3 tools/firmware-manifest.py` |
| `flash-page-check/check.mjs` | 烧录页自检：Playwright + vite 开发服务器 + 模拟串口设备。覆盖 MD5、芯片精确匹配、三种设备的地址、0xE9 镜像头、篡改拒绝、三种镜像情况、不支持的浏览器、记忆站 USB 配置、重启重连、Wi-Fi 失败等，共 18 项 | 在 QuSpirit 的 `web/` 下：`node ../tools/flash-page-check/check.mjs`，最后一行应为“全部通过” |
| `badge-cover-check/` | 吧唧封面兼容性测试：把 xian-frim 固件真实的 `cover_transfer.c`、`cover_jpeg.c` 和 LVGL 9.3.0 的 tjpgd 编成主机程序，让 Chromium 跑网页真实的封面渲染和上传，逐包交给固件代码处理 | `tools/badge-cover-check/run.sh`；需要本地有 xian-frim 克隆和 gcc，详见目录里的 README |
| `verify-live-firmware.sh` | 部署后核对：清单里每个固件逐个下载比对 SHA-256；看缓存头；请求健康检查。只读 | `./verify-live-firmware.sh [站点]`，退出码 0 表示全部一致 |
| `cf-add-tunnel-route.js` | 给隧道 `manifold-main` 加 `quspirit.maniforld.com → http://127.0.0.1:8710`，并建代理 CNAME。幂等，插在兜底规则之前 | 作为 Cloudflare MCP `execute` 工具的 `code` 参数运行 |
| `cf-check-tunnel-route.js` | 只读核对隧道状态、路由、DNS、SSL 模式 | 同上 |
| `flash-speed-estimate.js` | 按清单里每个固件压缩后的大小，估算 460800 / 921600 波特率下的串口传输时间 | 在 QuSpirit 的 `web/` 下：`node /path/to/flash-speed-estimate.js` |

注意：

- **不要把任何密钥写进这些文件。**
  - Tailscale auth key 只经环境变量 `TS_AUTHKEY` 传入。
  - `deploy.sh` 会打印 `QS_ADMIN_TOKEN` 和 `QS_TERMINAL_KEY`，所以两个部署脚本都把输出写进 VPS 上的 `/root/quspirit-deploy.log`，屏幕上滤掉这两行。
- **先拿到授权**：`deploy-*.sh` 会登录 VPS 并重建容器，`cf-add-tunnel-route.js` 会改线上隧道配置。运行前要有用户的明确授权（会话里的授权原话是「可以登录manifold部署」）。
- **路径**
  - `tailscale-up.sh` 使用 `/var/lib/tailscale/tailscaled.state` 和 `/var/run/tailscale/tailscaled.sock`；
  - SSH 私钥在 `~/.ssh/quspirit_deploy`，容器回收后会丢失，需要重新生成，并让用户把新公钥加到 manifold。
- **下载线上文件用 curl。** Python urllib 的默认 UA 会被 Cloudflare 返回 403。
- `fetch-ci-firmware.sh` 和 `firmware-manifest.py` 的地址都来自构建产物：经典 ESP32 的引导程序在 `0x1000`，C3 在 `0x0`。不要手填。
