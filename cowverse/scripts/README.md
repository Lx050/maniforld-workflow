# scripts

COWVERSE《地球牛不牛》用到的脚本。都是会话里实际运行过的版本。前 7 个也在 `Lx050/cowverse` 仓库里（`scripts/`、`video/scripts/`），以那边为准；后面的检查脚本只在会话的临时目录里用过，这里是唯一的存档。

## 资产管线（在 cowverse 仓库根目录运行）

| 文件 | 作用 | 怎么用 |
|---|---|---|
| `lux3d-generate.mjs` | 读 `lux3d-jobs.json`，向 Aholo Lux3D 提交文生 3D / 图生 3D 任务，每 15 秒轮询，完成后下载 GLB 到 `assets-src/lux3d/`，并把任务号、提示词、参数写进 `docs/lux3d-log.json` | `node scripts/lux3d-generate.mjs`（只跑缺文件的任务）；`node scripts/lux3d-generate.mjs yak_base`（只跑指定任务，会重新生成） |
| `lux3d-jobs.json` | 任务清单：每个资产的 id、类型、生成方式、输出路径、提示词；`defaults` 里是版本 `G1`、面数 80000、输出 `glb` | 加新资产就加一项 |
| `optimize-assets.mjs` | 原始 GLB → 运行时 GLB：手动粗调朝向 + PCA 自动对齐身体长轴、蹄底落到 y=0、按身长统一尺度、贴图转 WebP（动物 2048 / 道具 1024）、Meshopt 压缩 | `node scripts/optimize-assets.mjs [id ...]` |
| `asset-normalize.json` | 每个资产的 `yawDeg`（让头朝 +Z 的粗调角）、目标身长或尺寸、贴图尺寸 | 新模型先渲染看朝向，再填 `yawDeg` |
| `inspect-glb.mjs` | 打印 GLB 的包围盒、节点、网格面数、材质、贴图尺寸 | `node scripts/inspect-glb.mjs a.glb b.glb` |

鉴权：中国站 `https://api.aholo3d.cn`，请求头 `Authorization: <API Key>`，**不加 Bearer**。脚本读环境变量 `LUX3D_API_KEY`；会话里密钥由网络代理注入，所以脚本默认值是占位的 `proxy-injected`。国际站设 `LUX3D_BASE_URL=https://api.aholo.ai/global`。中国站与国际站的 Key 不通用。

## 宣传片（在 cowverse 仓库的 `video/` 目录运行）

| 文件 | 作用 | 怎么用 |
|---|---|---|
| `compose-score.mjs` | 用代码合成配乐：失谐锯齿波垫音、拨弦、底鼓、高频噪声、带通噪声扫频、钟声、Schroeder 混响；所有音效对齐 `motion/film/timeline.js` 的事件帧 | `node scripts/compose-score.mjs` → `public/audio/cowverse-score.wav`（约 12 秒算完） |
| `render-film.sh` | 按镜头分 8 段渲染（已渲染的段会跳过，可断点续渲），再用 ffmpeg 合并并混入配乐 | `bash scripts/render-film.sh`（`CONCURRENCY=4` 可改） |

## 检查脚本（Playwright + 软件渲染）

都用 `--use-gl=angle --use-angle=swiftshader`，在没有 GPU 的云端容器里也能渲染 WebGL。路径写死在会话的临时目录，换环境时改文件开头或命令行里的路径。运行方式：`NODE_PATH=$(npm root -g) node <脚本>`（Playwright 装在全局）。

| 文件 | 作用 | 用法 |
|---|---|---|
| `render-ortho.html` + `render-ortho.cjs` | 给 GLB 渲染带 10 cm 网格的侧视、正视、俯视正交图，用来判断朝向和读锚点坐标 | 先在目录里起 `python3 -m http.server 8765`，再 `node render-ortho.cjs animals/yak/yak_base.glb ...` |
| `render-thumb.html` + `render-thumbs.cjs` | 透明背景的四分之三视角缩略图，用于界面里的动物头像 | `node render-thumbs.cjs <输出目录>`，再用 sharp 转 256px WebP |
| `ui-flow.cjs` | 按 JSON 步骤驱动游戏：打开页面、点按钮（按无障碍名称）、拖拽旋转、截图，收集控制台错误 | `OUT=<目录> node ui-flow.cjs '[{"goto":"#/lab","wait":8000,"shot":"a.png"}]'` |
| `screenshots-story.cjs` | 从首页一路玩到揭晓、档案馆、关于页，按 `01-home.png` … `11-about.png` 存截图 | `OUT=docs/screenshots node screenshots-story.cjs` |
| `check-horns.cjs` | 三只动物 × 三档角，截取头部区域，同时导出运行时的角检测结果（角根、角尖） | `ANIMALS="荷斯坦牛,牦牛" OUT=<目录> node check-horns.cjs` |
| `check-high-quality.cjs` | 用 `?q=high` 打开实验室，检查高画质模式（辉光、阴影、14 层毛被）是否报错 | `OUT=<目录> node check-high-quality.cjs` |
| `score-table.cjs` | 通过 Vite 开发服务器直接 `import()` 规则引擎，打印所有动物 × 环境 × 设计组合的分数与揭晓结果 | 先 `npx vite --port 5173`，再 `node score-table.cjs` |

注意：

- 页面地址里加 `?q=low` 才能在软件渲染下按时截图；默认高画质在 SwiftShader 下一帧要十几秒。
- 截图前等模型加载（8–12 秒）；`page.screenshot` 的超时设到 120 秒以上。
- 按钮的无障碍名称要和界面文字完全一致；如果按钮里有带 `title` 的子元素，名称会被拼进去，`exact: true` 会匹配不上（这次就踩过）。

## 整理文档用

| 文件 | 作用 | 用法 |
|---|---|---|
| `session-transcript.py` | 解析 `list_events` 导出的会话记录 JSON，按时间打印用户原话 / 助手回复（跳过工具结果和系统提示） | `python3 -I session-transcript.py <导出文件> user 3000`（第二个参数 `user` 只看用户，`all` 看全部；第三个参数是每条截断长度） |
