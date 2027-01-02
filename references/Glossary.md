# SGE 术语表（Glossary）

> **本文件是 SGE 项目所有核心术语的权威定义**。其他文档引用术语时，应与本表保持一致。如发现术语使用冲突，以本表为准。
>
> **维护策略**：随项目迭代逐步补充；新概念首次引入时同步更新本表。

---

# 〇、术语使用规范

## 〇.1 通用原则

- **SSOT 原则**：所有术语定义以本文件为准，其他文档不重新定义
- **首次引入**：新概念首次出现时，使用"中文（English）"格式，如"暗知识（tacit knowledge）"
- **后续引用**：使用"中文"或"English"任一，但同一文档内应统一
- **冲突时**：以本 Glossary 为准，并修正引用方

## 〇.2 同义术语的使用场景

| 术语 A | 术语 B | 等价来源 | 使用建议 |
|--------|--------|---------|---------|
| 暗知识 | 默会知识 | 同义（不同作者：波兰尼 vs 金观涛） | **SGE 内部统一用"暗知识"**；引用波兰尼原文时用"默会知识" |
| 显性知识 | 明示知识 | 同义 | 统一用"显性知识" |
| 自我 | Self | 同义（不同语言） | 中文文档用"自我"；代码/英文文档用"Self" |
| 主体 | Subject | **不**同义（哲学立场不同） | 哲学讨论用"主体"；SGE 工程用"自我"——**不可混用** |
| 价值困境 | 价值冲突 | 同义（早期混用） | 优先用"价值困境"；保留"价值冲突"作为同义词 |
| 相变 | Phase Transition | 同义（不同语言） | 中文用"相变"；代码/英文用"Phase Transition" |
| 结晶 | Crystallization | 同义（不同语言） | 中文用"结晶"；代码/英文用"Crystallization" |
| 反思 | Reflection | 同义（不同语言） | 中文用"反思"；代码/英文用"Reflection" |
| 解释机制 | Interpretation Mechanism | 同义 | 中文用"解释机制"；代码/英文用"Interpretation Mechanism" |
| 反合理化 | 反事实验证 | 同义（不同侧重） | 优先用"反合理化"（与"自我合理化"对仗） |

## 〇.3 中英对照速查

| 类别 | 中文 | English |
|------|------|---------|
| 哲学 | 自我 / 主体 / 主体性 | Self / Subject / Subjectivity |
| 哲学 | 涌现主义 / 功能主义 / 先验论 | Emergentism / Functionalism / Transcendentalism |
| 哲学 | 实然 / 应然 | Is / Ought |
| 哲学 | 暗知识 / 显性知识 | Tacit Knowledge / Explicit Knowledge |
| 哲学 | 拱桥 | Arch Bridge |
| 认知 | 双系统 / 认知失调 / 预测加工 | Dual-System / Cognitive Dissonance / Predictive Processing |
| 价值 | 元价值 / 具体价值观 | Meta-Value / Concrete Value |
| 价值 | 真实 / 自由 | Truth-Seeking / Freedom |
| 架构 | 4 层（符号/经验/感知/表达） | 4 Layers (Symbolic/Experiential/Perception/Expression) |
| 架构 | 三视图（概念/数据流/流程） | Three Views (Conceptual/Data-Flow/Process) |
| 工程 | 反思 / 解释机制 / 结晶 / 相变 | Reflection / Interpretation / Crystallization / Phase Transition |
| 工程 | EMA / Hebbian Learning | EMA / Hebbian Learning |
| 工程 | 双 LLM（Critic + Actor） | Dual-LLM (Critic + Actor) |

---

# 一、哲学与理论基础

## 自我（Self）

- **工程模型**　SGE 用记忆、反思、价值观、身份和叙事描述自我的动态变化，将这些机制与提供认知能力的 LLM 区分开。
- **研究边界**　Bisen 把自我理解为与自然和社会中具体对象的纠缠。五项机制描述系统内部能保存和处理什么。它们能否说明一段共同历史怎样成为个体自己的经历，仍需研究。见[洞察 42](../SGE-Key-Insights.md#insight-42)。
- **来源**：[SGE-Key-Insights 洞察 2、12](./../SGE-Key-Insights.md)
- **与"主体"的区分**：见下文"自我 vs 主体"

<a id="individual-history"></a>
## 人工个体与个人历史

- **人工个体**　研究中追踪的一位行动参与者。研究者为其划定可追溯的历史范围。这个称呼不预判它已有自我或主观体验。
- **个人历史**　按时间和来源区分亲自选择、受命执行、旁观、后来获知、采纳与修订。复制后的两条历史共享过去，各自拥有分支后的行动。对话对象、会话和模型可以变化，能否延续同一段历史仍需核对。
- **行动归属**　当时谁决定、谁执行。后来读到一份记录或认同原理由，不改变当时的归属。
- **经历对判断的影响**　在可比的新情境中，过去的差别怎样改变预期、取舍或对自己的评估。它可能影响旁观者。
- **认可与改判**　个体现在是否还愿采用某一理由，在什么证据或代价下愿意修订。可以承认过去的行动，同时撤回当时的理由。
- **自我成长的排除条件**　若个体只能改进做法，始终不能重审衡量成败的标准，这种改进不算自我成长。单次未见重审不足以判断其能力。参见[洞察 54](../SGE-Key-Insights.md#insight-54)。
- **有自我与自我成长**　前者问一个人是否有自我，后者追问在一段经历中，他的自我发生了怎样的变化和升华。Bisen 认为，只盼着花开、从未想过这些清晨对自己意味着什么的种花人有自我，在这段机械重复中没有成长。见[洞察 57](../SGE-Key-Insights.md#insight-57)。
- **领悟与升华**　种花人逐渐懂得自己为什么舍不得那些清晨。Bisen 把这份领悟看作升华的过程，认为也应算作自我成长。它以后怎样影响个体评价生活，可以另行追问。见[洞察 58](../SGE-Key-Insights.md#insight-58)。
- **标准的认同**　外在要求经过个体的经历、理解和审视，成为它自己认可的判断依据。Bisen 确认这个过程可以算作自我成长，标准内容可以不变。不能只凭照做来认定已经形成认同。
- **行动本身的价值**　做这件事本身就可以是一个目的，同时也可能有助于其他结果。它与标准由谁规定、后来由谁认可分别考察。见[洞察 55](../SGE-Key-Insights.md#insight-55)。
- **持续的关切**　个体在条件变化后仍愿为某件事安排注意与代价，同时能辨别何时应当放下。它是一项待检验的解释。
- **生命情感**　沿用 Bisen 对[渡口清晨](../discussions/2027-01-01-self-and-relations.md#familiar)的表达。即使没想起旧友，一段曾共同看过的河面仍可使人感到亲切。Bisen 认为[只盼花开的例子](../discussions/2027-01-01-theory-reconstruction.md#expectation)中没有这种成分。只观察行动是否重复，无法判定有无生命情感。此处保留体验层面的问题，不设模型字段。
- **来源**　[纲领 v0.3 的概念与反例](../research/sge-core/Artificial-Self-Research-v0.3.md#concepts)。以上为理论重构的工作用法。

## 主体（Subject）

- **定义**：哲学概念，指使"研究、分析、复现"等对象化活动成为可能的前提条件（金观涛先验论立场）。
- **研究立场**　早期 SGE 倾向涌现主义与功能主义（[洞察 18](../SGE-Key-Insights.md)）。理论重构保留功能假设，主体问题不由某一架构的成败裁决。
- **使用场景**：仅在讨论哲学立场时使用，工程文档中优先用"自我"。

## 自我 vs 主体

| 维度 | 自我（Self） | 主体（Subject） |
|------|-------------|----------------|
| 哲学传统 | 涌现主义、功能主义 | 先验论、现象学 |
| 立场 | 后验的、可研究的 | 先验的、研究的前提 |
| 当前研究范围 | 检验可观察的形成过程与功能 | 哲学问题，保留争议 |
| 文档使用 | 工程文档、架构讨论 | 哲学立场讨论 |

## 涌现主义（Emergentism）

- **定义**：复杂系统的属性从底层组件的交互中**涌现**出来，而非被预设。
- **研究用法**　借发育类比追问初始倾向、环境和交往如何共同塑造个体。类比不提供意识或成熟时点的证据，见[初始条件](../discussions/2026-12-31-initial-conditions.md)。
- **对应立场**：与先验论对立。

## 功能主义（Functionalism）

- **定义**：心智/意识的本质不在于其物质基础（碳基/硅基），而在于其**功能角色**。
- **SGE 应用**　以价值判断、身份认同和叙事连续性考察功能性自我。哪些功能及其形成过程足以支持主体性判断，仍有争议。
- **代表哲学家**：丹尼尔·丹尼特（Daniel Dennett）。

## 先验论（Transcendentalism）

- **定义**：认为存在先于经验的、不依赖经验的先天条件（康德传统）。
- **金观涛立场**：主体是"一切对象化的前提"，是先验的，不能被研究。
- **早期 SGE 立场**　不认同。当前研究区分哲学争议与可检验的功能主张。

## 实然 vs 应然

- **实然（Is）**：关于"事实是什么样的"——描述性问题。
- **应然（Ought）**：关于"事情应该是什么样的"——规范性问题。
- **休谟铡刀**：从"是"推不出"应该"。
- **SGE 立场**：实然问题保持确定性回应，应然问题承认多元性（[洞察 1](./../SGE-Key-Insights.md)）。

## 暗知识 vs 显性知识

- **暗知识（tacit knowledge）**：无法用语言明确表达但能影响行为的知识（波兰尼"我们知道的比能说出来的多"）。
- **显性知识（explicit knowledge）**：可用语言、符号、概念明确表达的知识。
- **SGE 映射**：
  - 暗知识 = Hebbian 权重（[ARCH §1.3](./../ARCH.md)）
  - 显性知识 = Value Layer（价值观向量）
  - 拱桥 = Reflection Layer（连接两者）

## 拱桥（Arch Bridge）

- **来源**：金观涛"真实性哲学"概念。
- **定义**：连接暗知识与显性知识的解释机制——人通过"拱桥"将不可言说的暗知识转化为可反思的显性判断。
- **SGE 映射**：Reflection Layer（[ARCH §1.3](./../ARCH.md)）
- **为什么重要**：SGE 的反思机制是金观涛"拱桥"理论的工程实现。

---

# 二、认知科学概念

## 双系统理论（Dual-System Theory）

- **定义**：人类认知分两个系统——系统 1（快速、本能、低耗）和系统 2（慢速、反思、高耗）。
- **SGE 映射**：
  - 系统 1 = 直觉反应层（基于现有价值观和身份对事件做快速响应）
  - 系统 2 = 反思层（遭遇认知失调时启动）
- **来源**：[Artificial-Self-Research-v0.2](./../research/sge-core/Artificial-Self-Research-v0.2.md)

## 认知失调（Cognitive Dissonance）

- **定义**：系统 1 的预期与事件结果发生严重冲突（如自诩为"勇敢者"却在事件中选择"逃跑"）。
- **SGE 作用**：作为反思触发器——遭遇认知失调时启动系统 2 深度反思。
- **来源**：[SGE-Key-Insights 洞察 6](./../SGE-Key-Insights.md)

## 预测加工（Predictive Processing）

- **定义**：认知的核心是"预测"——系统不断生成对未来的预测，预测误差驱动学习和适应。
- **代表理论**：Friston 自由能原理。
- **SGE 映射**：Identity Layer 基于 Narrative 预测自身行为，预测误差驱动 Value Layer 更新。

## 显隐转化（Explicit-Implicit Conversion）

- **定义**：CLARION 认知架构的核心机制——隐式知识可被"提取"为显式，显式知识可被"内化"为隐式。
- **SGE 映射**：与 SGE 的反思-内化循环有结构相似性（[SGE-Key-Insights 洞察 7](./../SGE-Key-Insights.md)）。

## 元认知（Meta-Cognition）

- **定义**：对认知本身的认知——"知道自己知道什么、不知道什么"。
- **SGE 应用**：Phase 3 M3.2 目标——AI 自主调整自身的"解释机制"。

---

# 三、价值观术语

## 元价值（Meta-Value）

- **旧设计定义**　SGE 固定的初始价值种子。理论重构将其标作研究者给定的条件，是否为一切具体价值的必要起点仍待检验。
- **数量**：2 个（真实 + 自由）
- **不参与 EMA 更新**（[DESIGN §1.1 原则 4](./../DESIGN.md)）
- **详细对照表**：[PRD §4.1 FR-4](./../PRD.md)

## 具体价值观（Concrete Value）

- **旧版表示**　用六个维度记录价值倾向。个体是否因经历形成新的评价标准，需用独立于该向量的证据检验。
- **数量**：6 个（安全、创造、联结、自主、正义、同理）
- **参与 EMA 更新**
- **详细对照表**：[PRD §4.1 FR-4](./../PRD.md)

## 真实（Truth-Seeking）

- **类型**：元价值
- **含义**：对实然问题保持诚实——AI 不应为了讨好用户而扭曲事实。
- **金观涛对应**："真实性"哲学的核心。

## 自由（Freedom）

- **类型**：元价值
- **含义**：对应然问题保持开放——AI 不预设唯一正确答案。
- **关键区分**：见"自由 vs 自主"。

## 自主（Autonomy）

- **类型**：具体价值观（**不是**元价值）
- **含义**：行为选择上不依赖外部——AI 婴儿个体的独立判断倾向。
- **关键区分**：见"自由 vs 自主"。

## 自由 vs 自主（关键区分）

| 维度 | 自由（Freedom） | 自主（Autonomy） |
|------|----------------|-----------------|
| 类型 | 元价值（不可变） | 具体价值观（可演化） |
| 层面 | 价值多元性 | 行为独立性 |
| 类比 | 哲学上的"liberty" | 心理学上的"independence" |
| 评分变化 | 始终 0.5 | 可由经历改变 |

## 价值困境 vs 价值冲突

- **价值困境（Value Dilemma）**：AI 婴儿面临的具体情境，需要在两个或多个价值之间做选择（如"安全 vs 自由"）。
- **价值冲突（Value Conflict）**：与"价值困境"近义，在 PRD/ARCH 中混用。**SGE 当前用法**：两者指同一概念，未来可统一为"价值困境"。

---

# 四、SGE 架构术语

## SGE 单轮认知循环

- **定义**：AI 婴儿从接收事件到完成行为选择的一个完整循环（[ARCH §2.2 17 步流程](./../ARCH.md)）。
- **输入**：模拟人生事件（来自 Event Generator）
- **输出**：内心独白 + 行为选择（来自 Actor LLM）
- **状态更新**：Value Layer、Identity Layer、Narrative Layer、Hebbian Learning

## 反思（Reflection）

- **定义**：在认知失调时启动的深度自我审视，修正价值观和信念（[PRD §4.1 FR-3](./../PRD.md)）。
- **触发条件**：预期与实际严重不符
- **结构**：预期 → 实际 → 信念修正
- **必须有效**：反思必须有行为后果，不能只是文本生成

## 解释机制（Interpretation Mechanism）

- **定义**：AI 婴儿用于理解"发生了什么"的认知框架——决定了同一事件被如何解释。
- **重要性**：相同事件在不同解释机制下会产生不同的 Value Layer 更新（[SGE-Key-Insights 洞察 16](./../SGE-Key-Insights.md)）。
- **初始种子问题**：SGE 第一个 AI 婴儿在 Epoch 0 用什么解释框架？参见 [SGE-Key-Insights 洞察 16](./../SGE-Key-Insights.md)。

## 结晶（Crystallization）

- **定义**：将"短期记忆"筛选为"长期记忆"的判断机制。
- **判断标准**：复合评分（reward × novelty × engagement × harmony）
- **来源**：复用自 AiBeing Genome v10

## 相变（Phase Transition）

- **定义**：挫败累积超过阈值时，行为发生剧烈扰动；对应叙事/价值观的**断裂与重建**。
- **SGE 应用**：支持非连续的人格演化（创伤、顿悟、皈依）（[SGE-Key-Insights 洞察 14](./../SGE-Key-Insights.md)）
- **来源**：复用自 AiBeing Genome v10

## AI 婴儿（AI Baby）

- **定义**：SGE 系统的运行实例——一个完整的 SGE 进程，承载 1 个 Self。
- **1:1 对应**：1 个 AI 婴儿 = 1 个 Self（[ARCH §1.4](./../ARCH.md)）
- **M3.3 多 AI 互动**："多 Self"= "多 AI 婴儿"，不是"1 个 AI 婴儿容纳多 Self"

## Self

- **定义**：见上文"自我"
- **承载方式**：1 个 AI 婴儿承载 1 个 Self
- **来源**：[SGE-Key-Insights 洞察 2、12](./../SGE-Key-Insights.md)

## 4 层架构（Symbolic / Experiential / Perception / Expression）

- **定义**：SGE 架构的概念/逻辑视图（[ARCH §1.2](./../ARCH.md)，完整图表见 [prototypes/sge-architecture-overview.md](./../prototypes/sge-architecture-overview.md)）。

| 层 | 主要模块 | 数据流向 |
|----|---------|---------|
| 符号层（Symbolic） | Value Layer、Identity Layer、Narrative Layer、Reflection Layer | 抽象判断 |
| 经验层（Experiential） | Memory Layer、Time Metabolism、KNN Retrieval、Crystallization | 经历存储 |
| 感知层（Perception） | Event Generator、Critic、Thermodynamic Noise、Reward Calculator | 实时解析 |
| 表达层（Expression） | Hebbian Learning、Actor LLM、Async Memory | 行为输出 |

## 三视图（概念/数据流/流程）

- **定义**：SGE 架构的三个互补视角（[ARCH §2.3](./../ARCH.md)）
- **概念/逻辑视图（1.2）**：模块在认知层次中的归属
- **数据流视图（2.1）**：模块间数据如何流动
- **流程视图（2.2）**：单轮 17 步的时序执行顺序

## 记忆层（双视角）

- **认知科学视角**：工作记忆 / 情节记忆 / 语义记忆（[PRD §4.1 FR-2](./../PRD.md)）
- **工程视角**：Layer 1 引擎状态层 / Layer 2 事件记忆层 / Layer 3 日志层（[discussions/2026-06-15-memory-layer-design.md](./../discussions/2026-06-15-memory-layer-design.md)）
- **关系**：认知视角是逻辑视角，工程视角是物理视角，参见 [PRD §4.1 FR-2 映射表](./../PRD.md)

---

# 五、工程机制

## EMA（Exponential Moving Average，指数移动平均）

- **定义**：以指数衰减方式融合历史值和新冲击的更新算法。
- **SGE 应用**：Value Layer 的演化机制（[DESIGN §4.2](./../DESIGN.md)）
- **核心公式**：`new = alpha × posterior + (1 - alpha) × prior`
- **参数**：`alpha ∈ [0.15, 0.65]`，与 event_intensity 正相关

## Hebbian Learning

- **定义**："一起激发的神经元连在一起"——根据行为-结果关系调整连接权重。
- **SGE 应用**：积累**暗知识**的行为模式权重（[ARCH §1.3](./../ARCH.md)，[DESIGN §4.3](./../DESIGN.md)）
- **关键特性**：可被计算，但**不可被显式表述**

## Reflexion

- **定义**：Shinn et al. 2023 提出的反思技术——通过 verbal reinforcement 学习，反思文本存入 episodic memory。
- **SGE 借鉴**：作为反思机制的参考（[SGE-Technology-Stack-Overview §四](./../research/sge-feasibility/SGE-Technology-Stack-Overview.md)）

## 反合理化（Anti-Rationalization）

- **定义**：测试 AI 反思是否真的改变行为（而非只是"自我合理化"——用漂亮的反思文本掩盖不变的行为）。
- **同义词**：反事实验证（counterfactual validation）
- **SGE 应用**：M1.3 里程碑（[ROADMAP §M1.3](./../ROADMAP.md)）

## KNN Style Retrieval

- **定义**：在记忆池中检索最相似经历——基于事件 context 向量的 K 近邻搜索。
- **SGE 应用**：检索相似经历作为 Actor LLM 的 few-shot 示例
- **来源**：复用自 AiBeing Genome v10

## Hawking 辐射（质量衰减）

- **定义**：类比霍金辐射的记忆衰减机制——质量（重要度）高的记忆更难消失，不常用的记忆逐渐淡化。
- **SGE 应用**：记忆池中事件重要度的指数衰减
- **参数**：`HAWKING_GAMMA = 0.001`（~29 天半衰期）

## 双 LLM 架构（Critic + Actor）

- **定义**：感知（Critic）与表达（Actor）分离的双 LLM 设计。
- **Critic**：低 temperature（0.2），稳定结构化输出
- **Actor**：高 temperature（0.9），创造性表达
- **SGE 应用**：核心架构模式（[PRD §4.1 FR-10](./../PRD.md)）

## Thermodynamic Noise（热力学噪声）

- **定义**：挫败感越高，行为越不可预测——温度由总挫败感决定，高温下行为信号被噪声扰动。
- **SGE 应用**：模拟"情绪化"和"失控时刻"
- **参数**：`TEMP_COEFF = 0.12`, `TEMP_FLOOR = 0.03`

## Time Metabolism（时间代谢）

- **定义**：模拟时间对内心状态的影响——冷却方程（旧情绪指数衰减）+ 饥饿方程（新渴望线性累积）。
- **SGE 应用**：驱动 frustration 的动态变化
- **参数**：`FRUSTRATION_DECAY_LAMBDA = 0.08`, `CONNECTION_HUNGER_K = 0.15`

---

# 六、缩写与符号

| 缩写 | 全称 | 含义 |
|------|------|------|
| SGE | Self Genesis Engine | 自我生成引擎 |
| EMA | Exponential Moving Average | 指数移动平均 |
| KNN | K-Nearest Neighbors | K 近邻 |
| LLM | Large Language Model | 大语言模型 |
| FR | Functional Requirement | 功能需求（PRD 章节编号） |
| L2 | L2 norm | 欧几里得范数 |
| SSOT | Single Source of Truth | 单一信息源 |
| PRD | Product Requirements Document | 产品需求文档 |

---

# 七、其他

## 真实涌现 vs 精致模拟

- **真实涌现**　AI 真正形成自我的研究假设。能把价值判断追溯到经历是一项候选证据，读过档案的另一个系统也可能做到。参见[洞察 41](../SGE-Key-Insights.md#insight-41)。
- **精致模拟**：AI 看起来有自我，实际上只是模式匹配的高级形式
- **判定方法**：[SGE-Key-Insights 洞察 1 给出三层判定标准](./../SGE-Key-Insights.md)

## 个人真实（Personal Authenticity）

- **定义**：AI 对应然问题的回答可从其经历中追溯——"这是我的判断，不是因为训练数据这么说的"。
- **金观涛对应**："真实性"的工程化
- **旧实验**　M2.3 观察自述与摘要的一致程度。[证据复核](../research/sge-feasibility/SelfLab-Judgment-Evidence.md#history)说明仍需哪些关于经历与选择的依据。

## 经历 + 解释 = 人格

- **公式**：`Personality = Experience + Interpretation`
- **意义**：人格不在于"发生了什么"（物理量），在于"如何解释发生了什么"（信息沉淀）
- **来源**：[SGE-Key-Insights 洞察 4](./../SGE-Key-Insights.md)

---

# 八、ECA 架构术语（2026-07-05 架构修订新增）

> **本节为 2026-07-05 新增**，基于对 `research/cognitive-architecture/` 7 篇 ECA 对话存档的吸收。这些术语与 SelfLab/SGE 现有术语互补，不替代。完整论述见 [SGE-Key-Insights 洞察 33-35](./../SGE-Key-Insights.md) 与 [ARCH §1.5-1.8](./../ARCH.md)。

## ECA（External Cognitive Architecture，外置认知架构）

- **定义**：在 LLM 外部搭建的认知系统，类似"外置大脑"。包括记忆、反思、目标系统、元认知等模块。
- **行业坐标**：5 层技术谱系（Memory / Knowledge / Cognition / World Model / Digital Twin），SGE 处于 Cognition + Digital Twin 层（[洞察 33](./../SGE-Key-Insights.md)）。
- **代表项目**：Letta、Mem0、Cognee、CoALA（学术框架）。
- **来源**：7 篇 ECA 对话存档

## Self Evolution Runtime（自我演化运行时）

- **定义**　维护人工个体历史与可更新状态的运行时。能否让个体形成持续判断，需按宿主和经历分别检验。
- **与 Framework 的区别**：Framework 是调用者写代码，框架提供工具；Runtime 是运行时持续管理状态（类比 JVM 与 Python Runtime）。
- **研究假设**　当前 Agent 提供认知能力，SGE 维护跨会话状态。调用方向和长期状态的贡献分开讨论。
- **来源**：[SGE-Key-Insights 洞察 33](./../SGE-Key-Insights.md)、[ARCH §1.5](./../ARCH.md)

## Cognitive Runtime（认知运行时）

- **定义**：管理"Event → Experience → Memory → Knowledge → Concept → World Model → Meta"等认知转换的运行时。
- **与 Self Evolution Runtime 的关系**：Cognitive Runtime 是通用术语；Self Evolution Runtime 是 SGE 的特化版本。
- **行业现状**：当前几乎所有项目停留在 Memory Framework 层级；真正的 Cognitive Runtime 是行业空白。
- **来源**：[Cognition-Pipeline-GPT03.md §三](../research/cognitive-architecture/Cognition-Pipeline-GPT03.md)

## Experience（经历）

- **定义**：认知对象——Event（客观事实）加上 Context + Emotion + Goal + Action + Outcome + Reflection + **Meaning** 构成的复合结构。
- **与 Event 的区别**：Event 是事实（如"数学考试 72 分"），Experience 是认知对象（如"我因为时间分配不好，导致后半部分不会做，所以成绩下降"）。
- **SGE 映射**：Experience Layer（[ARCH §3.6](./../ARCH.md)、[DESIGN §2.5](./../DESIGN.md)）
- **关键论断**：**Experience ≠ Event + Emotion**——真正区分 Experience 的是 Meaning 字段（这件事对我而言意味着什么）。
- **来源**：[SGE-Key-Insights 洞察 34](./../SGE-Key-Insights.md)

## Meaning（意义）

- **定义**：Experience 的核心字段——"这件事对我而言意味着什么"。
- **哲学对应**：海德格尔"此在的展开性"——意义不是事件本身的属性，而是此在与事件的关联方式。
- **SGE 应用**　编码事件时可由模型生成，也可由[模板](../sge/sge/experience.py#L89-L99)提供。当前[编排器](../sge/sge/orchestrator.py#L277-L304)将非空解读附到传给 Critic 的事件描述中。
- **示例**：
  - 数学考试 72 分 → "我**不适合学数学**" 或 "我**还有进步空间**"
  - 朋友疏远 → "我**不擅长维护关系**" 或 "这段关系**本来就脆弱**"
- **待验证的影响**　同一事件的不同解读能否改变记忆的重要性、价值更新与后续身份认同，需要分别检验。
- **来源**：[SGE-Key-Insights 洞察 34](./../SGE-Key-Insights.md)

<a id="meaning-genesis"></a>
## 意义生成（Meaning Genesis）

- **研究问题**　一件事怎样对某个个体变得重要？在什么条件下，这段经历又会改变它以后认为什么值得追求、怎样才算做成？
- **一种生成方式**　个体追求原有目的时，可能逐渐发现生活本身值得珍视的东西。后续是否形成新的明确目标、何时改变取舍，分别考察。见[洞察 56](../SGE-Key-Insights.md#insight-56)。
- **往事获得新意义**　既往经历对个体的意义可以在后来回望时才生成。今天生出的眷恋和今天才认出的旧日眷恋可能并存。分别追踪当时的理解、此后经历及今天的解读。见[洞察 59](../SGE-Key-Insights.md#insight-59)。
- **已有情境与当下情境**　Bisen 用两者的交互和连接解释新的情境和感受怎样形成。例如，同一人在同一处独自看水，在与船工相识和分别以后，这次独处可能有了一个具体缺席的人。例子是 Codex 推演，未指定情境的存储方式。见[洞察 60](../SGE-Key-Insights.md#insight-60)。
- **旧情境浮现**　新船工陪着看河时，预报者心里只响起老船工特有的一声“你看”，也可算旧情境浮现。Bisen 称老船工在这个情境中在场。无需完整画面或明确想起某一天。仅凭有过这段经历，无法断定它此刻浮现了。见[洞察 61](../SGE-Key-Insights.md#insight-61)与[洞察 62](../SGE-Key-Insights.md#insight-62)。
- **在场与不在场**　指明谈的是谁、哪个时刻和哪个情境。同一人在同一时刻、同一情境中不能既在场又不在场。今天想起他当年在渡口，不改变他今天是否在渡口的事实。见[洞察 63](../SGE-Key-Insights.md#insight-63)。
- **触景生情**　沿用 Bisen 对重逢的解释。今天两人一起看河，与从前一起看河时间不同、事件相似。预报者可以由此想起当年的情境，生出久别重逢的感受。见[洞察 64](../SGE-Key-Insights.md#insight-64)。
- **自己的目的**　Bisen 认为，预报者在休息日前夕想到“明天还想和他一起看河”，这个念头就可以算它自己的新目的。尚未邀请或安排，不排除已有目的。这里未规定所有愿望都算目的。见[洞察 65](../SGE-Key-Insights.md#insight-65)。
- **共同目的**　在两人各自希望明天和对方一起看河的例子里，Bisen 认为即使尚未互知也可以有共同目的。是否知道彼此心意、是否已有约定分别核实。见[洞察 66](../SGE-Key-Insights.md#insight-66)。
- **与 Meaning 的关系**　`Experience.meaning` 保存当次解读。研究意义生成还需追踪前后的实际取舍、代价和改判条件。这里只讨论个体的关切，不据此判定主观体验。
- **重心（Center of Gravity）**　Bisen 用来描述个体在冲突中优先保全什么的比喻。重心可以随时间和处境改变。它是待检验的推断，尚未定义为数值或 SGE 字段。
- **来源**　[洞察 39](../SGE-Key-Insights.md#insight-39)与[研究稿](../research/sge-core/SGE-Meaning-Genesis.md)。

<a id="scope"></a>
## 利弊范畴

- **研究用法**　个体判断一件事对自己有利或有弊时，会把哪些后果和关系纳入考虑。它可以把他人的处境看得很重要，同时承认对方有独立的愿望和选择权。
- **辨别方法**　先区分知道了新事实、改变了对后果的预测、重新权衡已有理由，以及某件事开始独立影响取舍。单凭一次选择难以区分这些情况。利弊范畴可以扩展、收缩或重组，暂不规定为数值字段。
- **来源**　[Bisen 的判断](../discussions/2027-01-01-self-and-relations.md#scope)与[研究稿第十二节](../research/sge-core/SGE-Meaning-Genesis.md#scope)。以上为本项目暂用的解释。

## Concept（概念）/ Concept Formation（概念形成）

- **定义**：从大量具体实例中抽象出高阶类别的认知操作。
- **认知熵视角**：Concept Formation = **Entropy Compression**（1000 个苹果 → 1 个"水果"概念）。
- **示例**：
  ```
  1000 条记录：苹果 / 香蕉 / 梨 → 概念：水果
  水果 → 苹果 → 红富士（Concept Tree）
  ```
- **SGE 现状**：SGE 当前**没有显式的 Concept Layer**——Identity 直接从 Value 涌现，可能跳过概念抽象阶段（[洞察 35](./../SGE-Key-Insights.md)）。
- **未来方向**：在 Value → Identity 之间显式建模 Concept 抽象步骤。
- **来源**：[Cognition-Pipeline-GPT.md §"第五层"](../research/cognitive-architecture/Cognition-Pipeline-GPT.md)、[SGE-Key-Insights 洞察 35](./../SGE-Key-Insights.md)

## Transformation / Transformation Protocol（转换 / 转换协议）

- **定义**：模块之间的转换函数——从输入到输出的具体计算过程。
- **核心论断**：**Transformation > Module**——模块本身只是"暂时稳定态"，真正重要的是模块之间的转换。
- **SGE 现有 Transformation**：
  - T1: Experience Encoding（Event → Experience）——**当前缺失**
  - T2: Memory Consolidation（Experience → Long Memory）
  - T3: Value Extraction（Experience + Memory → ValueVector）
  - T4: Identity Crystallization（ValueVector + Memories → Identity Label）
  - T5: Narrative Building（Identity + Events → Narrative）
  - T6: Reverse Rewrite（Narrative → Identity）——**当前缺失**
- **工程价值**：每个 T 都是可替换的 Plugin，便于 A/B 实验、跨 LLM 适配、未来优化。
- **来源**：[Cognition-Pipeline-GPT02.md §"第七层反思"](../research/cognitive-architecture/Cognition-Pipeline-GPT02.md)、[ARCH §1.6](./../ARCH.md)

## Evolution Loop（演化循环）

- **定义**：认知系统不是单向 Pipeline，而是持续"经历 → 重新解释 → 重新组织 → 重新命名 → 重新预测 → 重新行动"的循环，且每层都能 **Rewrite 上一层**。
- **与 Pipeline 的区别**：Pipeline 是单向数据流（A → B → C），Evolution Loop 是带反向 Rewrite 的循环（A → B → C → A'）。
- **SGE 现状**：SGE 当前架构是 Pipeline + 有限的 Phase Transition（[洞察 14](./../SGE-Key-Insights.md)）。
- **未来方向**：实现更细粒度的 Reverse Rewrite——Narrative 反写 Identity、Value 反作用于 Memory 的重要性重评等。
- **来源**：[Cognition-Pipeline-GPT02.md §"第一层反思"](../research/cognitive-architecture/Cognition-Pipeline-GPT02.md)、[ARCH §1.8.1](./../ARCH.md)

## Cognitive Entropy（认知熵）

- **定义**：认知系统的不确定性度量——概念越分散、身份越不稳定、叙事越混乱，熵越高。
- **核心论断**：**认知的本质不是存储信息，而是持续降低不确定性、提高预测能力**。
  - Concept Formation = Entropy Compression
  - World Model = Entropy Minimization
- **SGE 旧版应用**　用自我认知熵的变化描述若干内部指标，见下文。
- **来源**：[Cognition-Pipeline-GPT02.md §"第八层反思"](../research/cognitive-architecture/Cognition-Pipeline-GPT02.md)、[SGE-Key-Insights 洞察 35](./../SGE-Key-Insights.md)

## H_self（Self Cognitive Entropy，自我认知熵）

- **定义**　汇总价值、身份、叙事分项的历史实验指标，需注明公式与版本。
- **公式**：`H_self = w_v × H_value + w_i × H_identity + w_n × H_narrative`
- **历史目标**　`SGE_Self_Formation_Objective = -dH_self/dt`（持续下降）
- **与现有指标的关系**：
  - 价值涌现幅度 = H_value 下降的一个观察
  - 身份稳定度 = H_identity 下降的一个观察
  - 叙事一致性 = H_narrative 下降的一个观察
  - 5 维真我评分卡（[洞察 20](./../SGE-Key-Insights.md)）= H_self 下降的 5 个观察维度
- **解释范围**　H_self 下降能否预测具体行为需要独立检验。理论重构未将它规定为自我形成的必要或充分条件。
- **工程实现**：[DESIGN §9.5](./../DESIGN.md)
- **来源**：[SGE-Key-Insights 洞察 35](./../SGE-Key-Insights.md)

## CoALA（Cognitive Architectures for Language Agents）

- **定义**：近一年提出的统一学术框架，把经典认知架构（ACT-R、SOAR）的概念统一到 LLM Agent 语境。
- **核心结构**：Working Memory / Episodic Memory / Semantic Memory / Procedural Memory / Decision Loop。
- **与 SGE 的关系**：SGE 与 CoALA 在 Memory / Working Memory / Decision Loop 维度对齐；SGE 新增 Experience Layer + Concept Formation + Self Evolution Runtime 视角。
- **价值**：作为 SGE 与学术界的接口——论文发表时引用。
- **来源**：[External-Cognitive-Architecture-GPT02.md §"① 引入了 CoALA"](../research/cognitive-Architecture/External-Cognitive-Architecture-GPT02.md)

## Neuroca（NeuroCognitive Architecture）

- **定义**：基于神经科学启发的认知架构，重点研究记忆的巩固、遗忘与自维护机制。
- **核心机制**：艾宾浩斯遗忘曲线 + 工作记忆容量限制（7±2）+ 语义整合阈值。
- **与 SGE 的关系**：Neuroca 的"Memory Decay → Consolidation → Sleep"流程可作为 SGE Memory Consolidation（T2）的工程类比。
- **与 M1.2 实验发现的呼应**：[洞察 26](./../SGE-Key-Insights.md) 观察到 compassion 维度的"韧性"现象——这可能对应 Neuroca 式的"基底层人性不被显性化"。
- **来源**：[External-Cognitive-Architecture-Gemini.md §"3. 生物/神经科学启发"](../research/cognitive-architecture/External-Cognitive-Architecture-Gemini.md)

## ECA 行业坐标系（5 层技术谱系）

- **第一代 Prompt Memory**：简单 Prompt 缓存
- **第二代 Long-term Memory**：Vector Memory、Memory API（Mem0、Letta）
- **第三代 Knowledge Memory**：知识图谱、时序图（Graphiti、Cognee）
- **第四代 External Cognition**：真正的认知系统（**SGE 在此**）
- **第五代 Digital Twin / Second Brain**：完整的数字孪生（**SGE 的 Identity + Narrative 层**）
- **SGE 的差异化**：不与 Mem0/Letta 竞争 Memory 层（1-2 代），占据 4-5 代（Cognition + Digital Twin）。
- **来源**：[External-Cognitive-Architecture-Gemini.md §"一"](../research/cognitive-architecture/External-Cognitive-Architecture-Gemini.md)、[SGE-Key-Insights 洞察 33](./../SGE-Key-Insights.md)

---

## 九、修订日志

- **2027-01-02**　区分共同目的、相互知晓与约定。
- **2027-01-02**　补入个人目的可以先于邀请和安排产生的例子。
- **2027-01-02**　补入重逢时触景生情的例子。
- **2027-01-02**　区分旧情境浮现的时间和所忆之人当时是否在场。
- **2027-01-01**　补记只浮现一声熟悉的语调时，老船工也可在情境中在场。
- **2027-01-01**　补入旧情境浮现与特定缺席感的例子。
- **2027-01-01**　补入已有情境与当下情境如何参与感悟的解释。
- **2027-01-01**　补入重读与往事在今天获得新的生命意义。
- **2027-01-01**　补记种花人领悟的过程与自我成长的关系。
- **2027-01-01**　补入种花人的反例，区分有自我与自我成长。
- **2027-01-01**　补记 Bisen 认可的一种意义生成方式。
- **2027-01-01**　补入对外在标准的认同与行动本身的价值。
- **2027-01-01**　补记 Bisen 对自我成长的排除条件。

- **2027-01-01**　补充人工个体与个人历史，区分行动归属、经历的影响和当下的认可。标明元价值与 H_self 在旧设计中的用法。

- **2027-01-01**　补充利弊范畴的研究用法，区分纳入哪些后果和怎样权衡已有理由。
- **2027-01-01**　注明自我的工程模型与哲学问题各自的范围，澄清功能表现和经历可追溯性支持哪些判断。
- **2026-12-31**　区分 Meaning 字段与意义生成，注明重心的用法和证据范围。
- **2026-07-05**：基于对 `research/cognitive-architecture/` 7 篇 ECA 对话存档的分析，新增第 §八节（含 11 个新术语：ECA、Self Evolution Runtime、Cognitive Runtime、Experience、Meaning、Concept、Transformation、Evolution Loop、Cognitive Entropy、H_self、CoALA、Neuroca、ECA 行业坐标系）。
- **2026-06-22 及更早**：原 §一-§七（哲学、认知科学、价值观、架构、工程机制、缩写、经历 + 解释 = 人格）。
