# 进步检验第 1 轮：这套工作流对当前 AI 科研有没有进步性贡献（2026-12-11）

> 作者 14:55：“对现在的 AI 科研有什么进步性贡献吗？没有的话，就反复地根据问题定义去寻找方法。”
> 做法：同时派三个没参与过的子 Agent，都不读本机文件，各自上网检索 2023–2026 年的文献：
> - A：对整套工作流做进步检验；
> - B：专查“进步 / 新颖性检验”这条线；
> - C：专查“目的被偏离测出”这条线。
>
> 文献由子 Agent 检索。规划 Agent 打开核对过两篇：2610.02022、2506.22026，结论属实。其余尚未逐篇核对。

## A：整套工作流 → 进步未证

- **换形式的重复**：
  - 骨 2 ≈ 先查来源、审计轨迹（Hidden Pitfalls，https://arxiv.org/abs/2509.08713 ）；
  - 骨 4 ≈ 评判者校准（Who Validates the Validators，https://arxiv.org/abs/2404.12272 ）；
  - 骨 5 ≈ 预注册加存档；
  - 骨 3 ≈ 消融加强基线；
  - “偏离测出目的”≈ criteria drift。
- **善意归约基线**：现成编码 Agent，加上意图资产、暂停条件、轨迹存档、判官校准、预注册、文献新颖性检查。全是现成组件。
- **自检不算证据**：没有对照组，n=1。
- **候选增量**：
  - (a) 目的不可委托，Agent 只负责用最便宜的探针让偏离早暴露；
  - (b) 搭善意归约基线并冻结残差预言。

## B：进步 / 新颖性检验 → 三步合在一起，未见前人做过

- **现有做法**：
  - 检索后由 LLM 判断（Literature-Grounded Novelty Assessment，https://arxiv.org/abs/2506.22026 ，按目的、机制、评测、领域四个面重排后二分类）；
  - LLM 打分或锦标赛（AI Scientist、AI co-scientist）；
  - 人类盲评（Si 等，https://arxiv.org/abs/2409.04109 ；Ideation–Execution Gap，https://arxiv.org/abs/2506.20803 ）。
- **最强基线**：Old Ideas, Novel Problems（https://arxiv.org/abs/2610.02022 ）。它用 OpenReview 审稿中对原创性一致肯定或一致质疑的段落作标签，发现专门做的新颖性评估器不如最便宜的提示基线，检索和更大的推理预算帮助很小。
- **三步各自都只有部分对应**：
  - 善意归约：只有空对照（Placebo Improvement）；
  - 预言残差：只有方法学预注册；
  - 逐词对齐：只有专利特征对齐（FiNE-Patents）。
  - 没有 AI 科研系统把 Lakatos 的“预言新事实”操作化。
- **两条线没接上**：强基线文献（Melis 等，https://arxiv.org/abs/1707.05589 ；Dacrema 等，https://arxiv.org/abs/1907.06902 ）证明基线调好后很多进步会消失，但现有新颖性检验只比文本。
- **已知答案数据**：
  - novelty-judge-bench（HF：allenai/novelty-judge-bench）；
  - RINoBench（https://arxiv.org/abs/2603.10303 ，1,381 个想法）；
  - SPOT（https://arxiv.org/abs/2505.11855 ）；
  - WithdrarXiv-Check（https://arxiv.org/abs/2505.23824 ）。
  - 缺口：没有标注“缺少基线”的公开数据集。

## C：目的被偏离测出 → 大部分已有，两处对不上

- **已有**：
  - 澄清提问（Ambig-SWE，https://arxiv.org/abs/2502.13069 ；信息价值方法，https://arxiv.org/abs/2601.06407 ）；
  - 暴露越晚越贵（Ask Early, Ask Late，https://arxiv.org/abs/2605.07937 ：目标信息在 10% 进度时补上，pass@3 为 0.78；到 70% 才补上，跌回 0.39）；
  - 意图在交互中形成（Gulf of Envisioning，https://arxiv.org/abs/2309.14459 ）。
- **对不上**：
  - 现有基准都把意图当作固定的隐藏真值；
  - “开跑前复述执行对象”这种探针没有专门研究。
- **数据**：SWE-chat（约 1.8 万个真实会话）、LHAW、SWE-INTERACT。
- **代价**：验证需要在编程 Agent 环境里大规模运行。

## 工作区可达性（实测）

- HuggingFace 数据集接口可达（200）；
- OpenReview API 从工作区被拒（403），只能通过网页读取或镜像数据。
