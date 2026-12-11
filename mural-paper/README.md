# 我的科研实验工作流：机制 + 实例

这是我的科研工作流，按我的习惯来。这个文件夹分两层：

- **`mechanism/` 机制层**：每次实验都照着走、不随课题和设备变的东西。根是 `HABITS.md`。
- **`runs/` 实例层**：每次实验一个文件夹，记录这一次具体发生了什么。

## 机制层

| 文件 | 内容 |
|---|---|
| `HABITS.md` | **我的习惯**：这套工作流的根，任何 Agent 先读它 |
| `SKELETON.md` | **骨架理论**：主张为真的六元素（目的、问题、对象、对照、尺子、效应）与两关系（留痕、时序），加上主张成为进步的第三关系 Δ（残差）；由 01 实例反演得出，其余机制都是它的推论 |
| `00_principles.md` | 12 条不可颠倒的顺序原则 |
| `01_stages.md` | S−1–S12 阶段：进入条件、产出、过关标准、以前出过的事 |
| `02_gates.md` | G−1–G9 关卡清单，逐项打勾 |
| `03_resources_archive.md` | 资源三问：算力从哪来、归档到哪、备份在哪 |
| `04_round_protocol.md` | **每一轮怎么走**：报告 → 判断 → 对照要求 → 下一步 → 记录；我的四种回应；执行小循环；角色 |
| `FORMAT.md` | **实验文档格式**：固定九节，把交接手册、过程记录、偏离、结果出处合为一份 |
| `templates/kickoff.md` | 开题：讨论我到底想要什么，重新表述问题（S−1） |
| `templates/progress.md` | **进步检验**：是否已被解决、是否换形式的重复；四向找文献 → 词典映射 → 善意归约基线 → 预言残差 → 只写残差（S−1、S5、S10） |
| `templates/EXPERIMENT.md` | 实验文档空白模板（每次实验必用） |
| `templates/prereg.md` | 预注册（S5 / G4） |
| `templates/gate_exam.md` | 指标、检测器、评测者的考试（S4 / G3） |
| `templates/eval_agent.md` | 盲评（S8 / G6） |
| `templates/ablation.md` | 消融：条件设计、必须条件、表、图 |
| `templates/comparison.md` | 对比：基线筛选、运行规则、表、图 |
| `templates/figures.md` | 论文图：清单、架构图、定量图、大图 |
| `templates/paper.md` | 论文骨架、写作顺序与规则、课程论文转换 |
| `templates/review.md` | 模拟审稿：阵容、流程、汇总、回复 |
| `CHANGELOG.md` | 机制的版本记录 |

## 实例层

| 实例 | 内容 | 状态 |
|---|---|---|
| `runs/01_SCL-Edit/` | 壁画换背景论文（SCL-Edit）与学年论文 2；机制 v1 从这里提炼。`archive/` 是服务器切断后现存的全部材料 | 已完成（2026-11-24）；服务器归档已丢失 |

01 实例早于实验文档格式，它的记录是事后整理的 `WORKFLOW.md`，没有按九节格式重排。

## 开一个新实例

1. 先读 `mechanism/HABITS.md`；用 `templates/kickoff.md` 和我讨论，重新表述问题，我确认后过 G−1。
2. 新建 `runs/NN_<名字>/`，复制 `mechanism/templates/EXPERIMENT.md`；填第 0 节实验卡和第 1 节资源三问，过 G0。没过不进入生成阶段。
3. 按 `01_stages.md` 的顺序推进；每一步在第 4 节追加一条过程记录；每过一关在第 3 节记日期。
4. 每个阶段结束时导出快照到 `snapshots/`。
5. 收尾时写第 9 节回顾；要改机制的，改完在 `CHANGELOG.md` 记一笔，机制升一版。
