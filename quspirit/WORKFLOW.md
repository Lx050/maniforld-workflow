# 衢灵计划（QuSpirit）全流程工作流

> 整理日期：2026-12-10（12-11 完成核对与提交）
> 对象：衢灵计划 QuSpirit，包括业务网站（游客端、运营后台、硬件模拟器）、电子吧唧与 NFC 记忆站两类硬件的固件，以及一键烧录页 `/flash`。
> 用途：把这个项目从一份 PRD 到上线、再到朋友在真机上烧录成功的全过程，整理成以后做“软件 + 硬件 + 部署”类项目时可以照着走的工作流。

- 网站：<https://quspirit.maniforld.com/>
- 烧录页：<https://quspirit.maniforld.com/flash>
- 代码仓库：<https://github.com/lx050/quspirit>（私有；只有一个分支 `claude/new-session-72427s`，也是默认分支）
- 给朋友的烧录教程（Claude Doc）：<https://claude.ai/artifact/2fLZ7HCAFb4PRwRqCdngh7>
- 吧唧固件来源：<https://github.com/Akira-TL/Xian-frim>（MIT）

> 时间说明：文中时间都取自会话记录的时间戳，是 **UTC**。北京时间要加 8 小时，例如“12-06 06:53”是北京时间 12-06 14:53。

---

## 目录

0. 这份文档依据什么写成
1. 题目从哪来
2. 工具清单
3. Agent 与分工
4. 时间线（逐轮）
5. 用户提过的要求与默认规则
6. 部署 / 交付流程
7. 可复用的工作流
8. 附录

另有三个专题小节放在第 6 节之后：

- 6A 硬件型号、开发环境、烧录方式
- 6B 固件版本记录与发布方法
- 6C 只在模拟或代码层面验证过、没有上真机的功能清单

---

## 0. 这份文档依据什么写成

| 来源 | 是什么 | 覆盖范围 | 可信度 |
|---|---|---|---|
| 对话记录 | Claude Code 会话的原始记录文件（`~/.claude/projects/-home-user-QuSpirit/2eee411f-….jsonl`），包含每条用户消息、每次工具调用及其结果 | 12-06 06:53 第一条消息到 12-10 写本文，**完整** | 高。中途有两次自动压缩上下文（12-06 15:27、16:34），但原始记录文件保留了压缩前的全部消息 |
| 提交记录 | `lx050/quspirit` 分支 `claude/new-session-72427s` 的 `git log`，共 13 个提交 | 12-06 07:20 到 17:29 | 高。每个提交都在对话记录里有对应命令 |
| CI 记录 | GitHub Actions `firmware` 工作流的 5 次运行（通过 `gh api` 读取） | 12-06 07:53 到 17:24 | 高 |
| 仓库内文件 | `README.md`、`docs/PRD.md`、`docs/ble-protocol.md`、`tools/*/README.md`、固件头部注释 | 截至最后一个提交 `c69ee93` | 高 |
| 线上实查 | 12-10 / 12-11 写本文时重新登录 VPS、调用 Cloudflare API、请求线上网站，核对第 6 节的每一项配置 | 当前状态 | 高。第 6 节的配置都是查出来的，不是凭记忆写的 |
| 用户上传 | PRD 文件、朋友的报错截图、记忆站设置页照片、朋友的串口日志（贴在消息里） | — | 高。截图和日志是用户转来的，不是我亲眼在设备上看到的 |
| 烧录教程 | Claude Doc《衢灵计划 · 硬件烧录与使用教程》 | 当前版本 | 高 |

**标注约定**

- 这个项目从空仓库开始（第一条命令的输出是 `No commits yet`），所有代码都在本次会话里写成。**不存在“只能从提交记录推断”的历史提交，也没有读不到的原始对话**，所以全文没有“据记录重建”的内容。
- 标“**推断**”的只有会话之外的事：PRD 是谁、用什么写的；朋友那边的操作细节；用户会话之后有没有做收尾操作。这些集中列在第 8.4 节“需要你补充的地方”。

---

## 1. 题目从哪来

### 1.1 素材

只有一份文件：`QuSpirit_PRD.md`（19,953 字节），用户在第一条消息里上传，现存于仓库 `docs/PRD.md`。

PRD 的要点：

- **背景**：网易智企帝王蟹黑客松（衢州站），赛道 E“AI+自由命题”。
- **概念**：以 AI 数字生命“城灵”为核心、电子吧唧为实体载体、衢州真实城市空间为游戏地图的文旅交互系统。
- **复用硬件**：现有的 ESP32-S3 电子吧唧。
- **体验闭环**：NFC 实景点位（记忆站）→ BLE → 游客端 → ClawHive Agent，涵盖城市探索、养成、文化传播和文创消费。
- **第 12 节 MVP 范围**：游客端领养与任务、记忆站触碰、AI 生成任务、吧唧显示与小游戏、运营后台。
- **第 13 节排期**：12 月 6 日定 PRD，7 日 UI、硬件及 Agent 方案，8 日基础 Demo，9 日 PDF 与录屏，10 日提交。

### 1.2 最初的需求原话

第一条消息只有文件引用，**没有任何文字**：

```
@".../0faf5ff1-QuSpirit_PRD.md"
```

所以“题目”就是 PRD 本身。我把它理解为：按 PRD 第 12 节的 MVP 范围做出一个能跑的原型，没有硬件也能完整演示。

第二条消息（12-06 07:26）才给出部署方向，原话见第 5 节。

### 1.3 用了什么工具想出来的

- **题目和 PRD**：PRD 由用户提供，是在会话之外写成的。用什么写、谁写的，本次会话里没有记录（**推断**：是参赛团队自己写的。需要你补充）。
- **从 PRD 到实现方案**：**没有用工具**。我读完 PRD 后直接按第 10 节技术架构、第 10.2 节 API、第 12 节 MVP 范围拆成后端、前端、模拟器、固件四块，没有用规划类 Agent、检索或脑暴工具。
- 唯一和“设计”相关的工具是 `dataviz` 技能（12-06 07:05）。它只用来定运营后台图表的配色和画法，不涉及题目本身。

---

## 2. 工具清单

### 2.1 实际用到的工具

调用次数统计到 12-10 开始写本文时，从对话记录逐条数出。

| 类别 | 工具 | 次数 | 用来做什么 |
|---|---|---|---|
| 主体 | Claude Code（网页版云端会话，Linux 容器） | — | 全部开发、部署、验证 |
| 命令行 | Bash | 228 | 见下表 |
| 文件 | Write / Read / Edit / Grep | 31 / 23 / 8 / 1 | 写源码；读截图、页面截图和日志；小改动 |
| 技能 | `dataviz` | 1 | 运营后台图表的配色校验（`validate_palette.js`）和图表规范 |
| 技能 | `anthropic-skills:docs` | 1 | 写给朋友的烧录教程 |
| 文档 | Claude Docs：batch / update / read / guide | 1 / 14 / 8 / 2 | 建教程骨架、逐节填写、按烧录页和经典 ESP32 两次改版 |
| Cloudflare | Cloudflare MCP：whoami / execute / docs | 1 / 6（写本文时另有 1 次只读核对） | 查账号下的域名、DNS、隧道；给隧道 `manifold-main` 加路由和 CNAME；查 Universal SSL 证书颁发机构 |
| 仓库接入 | add_repo / register_repo_root | 2 / 1 | 接入 `Akira-TL/xian-frim`（吧唧固件）和 `Lx050/maniforld-workflow`（本仓库） |
| 提问 | AskUserQuestion | 2 | ① 展示域名和 VPS 二选一（07:53，用户没回答就打断了，见第 4 轮）；② 国内镜像放哪里（17:09） |
| 搜索 | SearchPlugins / SearchMcpRegistry | 1 / 1 | 回答“Claude Code 有没有 tailscale 插件”：两处都没搜到 |
| 设备 | list_computer_folders | 1 | 看用户的 Mac 能否接入会话：没有在线的电脑 |
| 发送文件 | SendUserFile | 1 | 把记忆站固件 `merged.bin` 发给用户（后来被烧录页取代） |
| 工具加载 | ToolSearch | 4 | 加载 Cloudflare、Docs、插件搜索工具 |
| Notion | notion-get-context | 1 | 写本文前查有没有相关规范；没有用上的内容 |

Bash 里用到的命令行工具：

| 工具 | 用途 |
|---|---|
| git、git bundle | 提交、推送；把提交打包后用 scp 传给 VPS（VPS 拉不了私有仓库） |
| `gh api`（REST） | 查 CI 运行状态、下载 Artifacts、读 CI 日志、查仓库许可证 |
| uv、pytest | Python 后端依赖与测试（最终 12 项） |
| npm、Vite、tsc、oxlint | 前端搭建、构建、类型检查、lint |
| Playwright + Chromium | 端到端演示流程截图；烧录页自检（模拟串口设备）；吧唧封面传图测试；线上页面加载检查 |
| gcc | 把 xian-frim 固件里真实的封面传图与 JPEG 解码代码编译成主机程序做兼容性测试 |
| Python 3 + Pillow | 拼截图；把固件解码出的像素图拼成对比图；核对固件分段地址；生成固件清单 |
| curl | 下载 CA 根证书、探测线上接口、逐个下载线上固件核对 SHA-256、看缓存头 |
| tailscale / tailscaled | 容器以 userspace 模式加入用户的 tailnet，经 `tailscale nc` 连 VPS |
| ssh、scp、ssh-keygen | 生成部署专用密钥；登录 manifold 部署 |
| apt-get | 安装缺少的 `openssh-client` |
| openssl | 在 deploy.sh 里生成随机令牌（在 VPS 上执行） |
| pako（esptool-js 自带） | 估算烧录时串口要传的压缩数据量 |

### 2.2 考虑过但没用的

| 工具 / 方案 | 为什么没用 |
|---|---|
| **Vercel**（用户提到“不知道 Vercel 能不能部署”，会话里也有 Vercel 连接器） | 后端要保持 SSE 长连接推送、写本地 SQLite、跑后台 AI 任务，不适合无服务器平台；用户的域名和隧道都已在 Cloudflare，直接用现有 VPS 最省事 |
| **本地 arduino-cli 编译固件** | 12-06 07:27 下载 arduino-cli 的命令被自动模式安全检查拦下。我没有绕过，改为在 GitHub Actions 里编译（第 2 轮） |
| **乐鑫 QEMU 模拟器**（想在不接实物的情况下端到端测网页烧录） | 12-06 16:39 下载命令被安全检查拦下，没有绕过。烧录流程只用模拟设备自检，真机烧录由朋友完成 |
| **`tailscale ssh` 直接登录 VPS** | 12-06 15:49 被安全检查以“未授权访问”拦下：用户当时只给了入网命令，没明确说可以登录 VPS。等用户回复“可以登录manifold部署”后，改用普通 ssh + 专用密钥 + `tailscale nc` |
| **把用户的 Mac 接进会话 / SSH 到 Mac** | `list_computer_folders` 显示没有在线的电脑；从容器 SSH 到 Mac 既没有密码也没有密钥。改为让用户在 Mac 终端里自己执行一行命令，把公钥加到 manifold |
| **Tailscale 插件或连接器** | 插件目录和连接器目录都没有；容器里装 tailscale 命令行就够用 |
| **本地 Docker** | 容器里没有 Docker。我在干净的导出副本上手动执行 Dockerfile 的每一步来验证，真正的镜像构建在 VPS 上做 |
| **ESP-IDF 编译吧唧固件** | 不改朋友的固件，直接用 xian-frim 已发布的 cover-v9 烧录包；需要改固件时才需要 ESP-IDF 和实物 |
| **国内镜像**（阿里云 OSS、腾讯云 COS、npmmirror） | 代码已支持“镜像优先、本站兜底”；npmmirror 的文件接口对非白名单包返回 403；用户最后决定“就用 Cloudflare 吧”，镜像列表保持为空 |
| **用 Cloudflare 插件改缓存规则** | 不需要：源站返回 `Cache-Control: public, max-age=31536000, immutable` 后，Cloudflare 默认就会缓存 `.bin` |
| **Word / PDF 教程** | 教程要随烧录页改版反复修改，用 Claude Doc 可以在线改、直接分享 |
| **子 Agent** | 见第 3 节 |

---

## 3. Agent 与分工

**本项目一共派出 0 个子 Agent。** 所有工作都在一个主会话里按顺序完成。需要等待的事（CI 编译）用后台命令轮询，同时在主会话里写教程、改 README。

为什么不派：

1. **每一步都依赖上一步的真实反馈。** 典型的一条链是：烧录页上线 → 朋友插上板子 → 截图显示“检测到 ESP32” → 加经典 ESP32 固件 → 朋友烧录成功 → 串口日志暴露热点名 bug → 1.3.1。这条链没法并行。
2. **硬件、固件、网页、服务器共用同一套约定**：芯片名、烧录地址、`QS:` 串口协议、终端编号。拆给多个 Agent，它们各自要重新理解一遍，约定容易对不上。
3. **涉及凭据和线上环境。** Tailscale、SSH 密钥、Cloudflare 隧道、VPS 上的令牌，放在一个会话里管更容易控制不外泄。
4. **成本。** 每个子 Agent 都要从零读 PRD 和代码。

以后适合派 Agent 的环节：

| 环节 | 可以派的 Agent | 理由 |
|---|---|---|
| 读一个陌生的大仓库（本次的 xian-frim 是完整的 ESP-IDF 项目） | Explore（只读搜索） | 只要结论：GATT UUID、包格式、状态码、烧录地址，不必把文件塞进主会话 |
| PRD 到 MVP 的拆分 | Plan | 先出模块与接口清单，主会话再按清单实现 |
| 后端与前端同时写（接口已定的前提下） | 两个通用 Agent，各用独立 worktree | 文件不重叠，最后由主会话合并、跑端到端测试 |
| 部署后的线上核对 | 一个通用 Agent 跑 `scripts/verify-live-firmware.sh` 和页面检查 | 清单固定，可以独立跑 |
| 部署前代码审查 | `/code-review` | 本次没有做独立审查，第 3 轮“芯片前缀匹配”的隐患是我自己写测试时才发现的 |

---

## 4. 时间线（逐轮）

每一轮按“用户说了什么（原话）→ 怎么理解 → 做了什么、为什么这样选 → 产出 → 怎么验证”记录，坑和修复写在对应的轮里。

### 第 1 轮（12-06 06:53–07:20）：从 PRD 到可运行的 MVP

- **原话**：`@".../0faf5ff1-QuSpirit_PRD.md"`（只有文件，没有文字）
- **理解**：按 PRD 第 12 节做 MVP。比赛排期是 8 日出 Demo、9 日录屏，所以第一目标是“没有硬件也能一台电脑演示完整闭环”。
- **做了什么、为什么**
  - 仓库是空的（`No commits yet`），从零搭：`server/`（FastAPI + SQLAlchemy + SQLite，uv 管理）、`web/`（React 19 + Vite + TypeScript + Tailwind）、`firmware/memory_station/`。
  - **后端**：PRD 10.2 节的全部接口；NFC 事件按 `event_id` 幂等；指令队列和回执；SSE 实时推送。
  - **Agent 层**：主控 Agent + 11 个 Skills。
    - LLM 提供方三种：默认 `mock`（离线模板）、`openai_compat`、`clawhive`（PRD 里接口待定，先占位，调用时退回模板）。
    - 护栏：题目只能出自已审核的知识库；答案只存服务端，由服务端判分；超出点位上限的奖励裁掉；吧唧没有的游戏换成已有的。
  - **文化内容**：全部标 `demo_draft`（待专家审核）。没把握的史实（如天王塔）不写细节。
  - **前端**：
    - 游客端 `/app`、运营后台 `/admin`；
    - 两个模拟器 `/station`（记忆站）和 `/badge`（吧唧）；
    - 4 个城灵 × 4 个成长阶段 × 4 种人格分支的原创 SVG。
  - **运营后台图表**：先加载 `dataviz` 技能，校验品牌青色的对比度，图上直接标“模拟数据”。
  - **记忆站固件初版**：ESP32-C3 + PN532 + OLED，HTTPS 上报，NVS 离线队列。当时没有版本号，没编译过。
  - **文档与部署文件**：BLE 协议草案、Dockerfile、中文 README（逐项写明 MVP 完成情况和没验证的部分）。
- **产出**：提交 `bcbc225`（73 个文件，+10,490 行）。
- **验证**
  - pytest 7 项通过。
  - Playwright 开三个标签页（游客端、记忆站、吧唧），把三站流程从头跑到尾，没有控制台报错，截图逐张看过。
- **坑**
  - 第一次 e2e 里 AI 助手那步失败。原因是 `text=生成活动草案` 匹配到了空状态提示，没点到按钮。这是测试选择器的问题，不是应用的 bug，改成 `locator('button', { hasText })`。
  - 截图里进化浮层透出底下的题目文字，地图上虚线路线穿过不在路线上的天王塔。都改了。

### 第 2 轮（12-06 07:26–07:53）：部署准备

- **原话**：「现在我肯定先用现有的设备，我有一台 VPS 和 Cloudflare，不知道 Vercel 能不能部署，就先把能部署的都部署上去，缺少的硬件我们后面再补。固件烧录可以直接把部署后的信息烧录上去，应该支持直接联网。最终展示的域名肯定绑定到 Cloudflare 上，也就是在我的子域名下再新增一个子域名。」
- **理解**
  - 用现有 VPS 和 Cloudflare 上线；
  - 固件默认指向线上地址，开机能联网；
  - 域名用用户自己域名下的子域名；
  - Vercel 待评估。
- **做了什么、为什么**
  - Cloudflare MCP 只读查询：
    - 账号下有 3 个域名：maniforld.com、hyxs.us.ci、hyxs.art；
    - 隧道 `manifold-main` 由 Cloudflare 远程管理，已经挂了十几个 maniforld.com 子站，出口是 VPS 的公网 IP。
    - 所以新站只要在这条隧道上加一条路由。
  - **想在容器里装 arduino-cli 编译固件，被安全检查拦下** → 改成 GitHub Actions 编译（`firmware.yml`）。好处是以后每次改固件都自动出可烧录文件。
  - **公网访问控制**：运营后台、记忆站模拟器、演示重置需要 `QS_ADMIN_TOKEN`；实体记忆站上报需要 `QS_TERMINAL_KEY`。
  - **部署文件**：`deploy/docker-compose.yml` 只绑定 `127.0.0.1:8710`，可选自带 cloudflared。`deploy/deploy.sh` 幂等，首次运行自动生成随机令牌。
  - **记忆站固件 1.1.0**：
    - 热点配网页，Wi-Fi、服务器地址、终端编号、密钥存在 NVS；
    - 请求头带 `X-Terminal-Key`；
    - 内置 Cloudflare 边缘证书可能用到的根 CA（`certs.h`：Let's Encrypt、Google Trust Services、SSL.com 三家的根证书）。
    - 证书先查了 Cloudflare 文档里 Universal SSL 的颁发机构，再下载根证书，对线上真实证书链做了校验。
  - 容器里没有 Docker，所以在干净的导出副本上手动执行 Dockerfile 的每一步，再用设好令牌的生产方式启动，检查访问控制。
- **产出**：提交 `ce91a5f`。
- **验证**：加访问控制测试，pytest 通过；浏览器检查令牌门禁。
- **悬而未决**
  - 07:53 用 AskUserQuestion 问用户两件事：展示域名（推荐 `quspirit.maniforld.com`）和部署到哪台 VPS（推荐跑 `manifold-main` 的那台）。
  - 用户没回答，在 15:25 打断了这次提问。
- **坑**：推送后 CI 第一次失败（run 47625047616）。中文字库让固件超过了默认 1.2MB 应用分区。第 3 轮修复。

### 第 3 轮（12-06 15:25–15:42）：接入实物吧唧固件 xian-frim

- **原话**：「https://github.com/Akira-TL/Xian-frim这个仓库是经过验证的，可以完成的，可以参考，或者照搬，因为这个是我写的，另一个朋友写的，另一个提供给我们了」
- **理解**：这是 PRD 里的 ESP32-S3 吧唧的真实固件，而且已经验证过。网页端要按它的协议对接，而不是用我起草的 BLE 协议。
- **做了什么、为什么**
  - `add_repo` 接入，克隆到本地，读 README、网页蓝牙层、固件 BLE 服务和封面传图服务。
    - **结论**：公开烧录包不带设备密钥，签名控制通道用不了。
    - 但“封面传图”通道不需要密钥，所以网页把游客当前的城灵画成 360×360 JPEG 推上去，吧唧首页就显示这只城灵。
  - 固件做不到的指令（播放动画、按任务解锁游戏）如实标成 `unsupported`，不假装执行了。
  - 吧唧没有 NFC 芯片 → 背面贴 NTAG 贴纸。服务端记录未登记的 UID，运营后台可以把贴纸登记到某个吧唧；记忆站碰到未登记贴纸时显示 UID 尾号。
  - **兼容性测试**
    - 把固件里真实的 `cover_transfer.c`、`cover_jpeg.c` 和 LVGL 9.3.0 的 tjpgd 用 gcc 编成主机程序；
    - 让 Chromium 运行网页真实的 `renderCoverJpeg` 和 `uploadCover`，逐包交给固件代码处理；
    - 保存为 `tools/badge-cover-check/`，可以反复跑。
  - **发现固件里可能有红蓝颠倒的 bug**：tjpgd 输出 B,G,R，而 `cover_jpeg.c` 把 `rgb[0]` 当 R；他们的测试只检查绿色通道。网页端先默认对调红蓝抵消，留一个开关。
  - CI 改用 `PartitionScheme=huge_app`（3MB 应用分区）。
  - **Cloudflare**：在隧道 `manifold-main` 的兜底规则前插入 `quspirit.maniforld.com → http://127.0.0.1:8710`，并建代理 CNAME（脚本 `scripts/cf-add-tunnel-route.js`）。原有 12 条路由没动。
    - **注意**：域名是我按用户“在我的子域名下再新增一个子域名”和第 2 轮的推荐项定的，**用户没有在提问里明确选过**。
  - 写明 Vercel 不适用的原因（见 2.2）。
- **产出**：提交 `876d72b`、`26658c3`；CI run 47668049307 成功，固件占 flash 45%。
- **验证**
  - 封面测试：5 种城灵形态都能保存并解码，“恢复默认封面”正常。
  - 模拟蓝牙设备走完“连接 → 推送 → 触碰 → 觉醒 → 自动刷新 → 回执”。
  - pytest 12 项通过。
  - 域名此时返回 502，因为 VPS 上还没跑服务。
- **坑**
  - 测试里 sticker 的终端号写成了 `T-QZ-001`，实际是 `terminal_qz_001`。
  - Node ESM 不认 `NODE_PATH` → 改用 `createRequire` 加载 Playwright。
  - 加了 `react-dom/server` 后主包超过 500KB → 改为生成封面时才动态加载，主包回到 368KB。
  - 容器里没有 `sqlite3` 命令 → 用 Python 读数据库。

### 第 4 轮（12-06 15:49–15:50）：加入 Tailscale

- **原话**：`curl -fsSL https://tailscale.com/install.sh | sh && sudo tailscale up --auth-key=tskey-auth-…（已打码）`
- **理解**：用户希望我经 Tailscale 连上 VPS。
- **做了什么**
  - 容器没有 systemd 和 TUN，所以用 `tailscaled --tun=userspace-networking` 后台运行，以 `quspirit-claude`（100.95.126.38）入网，能看到 `manifold`（100.71.229.2）。
  - 接着试 `tailscale ssh root@manifold`，被安全检查以“未授权访问”拦下：用户只给了入网命令，没说可以登录 VPS 操作。**没有绕过**，停下来说明情况，请用户明确授权。
- **坑**：auth key 明文出现在聊天里。我建议用户到 Tailscale 后台撤销它。本文和脚本里一律不写真实密钥。

### 第 5–8 轮（12-06 15:50–16:02）：怎么让我登上 VPS

| 时间 | 原话 | 理解与回应 |
|---|---|---|
| 15:50 | 「呃，我需要如何做」 | 给两种做法：① 用户在 VPS 上 `gh auth login` 后克隆并运行 `deploy.sh`；② 开启 Tailscale SSH，把 ACL 的 ssh 规则设为 `accept`，然后授权我登录 |
| 15:56 | 「我tailscale的账号是多少」 | 从本机 `tailscale status --json` 读出：账号是用 GitHub 账号 Lx050 登录的，没有单独密码。说明后台地址，以及撤销 key 的位置 |
| 15:57 | 「Claude Code有tailscale的插件吗」 | 用 SearchPlugins 和 SearchMcpRegistry 查，都没有。说明不需要插件，卡住的是授权和 VPS 设置 |
| 16:01 | 「可以通过我的 Mac 终端去开启 manifold 的 tailscan SSH」 | 给出在 Mac 上 `ssh root@manifold` 后执行 `tailscale set --ssh`、再改 ACL 的步骤 |
| 16:01 | 「你可以通过连接Mac，SSH到Mac应该是可以的」 | `list_computer_folders` 显示没有在线的电脑，从容器 SSH 到 Mac 也没有凭据。改为在容器里生成部署专用密钥 `quspirit_deploy`（ed25519），请用户在 Mac 上执行一行命令，把公钥追加到 manifold 的 `authorized_keys` |

- **坑**：容器里没有 `ssh-keygen` → `apt-get install openssh-client`。

### 第 9 轮（12-06 16:21）：用户把说明文字粘进了终端

- **原话**：贴回终端输出：「Continue? [y/N] y / 2.: command not found / Command 'ssh:' not found… / {action:: command not found / ]: command not found / root@manifold:~#」
- **理解**：用户已经登录在 manifold 上，并执行了 `tailscale set --ssh`。后面的报错是把编号、`ssh:` 和 JSON 片段一起粘了进去，没有造成任何改动。
- **做了什么**：只给一行能直接粘贴的命令（追加公钥），并请用户回复授权语。
- **教训**：给非技术用户的命令要**单独放一个代码块、只放这一条命令**，说明文字不要混在同一块里。

### 第 10 轮（12-06 16:21–16:23）：第一次部署上线

- **原话**：「可以登录manifold部署」
- **理解**：明确授权，范围是“登录 manifold 并部署”。
- **做了什么、为什么**
  1. 写 `~/.ssh/config`（见 `scripts/ssh-config.example`），经 `ProxyCommand tailscale nc %h %p` 连接。
  2. **tailscaled 已经退出**（容器被回收后重建过）。用已保存的状态文件重启，不需要再输 auth key。
  3. 先只读检查 VPS：主机名、公网 IP、Docker、Compose、磁盘、内存、8710 端口有没有被占用。
  4. VPS 上没有 GitHub 凭据，仓库又是私有的，所以在容器里 `git bundle create` 打包分支，scp 过去再 `git clone`，然后把 origin 改回 GitHub 地址。
  5. 运行 `deploy/deploy.sh`：构建镜像、生成 `.env` 和两个令牌、启动容器、等健康检查通过。
- **产出**：<https://quspirit.maniforld.com> 上线，容器 `quspirit-app-1`，数据卷 `quspirit_data`。
- **验证**
  - 公网逐个请求页面和接口：`/api/health`、`/`、`/app`、`/admin`、`/station`、`/badge`；
  - 带令牌和不带令牌各请求一次，确认访问控制生效；
  - 确认 SSE 能经 Cloudflare 推送；
  - 无头浏览器打开首页和运营后台，没有报错。
- **坑（重要）**
  - 这一轮我把 `deploy.sh` 输出的两个令牌**直接贴在了回复里**，令牌因此出现在聊天记录中。我在回复里建议正式展示前更换（删掉 `.env` 里这两行再跑 `deploy.sh`）。
  - 从下一次部署起，输出都写进 `/root/quspirit-deploy.log`，屏幕上用 `grep -vE "QS_(ADMIN_TOKEN|TERMINAL_KEY)="` 滤掉令牌行。
  - 之后需要终端密钥时，让用户自己执行 `ssh root@manifold "grep QS_TERMINAL_KEY /root/QuSpirit/deploy/.env"` 查看。

### 第 11 轮（12-06 16:28）：吧唧能不能直接联网远程控制

- **原话**：「吧唧配好之后，它内部应该是有 WiFi 的，对吧？我是可以直接远程去控制它」
- **理解**：这是要先查清事实再回答的问题，不是改代码的任务。
- **做了什么**
  - 读 xian-frim 的 `main/application.cc` 和 `docs/adr/0002`。
    - 硬件有 Wi-Fi，但这版比赛固件在 `esp32s3-chat-badge` 板型上只启动 BLE，直接 `return`，不会执行 `StartNetwork()`。
    - ADR 0002 记录了原因：Wi-Fi 配网、音频、屏幕、蓝牙同时启动时内存不足、看门狗报警。
  - 说明现在的“远程”是经手机蓝牙中转：后台指令先进服务器队列，开着 `/app` 的手机再转给吧唧。
  - 也列了让吧唧独立联网需要做的事和风险，没有动手改。
- **产出**：只回答，没有改代码。

### 第 12 轮（12-06 16:30–16:35）：给朋友的烧录教程

- **原话**：「哦对，那我要不要写一个教程，直接发给我朋友让他去烧录？写一个文档，详细说明怎么烧录、烧录之后该怎么做，以及怎么用」
- **做了什么**
  - 加载 docs 技能，先建 Claude Doc 骨架，再逐节写：准备清单 → 烧录吧唧 → 烧录记忆站 → 贴 NFC 贴纸并登记 → 走一遍游客流程 → 故障排查、网址与编号对照、验收清单。
  - 排查表里记忆站屏幕上的提示文字，是逐条照固件代码写的。
  - 从 CI 下载记忆站 `merged.bin`，用 SendUserFile 发给用户。
  - 终端密钥和运营令牌不写进文档，请用户私下发给朋友。
- **产出**：教程 <https://claude.ai/artifact/2fLZ7HCAFb4PRwRqCdngh7>；提交 `92eb8d7`（把 `dist-firmware/` 加入 `.gitignore`，4MB 的编译产物不进仓库）。

### 第 13 轮（12-06 16:35–16:48）：一键烧录网页 `/flash`

- **原话**：「我们能不能简单一点？比如专门做一个用于烧录的网页，用户只要点一下，就自动用脚本开始跑：先检查有没有 ESp 烧录工具，有的话直接调用其命令行接口使用；没有的话就去下载。这样，我们就是把用户当成什么都不懂的小白。」
- **理解**
  - 目标是“小白点一下就能烧”。
  - 但“网页检查并下载 esptool、调用命令行”做不到：浏览器沙盒不能在用户电脑上执行命令或安装软件。
  - 等价且更简单的做法：Chrome / Edge 自带 Web Serial，esptool 有官方 JS 版 esptool-js，网页自己就能烧，用户什么都不用装。
- **做了什么、为什么**
  - **记忆站固件 1.2.0**（`3143933`）：加 USB 串口配置协议，烧完不用再连热点配网。
    - `QS?` → `QS:INFO {...}`
    - `QS:SCAN` → `QS:NETS [...]`
    - `QS:SET {...}` → `QS:OK` / `QS:ERR 原因`
    - 设备同时打印 `[OLED] a | b | c` 镜像屏幕内容；
    - `setRxBufferSize(1024)` 防止长 JSON 被截断。
  - **吧唧固件**：xian-frim 是 MIT 许可，把 cover-v9 烧录包的 5 个分段连同 `LICENSE.txt` 放进 `web/public/firmware/badge-cover-v9/`。地址取自它的 `flasher_args.json`。固件头是 DIO / 80MHz / 16MB，烧录时保持原样。
  - **`tools/firmware-manifest.py`**：生成 `manifest.json`，里面有每个分段的地址、大小和 SHA-256。
  - **烧录页**（`00f6072`）
    - esptool-js 0.7.1 只在打开 `/flash` 时加载；
    - 按芯片名判断是吧唧还是记忆站；
    - 下载后先核对 SHA-256，写入后用 MD5 让芯片再核对一遍（自写 `md5.ts`）；
    - 不整片擦除，保留吧唧进度和记忆站设置；
    - 波特率 460800，ROM 115200，写完硬复位；
    - 常见错误都配了中文下一步提示；
    - 记忆站烧完直接在页面里扫 Wi-Fi、填设置，轮询设备状态，等它真的连上网才显示“已联网”。
  - **自检 `tools/flash-page-check/check.mjs`**：Playwright 加模拟串口设备，覆盖 MD5、地址、篡改、不支持的浏览器、记忆站配置、重启后重连、Wi-Fi 连不上。
  - 部署到 manifold（增量 bundle，见第 6 节），并把教程里手动填地址烧录的步骤换成烧录页的用法。
- **验证**
  - 自检全部通过；
  - CI run 47674313283 成功，没有警告；
  - 线上 9 个固件文件逐个下载核对 SHA-256，全部一致；
  - 无头浏览器打开线上 `/flash` 正常。
- **坑**
  - **想下载乐鑫 QEMU 做端到端模拟，被安全检查拦下**，没有绕过。真机写入这一步因此只能靠实物验证，已在回复里写明。
  - `erasableSyntaxOnly` 不允许构造函数参数属性 → 改成显式字段。
  - 自检里“不支持 Web Serial”的判断要等待渲染；本机调试时要保留设备原服务器地址；残留的 vite 进程占着端口 → 杀掉后直接运行 `node_modules/vite/bin/vite.js`。
  - 端口在复位时会断开 → 复位阶段容忍端口丢失。
  - Python urllib 下载线上固件得到 403，是 Cloudflare 拦了默认 UA → 改用 curl。
  - Claude Docs 改表格时 guard 不匹配：列表项要按词的 id 定位；一处文字被误显示成代码样式，改用 markdown 重写修正。

### 第 14 轮（12-06 16:49–16:56）：朋友的板子是经典 ESP32

- **原话**：「哎，或者我朋友他是这么做的」，随后一张截图：烧录页提示“这不是衢灵的设备（检测到 ESP32）”。
- **理解**
  - 第一句没写完，先问清楚。截图到了以后就明白了：朋友插的是经典 ESP32，不是吧唧用的 S3，也不是记忆站用的 C3。
  - 先排除是不是网页认错了芯片：读 esptool-js 的 `detectChip`，确认识别没问题。
- **做了什么、为什么**
  - **记忆站固件 1.3.0**（`a9026ea`）：用 `#if CONFIG_IDF_TARGET_ESP32` 为经典 ESP32 单独配引脚（SDA 21、SCL 22、LED 25/26、蜂鸣器 27、BOOT 0）。经典 ESP32 的 GPIO6–11 接板载闪存，C3 那套 GPIO8/10 不能用。
  - CI 改成矩阵，同时编译 esp32c3 和 esp32。经典 ESP32 的引导程序在 `0x1000`，C3 在 `0x0`。
  - **修了一个隐患**（`ccb3325`）：原来按“芯片名开头相同”匹配，而 `ESP32-S3` 也以 `ESP32` 开头，加了经典款以后吧唧可能被认成记忆站。改为 `targetForChip` 精确匹配，自检专门测这一项。
  - 教程接线表加“接经典 ESP32”一列，准备清单和常见问题同步改。
- **验证**：CI run 47675585504 两种芯片都成功；从 merged.bin 核对 4 个分段的偏移；自检 15 项全部通过；线上 13 个固件文件 SHA-256 一致。

### 第 15 轮（12-06 16:56）：确认 ESP32-D0WD-V3 能刷

- **原话**：「不会是新面高速，我这个确实是金陵哈。可不可以识别到这个也能收录进去？我觉得不重要吧，应该是可以刷进去的芯片：ESP32-D0WD-V3 (revision 3)」
- **理解**：语音输入有错字（“新面高速”“金陵”，推断原意是“芯片型号”“经典”之类）。核心问题是：这颗芯片能不能刷。
- **做了什么**：查 esptool-js 的 `CHIP_NAME`。D0WD-V3 属于经典 ESP32 系列，上一轮已经支持，让朋友刷新页面再点一次就行。再次强调接线要按经典 ESP32 那一列。

### 第 16 轮（12-06 17:05）：网页烧录是不是特别慢

- **原话**：「网页烧录是不是特别慢」
- **做了什么**
  - 按实际固件计算压缩后大小和串口时间（脚本 `scripts/flash-speed-estimate.js`）：
    - 吧唧：5.08MB，压缩后 2.99MB，460800 下约 68 秒；
    - 记忆站：约 1.4MB，压缩后 0.87MB，约 20 秒。
  - 结论：网页烧录和命令行 esptool 用的是同一套协议和波特率，不算慢。慢的话要看卡在“下载”还是“写入”。

### 第 17 轮（12-06 17:07–17:12）：国内镜像

- **原话**：「没错，可以把固件放在国内下载较快的位置」
- **做了什么、为什么**
  - 页面先做好（`70d4e9e`）：`/firmware/mirrors.json` 里的镜像排在前面，本站兜底；10 秒没有进度就换下一个；每个文件都核对 SHA-256，所以放在哪里都不怕被替换。
  - 自检加了三种情况：镜像正常、镜像文件被篡改（同样大小只改一个字节）、镜像 404。
  - 试了 npmmirror：文件接口对非白名单包返回 403，不能用。
  - 用 AskUserQuestion 问镜像放哪里，选项是阿里云 OSS、腾讯云 COS、自有服务器、自己上传。
- **用户回答**：「1. Cloudflare这个下载快不快」
- **回应**：我这台机器在海外，测不出国内速度。给了吧唧最大的那个文件的直链，请朋友自己点一下测速。

### 第 18 轮（12-06 17:13–17:15）：就用 Cloudflare

- **原话**：「但其实可以了，就用 Cloudflare 吧，你反正有我的插件」
- **理解**：不做国内镜像。真正影响速度的是 Cloudflare 有没有把文件缓存在边缘节点。
- **做了什么**
  - 查线上响应头，发现固件只缓存 4 小时。
  - 服务端给 `firmware/` 下带版本号目录的文件加 `Cache-Control: public, max-age=31536000, immutable`；`manifest.json` 和 `mirrors.json` 设为 `no-cache`（`ac61152`）。
  - 说明这件事用不上 Cloudflare 插件，源站返回缓存头就够了。
- **坑**：部署时 **tailscaled 又退出了**，scp 报 `failed to connect to local tailscaled`。用已保存的状态重启（脚本 `scripts/tailscale-up.sh`）。
- **验证**：pytest 12 项通过；线上 `.bin` 返回长期缓存头且 `cf-cache-status: HIT`，清单返回 `no-cache` 和 `DYNAMIC`。

### 第 19 轮（12-06 17:18）：“这是在干嘛”

- **原话**：「这是在干嘛」，附记忆站设置页照片（页面底部显示 v1.3.0）。
- **理解**：烧录已经成功，朋友停在了 USB 设置表单这一步。
- **回应**
  - 逐项解释怎么填：Wi-Fi 名称（只扫得到 2.4GHz 的网络）、密码、站点编号、终端密钥、服务器地址（已自动填好）。
  - 终端密钥让用户自己用 ssh 命令从 VPS 读出来，再私下转给朋友，不在聊天里贴。

### 第 20 轮（12-06 17:23–17:24）：真机串口日志

- **原话**：贴回记忆站完整启动日志（经典 ESP32，v1.3.0）。
- **分析**
  1. **烧录成功**：固件 v1.3.0 正常启动。
  2. **USB 配置成功**：`QS:INFO` 读到状态，`QS:NETS ["www","ljhi"]`，`QS:OK` 后重启。
  3. **联网成功**：重启后连上“www”，屏幕显示“等待触碰… | qz_001 | 在线”。
  4. **PN532 没检测到**：“未检测到 PN532 / 请检查 I2C 接线”。给出排查：SDA 21、SCL 22、拨码开关拨到 I2C、接好后按 EN 复位。
  5. **发现固件 bug**：配网热点名是 `QuSpirit-Setup-0000`，应该带 MAC 后四位（`5E70`）。同一份日志里 `QS:INFO` 报的 MAC 是对的。
- 问用户要不要修。

### 第 21 轮（12-06 17:24–17:30）：固件 1.3.1

- **原话**：「要」
- **做了什么**
  - **原因**：热点名用的是 `WiFi.macAddress(uint8_t*)` 数组写法，在经典 ESP32 上这个时机读到全 0；`QS:INFO` 用的是返回 String 的写法，结果正确。
  - **修复**：热点名也改用 String 写法，截取后四位（`650d02e`）。
  - CI run 47678978745：两种芯片都通过。
  - 下载产物，核对偏移，并确认应用镜像里含 `1.3.1`；替换网页固件目录，重新生成清单（`c69ee93`）；部署。
- **验证**：自检全部通过；线上 8 个记忆站固件文件 SHA-256 一致。
- **说明**：这个修复**没有在真机上验证**。热点名只在进入热点配网模式时才看得到，USB 配置走不到那一步。朋友那台已经用 USB 配好并联网，不急着重烧。

### 第 22 轮（12-10 16:06 起）：本文

- **原话**：见第 5 节第 12 条（完整需求较长，这里不重复）。
- **做了什么**
  - 接入本仓库，读 `biographies/WORKFLOW.md` 和 `biographies/scripts/README.md` 的写法。
  - 从原始对话记录抽出 25 条用户消息、统计工具调用次数、生成精简时间线。
  - **实查配置**
    - 重启 tailscaled 后登录 VPS：看部署 HEAD、`.env` 的键名（不看值）、容器、数据卷、Compose 项目、cloudflared、系统版本；
    - Cloudflare API 只读查隧道、路由、DNS、SSL 模式；
    - 线上请求健康检查、缓存头，逐个核对固件 SHA-256；
    - 下载 CI 产物复核偏移。
  - 重跑 pytest（12 项通过）和烧录页自检（18 项全部通过）。
  - 把会话里实际用过的命令整理成 `scripts/`，只读的几个重新跑过。

---

## 5. 用户提过的要求与默认规则

### 5.1 原话逐条

| # | 时间 | 原话 | 落实 |
|---|---|---|---|
| 1 | 12-06 06:53 | （上传 PRD，无文字） | 按 PRD 第 12 节做 MVP |
| 2 | 07:26 | 「现在我肯定先用现有的设备，我有一台 VPS 和 Cloudflare，不知道 Vercel 能不能部署，就先把能部署的都部署上去，缺少的硬件我们后面再补。」 | VPS + Cloudflare 隧道；硬件先用模拟器 |
| 3 | 07:26 | 「固件烧录可以直接把部署后的信息烧录上去，应该支持直接联网。」 | 固件默认服务器地址是 `https://quspirit.maniforld.com`，内置根证书 |
| 4 | 07:26 | 「最终展示的域名肯定绑定到 Cloudflare 上，也就是在我的子域名下再新增一个子域名。」 | `quspirit.maniforld.com` |
| 5 | 15:25 | 「https://github.com/Akira-TL/Xian-frim这个仓库是经过验证的，可以完成的，可以参考，或者照搬」 | 不改它的固件，网页按它的协议对接；烧录包原样发布并附许可证 |
| 6 | 16:21 | 「可以登录manifold部署」 | 收到这句才登录 VPS |
| 7 | 16:30 | 「写一个文档，详细说明怎么烧录、烧录之后该怎么做，以及怎么用」 | Claude Doc 教程 |
| 8 | 16:35 | 「用户只要点一下，就自动用脚本开始跑」「我们就是把用户当成什么都不懂的小白」 | `/flash` 一键烧录，零安装，中文错误提示 |
| 9 | 16:56 | 「可不可以识别到这个也能收录进去？…应该是可以刷进去的芯片：ESP32-D0WD-V3 (revision 3)」 | 支持经典 ESP32 |
| 10 | 17:07 / 17:13 | 「可以把固件放在国内下载较快的位置」→「但其实可以了，就用 Cloudflare 吧」 | 镜像能力保留、列表为空；改为长期边缘缓存 |
| 11 | 17:24 | 「要」 | 修热点名，发布 1.3.1 |
| 12 | 12-10 16:06 | 「请把这个项目从开始到现在的全过程，整理成一份工作流文档，放进仓库 Lx050/maniforld-workflow。…完成后：在 maniforld-workflow 开 PR 并直接合并，然后告诉我链接，以及哪些地方是推断的、需要我补充的。」 | 本文；要求逐项写在第 0、1、2、3、4、5、6、6A、6B、6C、7、8 节 |

其余消息是提问（“我需要如何做”“我tailscale的账号是多少”“Claude Code有tailscale的插件吗”“网页烧录是不是特别慢”“这是在干嘛”），或者是转来的截图和日志，不算要求，回应写在第 4 节。

### 5.2 归纳成以后默认执行的规则

1. **先用现有的基础设施**：VPS、Cloudflare 隧道、已有域名。新平台（Vercel、对象存储、国内镜像）只在有实测需要、并且用户同意时才加。
2. **缺硬件不等硬件**：每种设备先做网页模拟器，演示闭环先跑通；固件和网页共用同一套协议，实物到了直接换上。
3. **设备默认就能用**：固件里预置线上地址和根证书，烧完填 Wi-Fi 就能联网；能在网页里配置的，就不让用户连热点。
4. **已验证的代码优先**：别人验证过的固件不改，按它的协议对接；做不到的功能如实标 `unsupported`，不假装。
5. **登录服务器、改线上配置之前要有明确授权**。授权范围以原话为准；被安全检查拦下就停，说明情况，不绕过。
6. **用户是小白**：零安装；一个按钮；一个代码块里只放一条命令；每个错误都给出中文的下一步。
7. **兼容用户手上真实的板子**：芯片按名称精确匹配，不同芯片用不同固件和引脚，地址从构建产物里核对，不靠猜。
8. **密钥不进聊天、不进文档、不进仓库**：部署输出写日志、滤掉令牌行；需要密钥时让用户自己从服务器读。
9. **每次发布都核对线上**：逐个下载文件比对 SHA-256、看缓存头、请求健康检查，不以“部署脚本退出码为 0”为准。
10. **如实区分“测过”和“没测过”**：每次回复都单独列出没在真机上验证的部分（汇总见 6C）。
11. **从日志里发现的问题，先说明、问一句再修**，修完同样走 CI → 核对 → 部署 → 线上核对。

---

## 6. 部署 / 交付流程

本节的配置都在 12-10 / 12-11 实际查过：VPS 用 ssh，Cloudflare 用 API，网站用 curl，CI 用 `gh api`。

### 6.1 总览

```
本地（会话容器）                   GitHub                          VPS manifold                         Cloudflare
───────────────                 ─────────                       ────────────                         ──────────
git commit ─── git push ──────▶ lx050/quspirit
                                  claude/new-session-72427s
                                  └─ firmware/** 有改动时
                                     Actions 编译两种记忆站固件 ──▶ Artifacts
下载 Artifacts、核对偏移、放进
web/public/firmware、生成清单、
提交并推送
git bundle（增量）── scp ──────────────────────────────────▶ /root/QuSpirit
                                                              git fetch bundle + merge --ff-only
                                                              deploy/deploy.sh
                                                              docker compose up -d --build
                                                              127.0.0.1:8710 ◀── cloudflared ◀── 隧道 manifold-main
                                                                                                  quspirit.maniforld.com
```

### 6.2 第一步：提交并推送

```bash
cd /home/user/QuSpirit
git add -A && git commit -m "<说明>"        # 提交信息末尾带会话的署名行
git push -u origin claude/new-session-72427s
```

- 仓库 `lx050/quspirit` 是私有的。只有一个分支 `claude/new-session-72427s`，它也是默认分支。本项目没有开过 PR，VPS 直接部署这个分支。

### 6.3 第二步：固件 CI（只在 `firmware/**` 或工作流文件有改动时触发）

`.github/workflows/firmware.yml` 的实际配置：

| 项 | 值 |
|---|---|
| 触发 | `push` 且路径匹配 `firmware/**`、`.github/workflows/firmware.yml`；也可手动 `workflow_dispatch` |
| 运行环境 | `ubuntu-latest` |
| 矩阵 | `esp32c3`：`esp32:esp32:esp32c3:CDCOnBoot=cdc,PartitionScheme=huge_app`；`esp32`：`esp32:esp32:esp32:PartitionScheme=huge_app` |
| 工具链 | `arduino/setup-arduino-cli@v2`；附加板卡地址 `https://espressif.github.io/arduino-esp32/package_esp32_index.json`；`esp32:esp32@3.3.5` |
| 库 | `Adafruit PN532`、`ArduinoJson`、`U8g2` |
| 编译 | `arduino-cli compile --fqbn … --export-binaries --warnings default firmware/memory_station` |
| 产物 | `memory_station-esp32c3`、`memory_station-esp32`，每个包含 bootloader、partitions、boot_app0、应用和 merged 五个 `.bin` |

取产物并放进网站：

```bash
scripts/fetch-ci-firmware.sh <run_id> 1.3.1 --stage   # 等 CI 完成、下载、核对偏移与版本号、放进 web/public/firmware/station-1.3.1-*/
# 然后：改 tools/firmware-manifest.py 里的目录与版本 → 运行它 → git rm 旧版本目录
python3 tools/firmware-manifest.py
cd web && npm run build && node ../tools/flash-page-check/check.mjs     # 自检必须“全部通过”
```

### 6.4 第三步：传到 VPS

前提：

1. 容器里 tailscaled 在运行（`scripts/tailscale-up.sh`）；
2. `~/.ssh/config` 有 `Host manifold`（`scripts/ssh-config.example`）；
3. 部署公钥已在 manifold 的 `/root/.ssh/authorized_keys` 里（注释为 `quspirit-claude-deploy`，12-10 核对时仍在）。

```bash
# 首次：整个分支打包、clone
scripts/deploy-first.sh
# 之后：从 VPS 当前 HEAD 打增量包、fast-forward、部署
scripts/deploy-update.sh
```

会话里实际执行的形式：

```bash
git bundle create qs.bundle <VPS 上的 HEAD>..claude/new-session-72427s
scp -q qs.bundle manifold:/tmp/qs.bundle
ssh manifold 'cd /root/QuSpirit && git fetch -q /tmp/qs.bundle claude/new-session-72427s && git merge --ff-only -q FETCH_HEAD'
```

为什么用 bundle：VPS 上没有 GitHub 凭据，仓库是私有的。`deploy.sh` 里的 `git pull --ff-only` 会失败，然后打印“（git pull 跳过）”继续执行，这是预期行为。想让 VPS 自己拉代码，需要给它配一个只读 Deploy Key（还没配）。

### 6.5 第四步：在 VPS 上部署

```bash
ssh manifold 'cd /root/QuSpirit && bash deploy/deploy.sh > /root/quspirit-deploy.log 2>&1; echo exit=$?; grep -vE "QS_(ADMIN_TOKEN|TERMINAL_KEY)=" /root/quspirit-deploy.log | tail -3'
```

`deploy/deploy.sh` 做的事：

1. 检查 `docker` 和 `docker compose`。
2. 没有 `deploy/.env` 时，从 `.env.example` 复制，并用 `openssl rand -hex 16` 填 `QS_ADMIN_TOKEN` 和 `QS_TERMINAL_KEY`。
3. `git pull --ff-only`（VPS 上会跳过）。
4. `.env` 里有 `TUNNEL_TOKEN` 时加 `--profile tunnel`（manifold 上没有用这个，cloudflared 是系统服务）。
5. `docker compose up -d --build`。
6. 轮询 `http://127.0.0.1:8710/api/health`，最多 60 秒；成功后打印两个令牌（所以输出要写进日志再过滤）。

VPS 实际状态（12-10 核对）：

| 项 | 值 |
|---|---|
| 主机 | manifold，Ubuntu 22.04.3 LTS，内核 5.15.0-190 |
| Tailscale 地址 | 100.71.229.2（容器节点 `quspirit-claude` 是 100.95.126.38） |
| Docker / Compose | 29.3.1 / v5.1.1 |
| 代码目录 | `/root/QuSpirit`，分支 `claude/new-session-72427s`，HEAD `c69ee93` |
| Compose 项目 | `quspirit`，配置 `/root/QuSpirit/deploy/docker-compose.yml` |
| 容器 | `quspirit-app-1`，镜像 `quspirit:latest`，`healthy`，`127.0.0.1:8710->8000/tcp` |
| 数据卷 | `quspirit_data`（挂在 `/data`，SQLite 在这里，重建容器不丢） |
| `.env` 键名 | `QS_ADMIN_TOKEN`、`QS_TERMINAL_KEY`、`QS_DEMO_MODE`、`QS_LLM_PROVIDER`、`QS_LLM_BASE_URL`、`QS_LLM_API_KEY`、`QS_LLM_MODEL`、`QS_PORT`、`TUNNEL_TOKEN`（只看了键名，没看值） |
| 运行参数（来自 `/api/health`） | `llm_provider=mock`、`demo_mode=true`、`admin_protected=true` |
| 部署日志 | `/root/quspirit-deploy.log`（含令牌，不要外传） |
| cloudflared | `/usr/local/bin/cloudflared`，systemd 服务 `active` |
| 同机其他服务 | 另有 5 个 Compose 项目（reme-roadshow、vaultwarden、wewe-rss、zhixia-biaoshu 等），本项目只占 8710 端口，不碰它们 |

镜像（`Dockerfile`）是两阶段构建：第一阶段 `node:22-slim` 构建前端；第二阶段 `python:3.13-slim` 运行 FastAPI，同时托管前端产物，单端口提供服务。健康检查请求 `/api/health`。

### 6.6 Cloudflare 设置（12-10 用 API 只读核对）

| 项 | 值 |
|---|---|
| 区域 | `maniforld.com`（id `378e9c86…`），免费套餐 |
| 隧道 | `manifold-main`（id `f2f9274a-db89-49da-a825-11902e6af0ae`），`config_src: cloudflare`（远程管理），状态 healthy，4 条连接，客户端 2026.9.1 |
| 隧道配置 | 版本 13，共 14 条规则；`quspirit.maniforld.com → http://127.0.0.1:8710`（`originRequest: {}`）排在第 13 条，最后一条是兜底 `http_status:404` |
| DNS | `CNAME quspirit.maniforld.com → f2f9274a-….cfargotunnel.com`，已代理（橙云），TTL 自动，备注“QuSpirit 衢灵计划（Docker 127.0.0.1:8710）” |
| SSL/TLS 模式 | `full` |
| 缓存 | 没有加缓存规则。靠源站响应头控制：带版本号的固件 `public, max-age=31536000, immutable`（实测 `cf-cache-status: HIT`）；`manifest.json`、`mirrors.json` 是 `no-cache`（`DYNAMIC`） |

添加路由的代码：`scripts/cf-add-tunnel-route.js`（在 Cloudflare MCP 的 execute 里运行，幂等，插在兜底规则之前）。核对用：`scripts/cf-check-tunnel-route.js`。

### 6.7 第五步：上线核对

```bash
scripts/verify-live-firmware.sh      # 清单里每个固件逐个下载比对 SHA-256（当前 13 个全部 OK）+ 缓存头 + 健康检查
```

另外：

- 无头浏览器打开 `/flash` 等页面，看有没有控制台报错；
- 改了访问控制时，带令牌和不带令牌各请求一次。

### 6.8 回退

- **代码**
  1. 在 VPS 上切到上一个提交：`cd /root/QuSpirit && git reset --hard <上一个提交>`。
  2. 重新部署：`bash deploy/deploy.sh > /root/quspirit-deploy.log 2>&1`。
  3. 回退后，本地下一次增量 bundle 要从这个提交重新算起点。`deploy-update.sh` 会自动读 VPS 的 HEAD。
- **固件**
  1. 旧版本目录从 git 历史里恢复到 `web/public/firmware/`，例如 `git checkout ac61152 -- web/public/firmware/station-1.3.0-esp32`。
  2. 改 `tools/firmware-manifest.py` 指回旧版本，重新生成清单。
  3. 部署。清单是 `no-cache`，部署后立刻生效。
- **数据**：在 `quspirit_data` 卷里，回退代码不影响数据。

### 6.9 收尾与安全

| 事项 | 状态 |
|---|---|
| 聊天里出现过的 Tailscale auth key | 建议撤销；会话里无法确认用户是否已撤销（**推断**：未知，需你确认） |
| 聊天里出现过的两个令牌（第 10 轮） | 建议正式展示前更换：删掉 `deploy/.env` 里两行的值再跑 `deploy.sh`；目前还没换 |
| manifold 上的部署公钥 `quspirit-claude-deploy` | 12-10 核对时仍在（还要继续部署所以保留）；不用时删掉这一行 |
| Tailscale 节点 `quspirit-claude` | 仍在 tailnet 里；不用时在后台删除 |

---

## 6A. 硬件型号、开发环境、烧录方式

### 硬件

| 设备 | 型号 / 芯片 | 关键参数 | 说明 |
|---|---|---|---|
| 电子吧唧 | MZ46-S3-DZ（ESP32-S3） | 16MB flash，360×360 圆屏，BLE | 没有 NFC 芯片，背面贴 NTAG 贴纸；比赛版固件不启用 Wi-Fi，只开 BLE |
| 记忆站（方案一） | ESP32-C3 开发板（固件注释按 SuperMini 预设） | ≥4MB flash，USB 走芯片内置 USB-JTAG/串口 | PN532 与 OLED 用 I2C：SDA 8、SCL 10；绿灯 3、红灯 4、蜂鸣器 5、BOOT 9 |
| 记忆站（方案二） | 经典 ESP32 开发板（朋友实测的是 ESP32-D0WD-V3 rev3，MAC 后四位 5E70） | ≥4MB flash，USB 转串口芯片（CH340 / CP2102 一类，**推断**：朋友那块的具体型号没有记录） | SDA 21、SCL 22；绿灯 25、红灯 26、蜂鸣器 27、BOOT 0；不能用 GPIO6–11 |
| 读卡器 | PN532 模块，I2C 模式 | 拨码开关拨到 I2C | 朋友那台还没接通（日志显示“未检测到 PN532”） |
| 屏幕 | SSD1306 128×64 OLED，I2C | U8g2 `U8G2_SSD1306_128X64_NONAME_F_HW_I2C` | 和 PN532 共用 I2C |
| NFC 标签 | NTAG 贴纸 | — | 第一次触碰会提示“贴纸未登记”，在运营后台登记到对应吧唧 |

### 开发环境

| 部分 | 环境 |
|---|---|
| 会话 | Claude Code 云端容器（Linux），Node v22.23.5，Python 3.13.18，uv 0.11.32；有 Playwright + Chromium；**没有 Docker，没有 arduino-cli（被拦），没有 ESP-IDF** |
| 后端 | FastAPI、SQLAlchemy 2、SQLite，Python ≥3.13，uv 管理，pytest |
| 前端 | React 19、React Router 7、Vite 8、TypeScript 7、Tailwind 4、esptool-js 0.7.1、`@types/w3c-web-serial` |
| 记忆站固件 | Arduino（arduino-esp32 core 3.3.5），在 GitHub Actions 里用 arduino-cli 编译；库 Adafruit PN532、ArduinoJson 7、U8g2；分区 Huge APP（3MB 应用、无 OTA） |
| 吧唧固件 | ESP-IDF 项目 xian-frim，没有自己编译，直接用它发布的 cover-v9 烧录包 |
| 吧唧兼容性测试 | gcc 编译固件里的 C 源码 + LVGL 9.3.0 的 tjpgd，生成主机程序（`tools/badge-cover-check/`） |
| 生产 | VPS manifold：Ubuntu 22.04、Docker、cloudflared |

### 烧录方式

| 方式 | 何时用 | 怎么做 |
|---|---|---|
| **网页一键烧录（现行）** | 吧唧和记忆站都用这个 | 电脑上用 Chrome 或 Edge 打开 <https://quspirit.maniforld.com/flash> → 插 USB → 点「连接设备并烧录」→ 在弹窗里选串口。页面按芯片名选固件；下载后核对 SHA-256；460800 波特率写入；芯片侧 MD5 校验；硬复位。不整片擦除。记忆站烧完在同一页填 Wi-Fi、站点和终端密钥，经 USB 串口发 `QS:SET` |
| 热点配网（备用） | 记忆站没有电脑可插时 | 长按 BOOT 进入配网模式 → 手机连热点 `QuSpirit-Setup-XXXX`（密码见固件 `AP_PASSWORD`）→ 在网页里填设置 |
| 手动烧 merged.bin（已废弃） | 烧录页出现之前的第 12 轮 | CI 产物 `memory_station.ino.merged.bin` 烧到 `0x0`；只适用于 C3（经典 ESP32 的分段地址不同），已被烧录页取代 |
| 命令行 esptool（可用但没用） | 开发者自用 | 地址见 6B 的分段表 |

注意：网页烧录只支持桌面版 Chrome / Edge（需要 Web Serial）。iPhone 不支持网页蓝牙，只能连“模拟吧唧”。

---

## 6B. 固件版本记录与发布方法

### 记忆站固件（`firmware/memory_station/memory_station.ino`）

| 版本 | 提交 | 时间 | 改了什么 | 为什么改 | 发布到哪里 |
|---|---|---|---|---|---|
| 初版（无版本号） | `bcbc225` | 12-06 07:20 | ESP32-C3 + PN532 读 UID；HTTPS 上报；LED、蜂鸣器、OLED 反馈；NVS 离线队列（最多 32 条）补传 | MVP 闭环 | 没编译过，只在仓库里 |
| 1.1.0 | `ce91a5f` / `876d72b` | 07:53 / 15:37 | 热点配网页；`X-Terminal-Key`；内置 Cloudflare 边缘证书根 CA；默认服务器是线上地址；未登记贴纸显示 UID 尾号；改用 huge_app 分区 | 部署后开机就能联网（要求 3）；字库太大，默认分区放不下 | CI Artifacts；第 12 轮发给用户的 merged.bin |
| 1.2.0 | `3143933` | 16:38 | USB 串口配置协议 `QS?` / `QS:SCAN` / `QS:SET`；`[OLED]` 镜像输出；接收缓冲 1024 | 烧录页要在烧完后直接配置，不用连热点（要求 8） | `web/public/firmware/station-1.2.0/` |
| 1.3.0 | `a9026ea` | 16:51 | 经典 ESP32 引脚表（`#if CONFIG_IDF_TARGET_ESP32`）；CI 矩阵出两种芯片 | 朋友的板子是经典 ESP32（要求 9） | `station-1.3.0-esp32c3/`、`station-1.3.0-esp32/`；**朋友实际烧的是这一版** |
| 1.3.1 | `650d02e` / `c69ee93` | 17:24 / 17:29 | 热点名改用 `WiFi.macAddress()` 的 String 写法取后四位 | 数组写法在经典 ESP32 上读到全 0，热点名变成 `-0000`，多台会重名 | `station-1.3.1-esp32c3/`、`station-1.3.1-esp32/`（当前线上） |

记忆站分段地址：

| 分段 | ESP32-C3 | 经典 ESP32 |
|---|---|---|
| bootloader | `0x0` | `0x1000` |
| partitions | `0x8000` | `0x8000` |
| boot_app0 | `0xE000` | `0xE000` |
| 应用 | `0x10000` | `0x10000` |

应用占用（1.3.1）：C3 是 1,443,236 字节，占 3MB 分区的 45%；经典 ESP32 是 1,374,087 字节，占 43%。

### 吧唧固件

| 版本 | 来源 | 改了什么 | 发布到哪里 |
|---|---|---|---|
| 长安游迹 cover-v9（`changan-youji-20261004-cover-v9`） | xian-frim 的 `firmware-packages/`，MIT | **没改**，原样发布并附 `LICENSE.txt` | `web/public/firmware/badge-cover-v9/` |

分段：bootloader `0x0`、partition-table `0x8000`、ota_data_initial `0xD000`、srmodels `0x10000`、xiaozhi（应用，5.0MB）`0x100000`。DIO / 80MHz / 16MB。

已知问题：封面解码可能红蓝颠倒。网页端默认先对调红蓝抵消，可以在「吧唧连接」里关掉。根治方法是在他们固件 `cover_jpeg.c` 的 `output()` 里交换 `rgb[0]` 和 `rgb[2]`（要转告朋友，没有真机确认）。

### 发布方法（每次都一样）

1. 改 `memory_station.ino`，把 `FW_VERSION` 改成新版本号。
2. 提交并推送 → GitHub Actions 自动编译两种芯片。
3. `scripts/fetch-ci-firmware.sh <run_id> <版本> --stage`：等 CI 成功、下载产物、从 merged.bin 核对每个分段的偏移、确认应用里含版本号、查编译警告、放进 `web/public/firmware/station-<版本>-<芯片>/`。
4. 改 `tools/firmware-manifest.py` 里的目录和版本，运行它生成 `manifest.json`（地址、大小、SHA-256）；`git rm` 旧版本目录。
5. `npm run build` 后跑 `tools/flash-page-check/check.mjs`，必须全部通过。
6. 提交并推送 → `scripts/deploy-update.sh` 部署 → `scripts/verify-live-firmware.sh` 核对线上。
7. 目录名带版本号，所以同一个地址的内容永远不变，可以放心让 Cloudflare 缓存一年；清单不缓存，换版本立即生效。

---

## 6C. 只在模拟或代码层面验证过、还没上真机的功能

**已在真机上确认的**（来自朋友转来的截图和串口日志，经典 ESP32 + 固件 1.3.0）：

- 网页识别出经典 ESP32 并完成烧录；
- USB 串口配置：`QS:INFO`、`QS:SCAN`、`QS:SET` 往返正常；
- 记忆站重启后连上 Wi-Fi，并能和线上服务器通信（屏幕显示“在线”）。

另外，Docker 镜像虽然没在会话容器里构建过，但已在 VPS 上实际构建并运行，这一项在生产环境验证过。

**尚未在真机上验证的**：

| # | 功能 | 目前验证到哪一步 | 真机要怎么验 |
|---|---|---|---|
| 1 | 网页烧录**吧唧**（ESP32-S3，5 个分段，16MB） | 自检：地址与官方 `flasher_args.json` 一致、镜像头 0xE9、SHA-256、篡改拒绝；线上文件比对 | 用 `/flash` 烧一次吧唧，开机进游戏首页 |
| 2 | 网页烧录 **ESP32-C3 记忆站**，以及 C3 内置 USB-JTAG 在复位后重新连上串口 | 模拟串口设备自检（“重启后重新打开串口”通过）；esptool-js 源码核对 | 用 C3 板烧一次并完成 USB 配置 |
| 3 | 固件 **1.3.1** 热点名带 MAC 后四位 | 代码修改 + CI 编译 + 应用里含版本号 | 烧 1.3.1，长按 BOOT 进配网模式，看热点名是否为 `QuSpirit-Setup-5E70` |
| 4 | **NFC 触碰全流程**：PN532 读 UID → HTTPS 上报 → 服务端发奖励 → LED、蜂鸣器、OLED 反馈 | 服务端 pytest；网页记忆站模拟器端到端；固件只编译过 | 把 PN532 接通（SDA 21 / SCL 22 / I2C 档），拿贴了 NTAG 的吧唧碰一下 |
| 5 | 未登记贴纸提示 + 运营后台登记 | 服务端测试 + 后台页面浏览器测试 | 新贴纸第一次触碰，看屏幕提示，在后台登记后再碰 |
| 6 | 断网离线队列与补传 | 记忆站模拟器演示；服务端 `event_id` 幂等测试 | 拔网线或关路由器后触碰几次，恢复后看后台是否补齐且不重复发奖 |
| 7 | **吧唧 BLE 连接**（安卓 Chrome，Web Bluetooth） | 模拟蓝牙设备走完连接、推送、回执 | 安卓 Chrome 打开 `/app` →「我的 → 吧唧连接 → 真实蓝牙」 |
| 8 | 吧唧封面传图与**圆屏颜色**（红蓝对调是否正确） | 用固件真实的 C 代码编成主机程序，逐包验证并解码出像素 | 推一次城灵，看金色是不是金色；不对就关掉“颜色校正”再推 |
| 9 | 封面断电保留、恢复默认封面 | 主机程序测试 | 推送后断电重启；点“恢复默认” |
| 10 | 手机作为网关把后台指令转给吧唧（含 `unsupported` 标记） | 浏览器端到端测试 | 后台触发指令，手机在旁边开着 `/app` |
| 11 | 记忆站 HTTPS 根证书（`certs.h`）能否校验 Cloudflare 证书 | 在容器里用同一组根证书对线上证书链做了校验 | 第 3 条“在线”已间接证明 1.3.0 能连通；Cloudflare 换证书颁发机构后要再看 |
| 12 | 从国内镜像下载固件 | Playwright 伪造镜像：正常、篡改、404 三种情况 | 镜像列表为空，暂不需要 |
| 13 | 烧录速度 | 按压缩大小和波特率估算（吧唧约 68 秒，记忆站约 20 秒） | 朋友实测记录时间 |
| 14 | 吧唧“播放动画、按任务解锁游戏” | 只在模拟吧唧里有；真实固件没有这些能力，标 `unsupported` | 需要定制固件，不在当前范围 |
| 15 | 接真实大模型（`openai_compat`） | 只用离线 `mock` 跑过；适配器有代码，没有用真模型调用过 | 在 `.env` 里填 `QS_LLM_*` 后重新部署，跑一次任务生成 |

---

## 7. 可复用的工作流

适用于“网站 + 自制硬件 + 自有服务器”类的比赛或演示项目。

### 7.1 阶段总览

| 阶段 | 输入 | 输出 | 谁决定 | 完成标准 |
|---|---|---|---|---|
| 0 素材 | PRD / 需求说明 | 仓库 `docs/PRD.md` | 用户 | 知道 MVP 范围和截止时间 |
| 1 MVP | PRD | 后端 + 前端 + 每种设备一个网页模拟器 | AI | 一台电脑演示完整闭环；端到端测试无报错；README 写清哪些没验证 |
| 2 部署准备 | 现有服务器与域名清单 | 访问控制、Compose、deploy.sh、固件 CI | AI 提出，**用户选域名和服务器** | 本地按生产方式启动通过；CI 绿 |
| 3 对接真实硬件 | 已验证的固件仓库 | 按真实协议的网页端；兼容性测试工具 | AI | 用固件真实代码做的测试通过 |
| 4 上线 | 授权 | 线上网站 | **用户授权登录服务器** | 健康检查通过；公网逐页检查通过；令牌没有出现在输出里 |
| 5 交付给非技术用户 | 线上网站 | 一键烧录页 + 教程 | AI 做，用户转给朋友 | 自检全部通过；线上固件 SHA-256 一致 |
| 6 真机反馈循环 | 截图、串口日志 | 固件新版本 | 用户反馈，AI 修复前先问 | CI 绿 → 偏移与版本核对 → 自检 → 部署 → 线上核对 |
| 7 记录 | 全过程 | 工作流文档 | AI | 本文 |

### 7.2 每一轮的固定动作

1. 复述理解；需求里有做不到的部分（例如“网页调用本地 esptool”），先说清楚原因和替代方案。
2. 动手前确认：要不要登录服务器、改线上配置？授权范围够不够？
3. 改代码 → 跑对应的测试（pytest / 烧录页自检 / 封面兼容性测试 / 端到端）。
4. 改了固件 → 等 CI → `fetch-ci-firmware.sh` 核对 → 生成清单 → 自检。
5. 提交推送 → 检查 tailscaled 是否还活着 → 增量 bundle 部署 → 输出滤掉令牌。
6. `verify-live-firmware.sh` 核对线上；必要时无头浏览器看页面。
7. 同步教程（Claude Doc）和 README。
8. 回复：做了什么、怎么验证的、**没在真机上验证的是什么**、需要用户做什么。

### 7.3 交付前检查清单

- [ ] `uv run pytest -q` 全部通过
- [ ] `npx tsc -b`、`npm run build` 通过，主包没有因为新依赖突然变大
- [ ] `node tools/flash-page-check/check.mjs` 显示“全部通过”
- [ ] 改过吧唧相关代码时，`tools/badge-cover-check/run.sh` 显示全部 PASS
- [ ] CI 两种芯片都成功、没有编译警告；merged.bin 偏移核对通过；应用里含新版本号
- [ ] `manifest.json` 是用 `tools/firmware-manifest.py` 生成的，旧版本目录已 `git rm`
- [ ] 线上 `/api/health` 正常；固件逐个比对 SHA-256 全部 OK；`.bin` 是长期缓存，清单是 `no-cache`
- [ ] 令牌、密钥、auth key 没有出现在聊天、文档、提交和日志截图里
- [ ] 回复里列出了“没在真机上验证”的部分
- [ ] 教程与页面实际文字一致（按钮名、提示语照代码写）
- [ ] 第三方固件附带许可证

### 7.4 给 AI 的提示模板

从 PRD 开始：

```
附件是 PRD。按第 <N> 节的 MVP 范围做一个能跑的原型，放在 <仓库> 的 <分支>。
没有硬件也要能在一台电脑上演示完整闭环：每种硬件做一个网页模拟器，协议和真实固件一致。
AI 生成的内容只当草案，由后端校验。README 里逐项写清楚完成情况和没验证的部分。
```

部署：

```
用现有的 VPS（Tailscale 节点 <名字>）和 Cloudflare 隧道 <隧道名> 部署，
域名用 <子域名>.<主域名>。可以登录 <主机> 部署，只占用 127.0.0.1:<端口>，不要动其他服务和路由。
部署输出里的令牌不要显示在聊天里。部署后逐项核对线上。
```

对接已有固件：

```
<仓库地址> 是已经验证过的 <设备> 固件。不要改它，按它的协议对接网页端；
做不到的功能如实标记。用它真实的源码做一个可重复运行的兼容性测试。
```

给非技术用户交付：

```
做一个烧录页面，假设用户什么都不懂：零安装，插线点一下，按芯片自动选固件，
写入前后都校验，错误用中文告诉下一步。再写一份教程给 <谁>，密钥不要写进去。
```

真机反馈：

```
这是 <设备> 的截图 / 串口日志。先告诉我哪些步骤已经成功、哪里有问题、原因是什么，
要改固件的话先问我。
```

---

## 8. 附录

### 8.1 提交列表（`lx050/quspirit`，分支 `claude/new-session-72427s`，没有 PR）

| # | 提交 | 时间（UTC） | 说明 | 改动 |
|---|---|---|---|---|
| 1 | `bcbc225` | 12-06 07:20 | MVP：业务 API、Agent 编排、游客端、硬件模拟器、运营后台与记忆站固件 | 73 个文件，+10,490 |
| 2 | `ce91a5f` | 07:53 | 公网部署准备：访问控制、Compose、固件配网与 TLS 根证书、固件 CI | 21 个文件，+746 / −111 |
| 3 | `876d72b` | 15:37 | 接入实物吧唧：对齐 xian-frim GATT、封面传图、NFC 贴纸登记、分区修复 | 18 个文件，+939 / −113 |
| 4 | `26658c3` | 15:41 | README 记录已配置的隧道路由 | +2 / −1 |
| 5 | `92eb8d7` | 16:35 | `.gitignore` 加 `dist-firmware/` | +1 |
| 6 | `3143933` | 16:38 | 记忆站 1.2.0：USB 串口配置 | +98 / −2 |
| 7 | `00f6072` | 16:45 | 一键烧录页 `/flash` | 23 个文件，+1,302 / −6 |
| 8 | `a9026ea` | 16:51 | 记忆站 1.3.0：支持经典 ESP32 | +25 / −6 |
| 9 | `ccb3325` | 16:55 | 烧录页支持经典 ESP32、芯片精确匹配 | 14 个文件，+106 / −47 |
| 10 | `70d4e9e` | 17:09 | 镜像优先下载、本站兜底 | +108 / −13 |
| 11 | `ac61152` | 17:14 | 带版本号的固件长期缓存 | +6 / −1 |
| 12 | `650d02e` | 17:24 | 记忆站 1.3.1：热点名 MAC 修复 | +4 / −4 |
| 13 | `c69ee93` | 17:29 | 烧录页发布 1.3.1 | 10 个文件，+18 / −18 |

CI 运行：

| run | 提交 | 结果 |
|---|---|---|
| 47625047616 | `ce91a5f` | 失败：分区放不下 |
| 47668049307 | `876d72b` | 成功 |
| 47674313283 | `3143933` | 成功 |
| 47675585504 | `a9026ea` | 成功（两种芯片） |
| 47678978745 | `650d02e` | 成功（两种芯片） |

### 8.2 关键数字

| 项 | 数 |
|---|---|
| 会话时长 | 12-06 06:53–17:30 约 10.5 小时，其中 07:53–15:25 空档约 7.5 小时；12-10 写本文 |
| 用户消息 | 25 条（含 2 张截图、1 段串口日志、1 次打断） |
| 工具调用 | Bash 228 次，Write 31 次，Read 23 次，Claude Docs 共 25 次，Cloudflare MCP 8 次（含 whoami、docs），子 Agent 0 个 |
| 被安全检查拦下 | 3 次（arduino-cli 下载、`tailscale ssh`、QEMU 下载），都没有绕过 |
| 提交 | 13 个；首个提交 +10,490 行 |
| 后端测试 | pytest 12 项 |
| 烧录页自检 | 18 项（12-10 重跑全部通过） |
| 部署 | 5 次（16:22 首次；16:46、16:55、17:14、17:29 增量） |
| tailscaled 意外退出 | 3 次（16:22、17:14、12-10） |
| 线上固件文件 | 13 个，共约 8.1MB（吧唧 5 个 5.2MB；记忆站 C3 和经典 ESP32 各 4 个） |
| 烧录估算 | 吧唧压缩后 2.99MB，约 68 秒；记忆站约 0.87MB，约 20 秒（460800 波特率） |
| 固件占用 | 1.3.1：C3 45%，经典 ESP32 43%（3MB 分区） |
| 前端主包 | 368KB（封面渲染器与 esptool-js 都按需加载） |

### 8.3 常用命令

```bash
# 容器里连 VPS
scripts/tailscale-up.sh                       # tailscaled 退出后用这个恢复
ssh manifold 'docker ps --filter name=quspirit'

# 本地开发
cd server && uv run uvicorn app.main:app --reload --port 8000
cd web && npm run dev
cd server && uv run pytest -q
cd web && npx tsc -b && npm run build && node ../tools/flash-page-check/check.mjs
tools/badge-cover-check/run.sh

# 固件
gh api "repos/lx050/quspirit/actions/runs?branch=claude/new-session-72427s&per_page=5" \
  --jq '.workflow_runs[]|[.id,.head_sha[0:7],.status,.conclusion]|@tsv'
scripts/fetch-ci-firmware.sh latest 1.3.2 --stage
python3 tools/firmware-manifest.py

# 部署与核对
scripts/deploy-update.sh
scripts/verify-live-firmware.sh
ssh manifold 'cd /root/QuSpirit && docker compose -f deploy/docker-compose.yml logs --tail 50 app'

# 查终端密钥（只在自己的终端里看，不要贴进聊天）
ssh root@manifold "grep QS_TERMINAL_KEY /root/QuSpirit/deploy/.env"
```

### 8.4 推断的地方与需要你补充的地方

| # | 内容 | 现在怎么写的 | 需要你补充 |
|---|---|---|---|
| 1 | PRD 是谁写的、用什么工具写的 | 推断：参赛团队在会话之外写成 | 作者、写作工具、有没有用 AI |
| 2 | xian-frim 的作者分工（原话“这个是我写的，另一个朋友写的，另一个提供给我们了”） | 只写“用户提供的已验证仓库” | 谁写了什么、署名方式 |
| 3 | 第 15 轮语音输入的错字（“新面高速”“金陵”） | 推断原意是“芯片型号”“经典” | 确认原意 |
| 4 | 朋友那块经典 ESP32 的板型和 USB 串口芯片 | 推断是 CH340 / CP2102 一类 | 板子型号 |
| 5 | 朋友是否已经重烧 1.3.1、PN532 是否接通、NFC 触碰是否成功 | 会话结束时都还没有 | 真机结果（会更新 6C） |
| 6 | 吧唧是否用 `/flash` 烧过、圆屏颜色是否正确 | 没有反馈 | 真机结果 |
| 7 | Tailscale auth key 是否已撤销；两个令牌是否已更换 | 推断：未知 | 确认后可从 6.9 里划掉 |
| 8 | 比赛结果、初筛提交的 PDF / 录屏用了哪些材料 | 不在会话里 | 如需写进工作流请补充 |
| 9 | 时区 | 全文用 UTC；推断你在北京时间 | 如需改成北京时间可以统一换算 |
