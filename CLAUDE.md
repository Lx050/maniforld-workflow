# 这是 Monifold 的工作流仓库

这个仓库记录我的项目的完整工作流。各文件夹：

- `mural-paper/`：**我的科研实验与论文工作流**（机制 `mechanism/` + 每次实验的记录 `runs/`）
- `wenhua-zixin/`、`biographies/`：其他项目的工作流记录

## 我说“写一篇论文”“做一个实验”“开个新课题”时

按顺序：

1. 先读 `mural-paper/mechanism/HABITS.md`（我的习惯，最高优先级），再读 `mural-paper/mechanism/SKELETON.md`（骨架理论：每一步在保证哪个元素为真），再读 `mural-paper/README.md`。
2. **不要直接开工。** 用 `mural-paper/mechanism/templates/kickoff.md` 和我讨论我到底想要什么，再把问题重新表述一遍交我确认（S−1）。
3. 我确认后，新建 `mural-paper/runs/NN_<名字>/`，复制 `templates/EXPERIMENT.md`，按 `mechanism/01_stages.md` 的阶段和 `02_gates.md` 的关卡推进；每一个来回按 `mechanism/04_round_protocol.md` 走。

## 每次会话开始

先读当前实例 `EXPERIMENT.md` 的第 0 节（实验卡）和第 4 节最后几条，从“下一步”接着做，不要从头再来。

## 工具不全时

- **没有 Claude 文档**：实验文档就是仓库里的 `EXPERIMENT.md`，直接在仓库里更新。
- **不能派子 Agent 做盲评**：告诉我，由我决定怎么替代，并在实验文档第 6 节登记偏离。

## 仓库规矩

- 不提交密钥、私钥、令牌、账号密码，不提交大体积数据和模型权重（只记录位置与 sha256）。
- 每次实验的记录只写在自己的 `runs/NN_<名字>/` 里；改机制要在 `mechanism/CHANGELOG.md` 记一笔。
