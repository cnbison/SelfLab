# SelfLab

**Artificial Self（人工自我）研究与规划项目**

**换会话后继续讨论**　在同一项目里说「接着聊」即可。当前话题、双方观点和最后一问保存在 [HANDOFF.md](./HANDOFF.md)。若客户端未加载项目指南，可直接说「请先读 HANDOFF.md 和接续必读记录，从上次停下的地方继续」。

---

## 定位

**一个人工个体怎样在与自然和他人的交往中形成自己的关切、判断和自我认识？这些判断又怎样改变它今后的行动和它与他人的关系？**

SelfLab 研究人工自我如何生成。我们希望探索一种能有自己的生活方向、又能与人建立深厚关系的人工个体。SGE（Self Genesis Engine）是目前用于检验这些设想的工具。

**当前进展 · 2027-01-02**　项目处于 Phase 3。[研究纲领 v0.3](./research/sge-core/Artificial-Self-Research-v0.3.md)首稿已交付，讨论暂停。建议恢复后从[外置认知架构与已有实现对照](./ROADMAP.md#theory-reconstruction)开始。原来的 Phase 1 最小验证已归档。

| 想了解什么 | 从哪里开始 |
|---|---|
| 为什么同样读懂了一段往事，亲历者可能有不同的事要重新考虑 | [研究问题与哲学立场](./research/sge-core/Artificial-Self-Research-v0.3.md#question) |
| 第一项检验怎样区分记得往事与根据后果改判 | [渡口的沉默](./research/sge-feasibility/SelfLab-Judgment-Evidence.md#ferry) |
| 旧实验能支持哪些结论 | [证据复核](./research/sge-feasibility/SelfLab-Judgment-Evidence.md#history) |
| 哪些是 Bisen 的立场，哪些仍是研究提案 | [本轮讨论](./discussions/2027-01-01-theory-reconstruction.md)与[现状地图](./SGE-Status-Map.md) |

### 项目阶段与产物形态

| 阶段 | 状态 | 文档产出 | 代码产出 |
|------|------|---------|---------|
| **Phase 0** 理论奠基 | ✅ 已完成 | 全部项目级文档 | ❌ 无 |
| **Phase 1** 最小验证（M1.1~M1.4） | ✅ 已完成（2026-06-17） | M1.x 实验报告 + 修订文档 | ✅ 一次性实验代码（`experiments/`） |
| **Phase 2** 完整实验（M2.1~M2.3） | ✅ 已完成（M2.1 全阶段 + D6 真实 LLM + M2.2 分段实验 + M2.3 个人真实测试） | 实验报告 + 修订文档（M21/M22/M23 全报告） | ✅ 实验代码 + 小工具 |
| **Phase 3+** 系统完善 | 理论讨论暂停，见[路线图](./ROADMAP.md#theory-reconstruction) | 研究文档 + 应用原型设计 | ✅ sge/ Python 包 + 实验代码 + 原型代码 |

**关键区分**：
- **SelfLab 主仓库**：始终是**研究文档**为主导
- **实验代码**：Phase 1+ 出现，存放于 `experiments/`，**一次性**，不演进为可复用应用
- **Phase 3 已建立 `sge/` Python 包**（pip install sge）—— 可复用代码的归宿

详细约定见 [CLAUDE.md §实验代码约定](./CLAUDE.md)。

## SGE 三个阶段（通俗版）

阶段完成表示已执行当时的研究计划。下面按现有证据概括它们能回答的问题。

| 历史阶段 | 观察过什么 | 还缺什么 |
|---|---|---|
| Phase 1 | [事件流下的价值向量分化](./experiments/M12_TRIPLET_REPORT.md)及[反思条件](./experiments/M13_REFLECTION_TEST_REPORT.md) | 在新情境中检验实际取舍，分开模拟规则、事后解释和行为 |
| Phase 2 | [分段运行的指标](./experiments/M22_V6_LONG_REPORT.md)与[个人自述](./experiments/M23_PERSONAL_REALITY_REPORT.md) | 核验同一个体跨段延续，区分摘要吻合与个人判断。四段分别初始化的 250 轮不能充当同一个体的连续千轮 |
| Phase 3 | [历史规划](./research/phase3/)及已有的状态保存和会话能力 | 比较无历史、只读经历、恢复经历及长期状态时的选择。尚未验证持续自我或主观体验 |

### 项目根本立场（三原则，2026-06-19 新增）

所有 SGE 决策都优先用这三个原则评估（详见 [SGE-Key-Insights.md §洞察 30](./SGE-Key-Insights.md) 和 [discussions/2026-06-19-sge-phase0-closeout-three-principles-anchoring.md](./discussions/2026-06-19-sge-phase0-closeout-three-principles-anchoring.md)）：

| 原则 | 含义 |
|------|------|
| **1. 研究+产品一体两面** | SGE 同时是研究纲领和**产品底座**——为多场景复用设计（数字孪生、AI 教练、数字人）|
| **2. SGE 是根本** | 当外部参考（AiBeing、金观涛哲学等）与 SGE 自身需要冲突时，**SGE 自我一致性优先** |
| **3. 逐步验证、逐步扩展** | 反对过早复杂化（3 层结构）和过早简化（drives/values 合并）；先做能区分假设的最简版本 |

**Bisen 关键表态**："研究探索与具体应用两者是一体两面。"

## 核心命题

旧纲领提出记忆、反思、价值、身份与叙事五类候选机制。新版把它们各自的作用交给[可以落空的预测](./research/sge-core/Artificial-Self-Research-v0.3.md#hypotheses)检验。一个个体可以承认过去的选择是自己作的，同时有理由改变今天的决定。我们要分别核对行动归属、往事的实际影响、如今是否仍认可原理由。

## 子项目

| 子项目 | 目标 | 状态 |
|--------|------|------|
| **SGE（自我生成）** | 验证 AI 能否形成持续自我 | Phase 0 ✅ / Phase 1 ✅ / Phase 2 ✅ / Phase 3 理论讨论暂停 |
| **A→B（学习状态迁移）** | 人的学习状态如何估计与迁移 | 调研完成（`research/cognitive-architecture/`） |

A→B 与 SGE 共享 7 个认知科学工具但目标不同，详见 [CLAUDE.md §子项目 A→B 调研](./CLAUDE.md)。

## 使用约定

与 Claude 协作时，使用以下关键词触发不同工作流：

| 关键词 | 工作流 | 结果存放 |
|--------|--------|---------|
| **"深度分析"** 或 **"深度研究"** | 对某个主题进行深入调研和分析 | 结果存到 `research/` 对应子目录 |
| **"深度探讨"** | 对某个话题进行对话式探讨 | 走完整闭环流程（见下方） |

**"深度探讨"闭环流程**（[CLAUDE.md §核心工作流](./CLAUDE.md) 6 步）：

```
深度探讨 / 深度分析
    │
    ▼
【第 0 步】深度分析 → 存档到 research/ 对应子目录
    │
    ▼
【第 1 步】讨论存档 → discussions/YYYY-MM-DD-主题.md
    │
    ▼
【第 2 步】是否产生关键洞察？
    │
    ├── 否 → 继续
    │
    └── 是 → 添加到 SGE-Key-Insights.md
              │
              ▼
          【第 3 步】检查项目级文档是否需要修正
              │
              ├── 是 → 修正 PRD/ARCH/DESIGN/ROADMAP/DEVELOP
              │         更新 CHANGELOG.md
              │
              └── 否 → 仅更新 CHANGELOG.md
    │
    ▼
【第 4 步】会话记录 → 在 discussions/ 生成简要记录
    │
    ▼
【第 5 步】git add + commit + push
```

**讨论文件模板**：[`discussions/_TEMPLATE.md`](./discussions/_TEMPLATE.md) 提供标准化结构。

**每次对话的记录**：无论"深度分析"还是"深度探讨"，每次结束时在 `discussions/` 目录生成一个简要的会话记录，包含日期、主题、核心结论、产出文件列表、是否产生关键洞察。命名格式：`YYYY-MM-DD-主题.md`。

## 项目结构

```
SelfLab/
├── SGE-Status-Map.md                      # 项目战略仪表盘（已稳固/关键不确定性/下一步动作）
├── SGE-Key-Insights.md                    # 关键洞察集与 FR 索引
│
├── PRD.md                                 # 产品需求文档（FR-1~10 + 验收标准）
├── ROADMAP.md                             # 路线图（Phase 0~3 + M1.1~M3.3）
├── ARCH.md                                # 架构文档（4 层架构 + 三视图对照）
├── DESIGN.md                              # 详细设计文档（算法、数据结构、参数）
├── DEVELOP.md                             # 开发规范（技术栈 SSOT）
├── CHANGELOG.md                           # 变更日志（含版本号约定、提交索引）
│
├── research/                              # 研究文档
│   ├── sge-core/                          # SGE 核心研究
│   │   ├── Artificial-Self-Research-v0.1.md     # 研究纲领 v0.1
│   │   ├── Artificial-Self-Research-v0.2.md     # 历史研究纲领
│   │   ├── Artificial-Self-Research-v0.3.md     # 理论重构草案
│   │   ├── SGE-Core-Insight-Is-vs-Ought.md      # 核心领悟：实然与应然的分野
│   │   ├── SGE-Corrected-Judgment-and-Application-Logic.md  # 修正判断与应用逻辑
│   │   ├── SGE_AI_Value_Emergence_Authenticity.md           # 金观涛真实性哲学与AI价值涌现
│   │   ├── SGE-Authenticity-vs-Simulation-Operationalization.md  # 真我 vs 精致模拟可操作化（P5-1）
│   │   ├── SGE-Phenomenology-Deep-Dive.md           # 现象学深度对接（P5-6）
│   │   ├── SGE-Cross-Cultural-Self-Views.md         # 多文化自我观（P5-7）
│   │   └── SGE-Consciousness-Theory-Mapping.md      # 意识理论对接（P5-8）
│   │
│   ├── sge-feasibility/                   # SGE 可行性评估
│   │   ├── SGE-Engineering-Feasibility-Analysis.md            # 工程实现可行性
│   │   ├── SGE-Existing-Attempts-and-Gap-Analysis.md          # 现有尝试与空白分析
│   │   ├── SGE-Technology-Stack-Overview.md                   # 技术栈全景（SSOT: DEVELOP.md）
│   │   ├── SGE-Experiment-Protocol.md                         # 实验运行与评估手册
│   │   ├── SGE-Memory-Layer-Design.md                         # 记忆层正式设计文档
│   │   ├── SGE-Failure-Mode-Deep-Analysis.md                  # 失败模式深度分析（P5-2）
│   │   ├── SGE-Alternative-Architectures.md                   # 替代架构探索（P5-3）
│   │   ├── SGE-M11-Experiment-Design.md                       # M1.1 实验详细设计（P5-5）
│   │   └── Analysis-Cognitive-State-A-to-B-Relevance-and-Feasibility.md  # A→B 关联性分析
│   │
│   ├── sge-learning/                      # 借鉴与学习
│   │   ├── SGE-Learning-from-AiBeing.md              # AiBeing 引擎借鉴分析
│   │   ├── SGE-Learning-from-Authenticity-Philosophy.md  # 金观涛真实性哲学借鉴
│   │   └── SGE-Feasibility-Impact-on-AtoB.md          # SGE 对 A→B 项目的影响
│   │
│   └── cognitive-architecture/            # 认知架构调研（A→B 子项目）
│       ├── Cognitive-Architectures-Overview.md        # 经典认知架构综述
│       ├── Cognitive-State-A-to-B-Research.md         # A→B 认知状态调研（完整版）
│       ├── Cognitive-State-A-to-B-Distilled.md        # A→B 调研（精要版）
│       ├── Shared-Cognitive-Science-Toolbox.md        # 认知科学底层工具箱
│       └── SGE-Cognitive-Tools-Application.md         # 7 个认知工具的具体应用（P5-4）
│
├── research/phase3/                        # Phase 3 规划 SSOT（2026-06-22）
│   ├── 00-overview/                       # 战略层：应用场景、架构边界、风险、路线图
│   ├── 10-engineering/                     # 工程层：persistence、session、context-injection、testing
│   ├── 20-domain-knowledge/               # 领域知识层：K12/认知科学/历史人物/通用应用
│   ├── 30-cross-project/                   # 跨项目：SGE×A→B/SGE×认知架构
│   └── 90-applications/                    # 应用层：K12数字孪生/A→B/历史人物/通用 PoC 设计
│
├── sge/                                    # Phase 3 可复用 Python 包（pip install sge）
│
├── references/                            # 参考资料
│   ├── AiBeing-Core-Engine-Reference.md             # AiBeing Genome v10 引擎（16篇合并）
│   ├── Philosophy-of-Authenticity.md                # 金观涛真实性哲学
│   ├── LLM_and_Cognitive_Architecture_Complete_Discussion.md  # LLM与认知架构讨论
│   └── Glossary.md                                  # SGE 核心术语表（含使用规范）
│
├── discussions/                           # 讨论存档
│   ├── _TEMPLATE.md                                 # 标准化讨论文件模板
│   └── YYYY-MM-DD-主题.md                           # 每次对话的会话记录
│
├── prototypes/                            # 架构原型
│   ├── README.md                                    # 目录说明
│   └── sge-architecture-overview.md                 # SGE 4 层架构图（含跨层数据流 v2）
│
└── experiments/                           # 实验代码（Phase 1+，一次性）
    ├── README.md                                    # 实验代码约定与命名
    ├── notebooks/                                   # Jupyter notebooks
    ├── scripts/                                     # ad-hoc 脚本
    ├── analysis/                                    # 数据处理
    └── configs/                                     # 实验配置
```

> **关于 experiments/**：本目录用于 Phase 1+ 的实验代码，遵循 [CLAUDE.md §实验代码约定](./CLAUDE.md)——**一次性、不演进为应用、归档不修改**。Phase 0 阶段此目录为空（仅 README）。

## 关键 SSOT（Single Source of Truth）

| 主题 | SSOT 文档 | 其他文档 |
|------|----------|---------|
| **研究问题与判据** | [纲领 v0.3 草案](./research/sge-core/Artificial-Self-Research-v0.3.md) | [证据说明](./research/sge-feasibility/SelfLab-Judgment-Evidence.md) |
| **项目版本号** | [CHANGELOG.md](./CHANGELOG.md) | 各项目级文档头部"项目版本"字段 |
| **Epoch 数字约定** | [PRD §5.1](./PRD.md) | [ROADMAP §里程碑](./ROADMAP.md) 引用 |
| **技术栈选型** | [DEVELOP.md §二](./DEVELOP.md) | [SGE-Technology-Stack-Overview.md](./research/sge-feasibility/SGE-Technology-Stack-Overview.md) 调研 |
| **参数默认值** | [DESIGN.md §八](./DESIGN.md) | [DEVELOP.md §六 配置管理](./DEVELOP.md) 引用 |
| **核心术语定义** | [references/Glossary.md](./references/Glossary.md) | 所有文档引用 |
| **架构图** | [prototypes/sge-architecture-overview.md](./prototypes/sge-architecture-overview.md) | [ARCH.md §1.2](./ARCH.md) 引用 |
| **关键洞察** | [SGE-Key-Insights.md](./SGE-Key-Insights.md) | 各项目级文档交叉引用 |

## 参与者

- Bisen（项目发起人，关注 AI 认知架构与人工自我的研究者）
- AI 协作伙伴（ChatGPT、Gemini、Claude 等）

## 当前状态

见 [ROADMAP 的重构进度](./ROADMAP.md#theory-reconstruction)与[变更日志](./CHANGELOG.md)。实验原始结论和当时的通过标准保留在 [experiments](./experiments/) 和 [PRD 第六节](./PRD.md#六成功标准)。应用演示与并行的 A→B 研究不决定人工自我的验收条件。
