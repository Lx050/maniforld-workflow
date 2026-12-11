# 这是 Monifold 的工作流仓库

这个仓库记录我的项目的完整工作流。各文件夹：

- `mural-paper/`：**我的科研实验与论文工作流**（机制 `mechanism/` + 每次实验的记录 `runs/`）
- `wenhua-zixin/`、`biographies/`：其他项目的工作流记录
- `multisim-ms14/`：**用程序编辑 Multisim 14 电路文件（.ms14）**的方法、工具和经验（电子课实验）

## 我说“写一篇论文”“做一个实验”“开个新课题”时

按顺序：

1. 先读 `mural-paper/mechanism/HABITS.md`（我的习惯，最高优先级），再读 `mural-paper/mechanism/CORE.md`（五条骨）。其余机制都在 `mural-paper/mechanism/reference/`，需要时再查。
2. **不要直接开工。** 先和我讨论我到底想要什么，把问题写成标准句交我确认。
3. 我确认后，新建 `mural-paper/runs/NN_<名字>/`，按 `mechanism/templates/HANDBOOK.md` 建交接手册：有 Claude 文档就建在那里，每个阶段末导出到这个文件夹；没有就直接写进仓库。
4. 任何新建的东西，先过必要性之问：没有它，系统还能不能运行，会不会明显运行不好。

## 我给你 .ms14 文件、让你改 Multisim 电路或做电子实验时

先读 `multisim-ms14/WORKFLOW.md`，用里面 `scripts/` 的工具做，按第 1 节的流程走，交付前按第 6 节验证。
没有 `.ms14`、要从零生成时，按第 10 节用 `scripts/gen_lib.py`。

## 每次会话开始

先读当前实例交接手册的第 1 节（交接摘要）和第 11 节（过程记录）最后几条，从“下一步”接着做，不要从头再来。

## 工具不全时

- **没有 Claude 文档**：交接手册直接写在仓库里的 `runs/NN_<名字>/HANDBOOK.md`。
- **不能派子 Agent 做盲评**：告诉我，由我决定怎么替代，并在交接手册第 11 节记一条。

## 仓库规矩

- 不提交密钥、私钥、令牌、账号密码，不提交大体积数据和模型权重（只记录位置与 sha256）。
- 每次实验的记录只写在自己的 `runs/NN_<名字>/` 里；改机制要在 `mechanism/CHANGELOG.md` 记一笔。
