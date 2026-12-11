# scripts

maniforld.com 这一轮工作用到的脚本。站点本身的生成和检查脚本在站点仓库 `Lx050/lx050.github.io` 的 `tools/` 里（`regenerate.sh`、`stamp-assets.py`、`run-checks.cjs` 等），这里不重复存放；这里放的是会话中在仓库之外用到的做法，整理成了可以直接运行的脚本。

| 文件 | 作用 | 怎么用 |
|---|---|---|
| `extract-transcript.py` | 把 Claude Code 会话记录（`.jsonl`）抽成三个文本：`user_msgs.txt`（你打的每条话和时间）、`turns.txt`（每轮的原话、用到的工具、最终回复）、`tool-counts.txt`（每个工具的调用次数）。本文第 0、3、5 节就是用它的输出写的 | `python3 -I extract-transcript.py <session>.jsonl <输出目录>` |
| `live-check.sh` | 上线后确认新版本生效：看响应头（Cloudflare、GitHub Pages、缓存时间）、http 和 www 跳转、内部文件是否 404、线上 HTML 里的 `?v=` 版本号和本地是否一致 | `bash live-check.sh /path/to/lx050.github.io`；第 4 步出现 `DIFFERENT` 就等几分钟再跑 |
| `merge-and-verify.sh` | 确认能快进 → 把工作分支推成 main → 每 20 秒跑一次 `live-check.sh`，直到线上一致（最多 10 分钟） | **只在你说「合并到main」之后用**：`bash merge-and-verify.sh <工作分支> /path/to/lx050.github.io` |
| `route-serve.cjs` | 不启动本地服务器，用 Playwright 拦截请求直接从磁盘读文件，打开页面、截图、收集控制台错误 | `node route-serve.cjs /path/to/lx050.github.io island.html out.png phone`（最后一个参数省略则为桌面 1440×900） |
| `cf-inventory.sh` | 只读列出 Cloudflare 的域名与 SSL 模式、全部 DNS 记录（是否代理）、重定向规则、隧道及其 ingress | `CF_API_TOKEN=… CF_ACCOUNT_ID=… bash cf-inventory.sh > cf.txt`；令牌要有 Zone、DNS、Zone Settings、Cloudflare Tunnel 的读权限 |

注意：

- `extract-transcript.py`、`live-check.sh`、`route-serve.cjs` 都在 2026-12-11 实际跑过：分别得到 107 条记录 / 1773 次工具调用、三个页面版本号 `same` 和五个内部路径 404、iPhone 13 截图无控制台错误。
- `cf-inventory.sh` **没有实际跑过**：会话里读 Cloudflare 用的是 Cloudflare MCP 的 `execute` 工具，调用的是同一组 API（zones、`settings/ssl`、`dns_records`、`cfd_tunnel/…/configurations`）。这里改写成 curl 版，便于脱离会话使用；第一次用时请先核对输出。
- `merge-and-verify.sh` 没有单独跑过；它做的两步（快进推 main、等线上一致）在会话里是分开手动做的。
- `route-serve.cjs` 需要能 `require('playwright')`；容器里已预装，本地需要 `npm i playwright` 并 `npx playwright install chromium`。
- 所有脚本都不写入站点仓库，`live-check.sh` 只发 GET/HEAD 请求。
- 会话记录里含有授权码、提取码和邮箱等私人信息，`extract-transcript.py` 的输出不要提交到任何仓库。
