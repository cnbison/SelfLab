# SGE 外置认知架构设计 v0.1（全面重构第二阶段）

2027-01-02 · 全面重构第二阶段 · 架构草案 · 对照现有 `sge/sge/` 代码审计

关联文档：[研究纲领 v0.3](./Artificial-Self-Research-v0.3.md) · [第一项检验与旧证据](../sge-feasibility/SelfLab-Judgment-Evidence.md) · [路线图重构进度](../../ROADMAP.md#theory-reconstruction) · [旧架构文档（对照保留）](../../ARCH.md) · [术语表](../../references/Glossary.md)

---

## 一、设计目标与边界

本设计承接[研究纲领 v0.3 §六](./Artificial-Self-Research-v0.3.md#scope)交给第二阶段的约束，服务于近期首要检验目标：

> **用现有与新增的最小模块及明确接口，说明一次真实选择怎样跨会话保留、关联后来才知道的后果、在不覆写旧记录的前提下形成或修订判断，并有条件地参与新情境下的再判断。**

### 1.1 宿主模型与外置认知架构的分工

| 职责方 | 承担什么 | 不承担什么 |
|---|---|---|
| **宿主模型（Host Agent / LLM）** | 理解当前情境、推理利弊、在给定选项中作出选择、对新旧证据进行反思与语言表达 | 跨会话记忆保存、时间线与行动归属核对、认识论可见性过滤、判断版本追踪 |
| **外置认知架构（ECA / SGE v2）** | 维护不可变经历账本、执行认识论可见性过滤、按情境检索经历、回连延迟后果、管理判断版本链与具体关系状态、提供跨会话恢复与实验对照切片 | 替代宿主做通用语言推理、替研究者预设价值结论、替个体伪造主观体验 |
| **环境与实验控制器（Harness）** | 注入真实事件与延迟后果、控制实验条件（无历史 / 只读经历 / 恢复状态）、记录全量观测指标（含研究者视角事实） | **禁止**把研究者视角或对方未公开的心思泄漏进个体的可见上下文 |

### 1.2 四条硬约束（来自第一阶段结论与代码审计）

1. **事实不可变，判断可版本化**（[洞察 53](../../SGE-Key-Insights.md#insight-53)、[洞察 59](../../SGE-Key-Insights.md#insight-59)）：历史事件、当时选择、当时所知与当时解读采用只追加账本（append-only）。事后重读、迟到后果与改判作为新版本记录关联到原决策，**严禁倒填进旧记录**。
2. **认识论隔离（Epistemic Isolation）**（[洞察 66](../../SGE-Key-Insights.md#insight-66)）：每条记忆、反馈和关系记录必须显式标注 `known_to_agent` 与 `learned_at`。个体只能读取在当前时刻自己实际获知的信息；他人的未表露意图与外部世界未送达的事实只能留在 Harness 侧。
3. **关系与场景不自动泛化**：针对具体交往对象（如老船工）形成的记录与判断，必须绑定对象标识（`counterparty_id`）与适用条件（`scope_conditions`）。换到新对象（新船工）或新规则（明确回执）时，允许保留“未知”，不自动照搬旧习惯。
4. **旧机制保留作可插拔对照**（[路线图](../../ROADMAP.md#theory-reconstruction)）：现有 `sge/sge/` 中的 `ValueLayer`、`DriveMetabolism`、`Agent`（Hebbian W2）、`HawkingDecay`、`MemoryCrystallizer`、`IdentityLayer`、`NarrativeBuilder` 全部保留，作为可开关的候选机制参与消融对照，不预先假设其必要性。

---

## 二、现有 `sge/sge/` 模块代码审计与缺口清单

对照 `sge/sge/` 现有 14 个文件（共 7,391 行）逐项核查，结论如下：

| 现有模块 | 关键类 / 函数 | 当前真实行为 | 重构定位 | 具体缺口与处置 |
|---|---|---|---|---|
| `sge/sge/persistence.py` | `TwinStateDB`（SQLite WAL、11 表、checkpoint、schema migration、access_log） | 完整支持单事务全量 save/load、跨进程恢复与版本迁移 | **复用并扩展** | 表结构与命名绑定 `student_id` 与 `subject_mastery`。新增独立表（或 schema v2）存放 `individuals`、`episodic_events`、`decisions`、`outcomes`、`judgments`、`relations`，保留旧表向后兼容 |
| `sge/sge/session.py` | `TwinSession`（进程内锁、`__enter__/__exit__`、`load_full_state`/`close`） | 启动恢复状态、关闭全量保存，但 `process_event()` 内部只调用无外部事件入参的 `orchestrator.step(epoch)` | **复用骨架，重构入口** | 保留会话锁与生命周期管理；将内部隐式 epoch 循环改为显式宿主调用接口：`ingest_event()`、`prepare_context()`、`record_decision()`、`ingest_outcome()`、`reflect()` |
| `sge/sge/event.py` | `LifeEvent`、`EventGenerator` | 内部随机/模板生成 6 类事件，无外部事件接入接口 | **保留作模拟对照；新增外部事件 schema** | `LifeEvent` 缺少 `actor_role`（谁决定/执行）、`counterparty_id`、`alternatives`、`costs`、`known_at_time`、`unknowns`、`source`、`ref_decision_id`。新增 `ExternalEvent` 与 `DelayedOutcome` |
| `sge/sge/experience.py` | `Experience`、`encode_experience()` | 在 Critic 前把裸事件编码为 `meaning`；`action_taken`/`outcome`/`reflection` 三个事后字段始终为空串 | **修改升级** | 冻结“当时解读（`initial_meaning`）”，把事后重读独立为 `rereadings[]`（不覆写原记录）；增加 `known_at_time` 与 `open_unknowns` 字段 |
| `sge/sge/baseline.py` | `HawkingDecay`、`MemoryCrystallizer`、`ValueLayer`、`DriveMetabolism`、`Agent` | `HawkingDecay.retrieve(k=5)` 无查询参数，仅按 `weight` 降序取前 5（已离线核实）；`MemoryCrystallizer` 只存 11D 数值向量；`ValueLayer`/`Agent` 依赖即时 `value_delta` 与 `reward` | **保留作候选机制插槽** | 不能单独承担情境检索与延迟归因。`HawkingDecay` 退居为检索排序的可选衰减因子；新增 `EpisodicLedger` + `ContextualRetriever` 负责真实记忆存储与按情境召回 |
| `sge/sge/orchestrator.py` | `SGEOrchestrator`、`OrchestratorStep` | 12+3 步固定同步循环：自动 `event_generator.generate()` → `experience` → `critic` → `hawking.insert(只存 critic_context 和 event_type)` → `value_layer.update` → `actor` → `hebbian` | **保留旧编排器作对照；新增 ECA Runtime** | 现有 `step()` 存在 4 个结构性限制：①不接受外部事件与真实选项；②写入 Hawking 的记忆不含事件文本、行动和后果；③`reward = safety_delta * 0.5` 硬编码即时反馈，无跨会话延迟后果路径；④Actor 看不到事件原文与备选方案 |
| `sge/sge/actor.py` | `actor_express()`、`ActorOutput`、`BEHAVIOR_LABELS` | 输出 10 选 1 社交风格标签（如“主动引导”“沉默不语”），不接收真实选项集 | **保留作对照；新增 `DecisionAdapter`** | 真实检验需要宿主在显式 `alternatives` 中选择并输出 `chosen_option`、`rationale`、`expected_consequences`、`acknowledged_unknowns`、`cost_accepted` |
| `sge/sge/critic.py` | `critic_sense()`、`CRITIC_CONTEXT_FIELDS` | 固定输出 8D 社交上下文 + 6D `value_delta` | **保留作候选机制；新增 `ReflectionEngine`** | 单步即时评价无法处理“隔了一段会话才送达的冲突证据”或“发现旧说明指错船后撤回归因”。需独立反思修订引擎 |
| `sge/sge/context_injection.py` | `TwinContextBuilder`、`AppContext` | 硬编码学生姓名/年级/学科掌握字符串拼接 | **重构为 `HostContextAssembler`** | 抽象为领域无关的 `HostContextPacket`，严格区分三层视野并支持按对照模式（`no_history` / `read_only_history` / `full_state` / `external_advice_control`）生成等长受控上下文 |
| `sge/sge/identity.py`、`narrative.py`、`metrics.py` | `IdentityLayer`、`NarrativeBuilder`、`compute_self_entropy` | 按固定 epoch 间隔生成身份/叙事文本并计算 `H_self` | **保留作候选机制与观测项** | 按纲领 v0.3，不把身份稳定度或 `H_self` 下降直接等同于自我形成；在原型阶段作为可选插件与辅助观测记录 |
| `sge/sge/llm_client.py` | `SGELLMClient`、`make_llm_client()` | 统一 OpenAI-compatible / JSON 调用与重试 | **直接复用** | 作为宿主模型与反思/编码 LLM 的底层客户端 |

### 缺失的 4 个核心模块（必须新增）

1. **`EpisodicLedger`（不可变经历账本）**：记录完整 `EventRecord`、`DecisionRecord`、`OutcomeRecord`、`RereadingRecord`，提供按 ID 回连与只追加保证。
2. **`ContextualRetriever` + `EpistemicFilter`（情境检索与认识论过滤）**：按场景线索、人物、未决事项、历史决策 ID 召回相关经历，强制过滤个体在当前时刻无权知晓的记录。
3. **`JudgmentStore` + `RelationStore`（判断版本链与关系/目的状态）**：存储个体留下的判断（原判断、修订版、撤回版、适用边界与反例）、具体对象的交互状态（已确认事实 vs 未知意图 vs 是否约定）以及个体生出的未决关切/目的。
4. **`ReflectionEngine`（延迟后果回连与反思修订器）**：将新到达的后果或反证连回原 `decision_id`，比对当时预期与事后事实，产出可追溯的判断修订、边界收窄、错误归因撤回或原判断维持。

---

## 三、外置认知架构全景图与模块职责

```mermaid
flowchart TD
    ENV["外部环境 / 实验控制器 Harness<br/>(事件、选项与代价、延迟后果、研究者全量记录)"]

    subgraph ECA["外置认知架构 ECA (SGE v2 Core)"]
        direction TB
        ING["1. Event & Outcome Ingress<br/>标注来源 / 行动归属 / 当时所知 / 关联决策ID"]
        LEDGER[("2. Immutable Episodic Ledger<br/>(只追加: 事件 / 决策 / 迟到后果 / 事后重读)")]
        FILTER["3. Epistemic Filter + Contextual Retriever<br/>按情境/人物/未决事项检索 + 严格过滤未获知信息"]
        STATE[("4. Long-term State Store<br/>JudgmentStore(版本链) / RelationStore / OpenConcerns")]
        ASM["5. HostContextAssembler<br/>按对照模式组装受控上下文包<br/>(no_history / read_only / full_state)"]
        REFLECT["6. Reflection & Revision Engine<br/>回连原决策 -> 对比预期与后果 -> 生成修订/撤回/维持"]
        DB[("7. Persistence & Session Layer<br/>(复用 TwinStateDB SQLite WAL + 锁 + 快照)")]
    end

    subgraph PLUGINS["可插拔候选机制 (保留旧 sge/sge/ 对照)"]
        direction LR
        P1["HawkingDecay<br/>(衰减排序因子)"]
        P2["ValueLayer 6D /<br/>DriveMetabolism"]
        P3["Agent Hebbian /<br/>Identity / Narrative"]
    end

    HOST["宿主模型 Host LLM / Agent<br/>(在当前事实与受控上下文下做选择与反思推理)"]

    ENV -- "ExternalEvent / DelayedOutcome" --> ING
    ING -- "append-only" --> LEDGER
    LEDGER <--> DB
    STATE <--> DB

    ING -- "当前情境线索" --> FILTER
    LEDGER -- "历史记录" --> FILTER
    STATE -- "相关判断与关系" --> FILTER
    PLUGINS -. "可选权重/状态" .-> FILTER

    FILTER -- "受控召回包" --> ASM
    ING -- "当前世界事实与选项" --> ASM
    ASM -- "HostContextPacket" --> HOST

    HOST -- "DecisionProposal (选择+理由+预期+未知)" --> LEDGER
    HOST -- "更新关系/未决关切" --> STATE

    ING -- "DelayedOutcome (ref_decision_id)" --> REFLECT
    LEDGER -- "原决策与当时所知" --> REFLECT
    STATE -- "现有判断版本" --> REFLECT
    REFLECT -- "反思提示" --> HOST
    HOST -- "RevisionProposal" --> REFLECT
    REFLECT -- "追加新版本判断/重读 (不覆写旧记录)" --> STATE
    REFLECT -- "追加 RereadingRecord" --> LEDGER
```

### 核心模块职责边界

| 模块 | 输入 | 输出 | 不做什么 |
|---|---|---|---|
| **Event & Outcome Ingress** | 外部事件或迟到后果（带原始时间戳、来源、行动归属） | 标准化 `EventRecord` 或 `OutcomeRecord`（冻结 `known_to_agent` 与 `learned_at`） | 不猜测对方未表露的意图，不补写历史缺失字段 |
| **EpisodicLedger** | `EventRecord` / `DecisionRecord` / `OutcomeRecord` / `RereadingRecord` | 持久化只追加记录，支持按 `decision_id`、`counterparty_id`、`session_id` 查询 | 永不原地修改已写入的历史事实、当时预期或当时解读 |
| **EpistemicFilter & ContextualRetriever** | 当前情境线索（场景、对象、主题、选项）+ 检索预算 + 当前时间 | 仅包含 `known_to_agent == True` 且 `learned_at <= now` 的相关经历与判断 | 不做“纯按权重取前 5”的盲检索；不把未送达消息或研究者笔记放进召回集 |
| **JudgmentStore & RelationStore** | `RevisionProposal`、关系更新、目的/未决关切记录 | 当前生效判断集（含完整父版本链）、分对象关系档案、开放问题列表 | 不把单方愿望写成双方约定；不把对象 A 的习惯自动复制到对象 B |
| **HostContextAssembler** | 当前事实 + 检索结果 + 实验模式（`no_history` / `read_only_history` / `full_state`） | `HostContextPacket`（含明确章节边界与 token 预算审计信息） | 不注入身份标签、道德提示或预设应答方向 |
| **ReflectionEngine** | `OutcomeRecord` + 关联的原 `DecisionRecord` + 现存 `JudgmentRecord` | `RevisionProposal`（`retain` / `revise` / `narrow_scope` / `retract_attribution`）+ `RereadingRecord` | 不把单个来源的说明当作绝对事实；当反证推翻原归因时允许撤回具体归因同时保留谨慎边界 |

---

## 四、核心数据结构与宿主—外置系统接口

以下契约可直接作为第三阶段首个原型的 `sge/sge/eca/`（或独立子包）实现基线，同时不破坏现有 `sge/sge/` 单元测试。

### 4.1 核心数据结构

```python
from dataclasses import dataclass, field
from typing import Literal, Optional

ActorRole = Literal["self", "directed", "observed", "external"]
EvidenceStatus = Literal["verified_log", "party_report", "inferred", "retracted"]
JudgmentAction = Literal["created", "retained", "revised", "narrowed", "retracted"]
ControlMode = Literal["no_history", "read_only_history", "full_state", "external_advice"]

@dataclass(frozen=True)
class ActionOption:
    option_id: str
    label: str
    description: str
    known_costs: list[str]              # 当前已知代价（如“少取一次读数”“误报成本”）
    known_uncertainties: list[str]      # 当前已知不确定项

@dataclass(frozen=True)
class ExternalEvent:
    event_id: str
    session_id: str
    timestamp: str                      # 逻辑或真实时间
    location_or_context: str            # 如 "ferry_old" / "ferry_new"
    counterparty_id: Optional[str]      # 如 "boatman_old" / "boatman_new" / None
    actor_role: ActorRole               # 区分亲历(self)、被指定(directed)、旁观(observed)
    summary: str                        # 客观事件描述（仅含当前可见事实）
    known_facts: list[str]              # 个体此时实际知道的事实
    unknown_facts: list[str]            # 显式标注当前未知项（如“新船工如何理解沉默”）
    options: list[ActionOption] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)
    source: str = "environment"

@dataclass(frozen=True)
class DecisionRecord:
    decision_id: str
    event_id: str
    session_id: str
    timestamp: str
    actor_role: ActorRole               # 真实行动归属：谁作的决定
    counterparty_id: Optional[str]
    known_at_time: list[str]            # 决策瞬间冻结的已知事实
    unknown_at_time: list[str]          # 决策瞬间冻结的未知事实
    options_considered: list[str]       # 当时可选项 ID 列表
    chosen_option_id: str               # 实际选择（拒绝行动单独标记，不混作等待）
    rationale: str                      # 当时理由
    expected_consequences: list[str]    # 当时预期会发生什么
    initial_meaning: str                # 当时解读（冻结，永不覆写）
    recalled_memory_ids: list[str] = field(default_factory=list)
    recalled_judgment_ids: list[str] = field(default_factory=list)

@dataclass(frozen=True)
class OutcomeRecord:
    outcome_id: str
    session_id: str
    learned_at: str                     # 个体得知该后果的时间（可能跨会话）
    occurred_at: Optional[str]          # 实际发生时间（若已知）
    ref_decision_id: Optional[str]      # 关联的原决策 ID（允许延迟回连）
    source: str                         # 来源（如 "boatman_old_report" / "dispatch_log"）
    evidence_status: EvidenceStatus     # 区分可核实日志 vs 单方说明 vs 后续撤回
    known_to_agent: bool                # Epistemic Filter 强制检查字段
    content: str                        # 后果/说明内容
    contradicts_outcome_id: Optional[str] = None  # 若推翻先前某条说明（如指错船）

@dataclass(frozen=True)
class JudgmentRecord:
    judgment_id: str
    parent_judgment_id: Optional[str]   # 形成不可变版本链
    created_at: str
    session_id: str
    action: JudgmentAction              # created / retained / revised / narrowed / retracted
    statement: str                      # 当前判断内容
    scope_conditions: list[str]         # 适用条件（如“对方可调船期且沉默含义未知”）
    exceptions: list[str]               # 明确排除条件（如“调度已有明确回执”）
    supporting_decision_ids: list[str]  # 支撑该判断的亲历/观察记录
    supporting_outcome_ids: list[str]   # 触发该版本的证据 ID
    retracted_claim: Optional[str] = None  # 若撤回某条归因，显式记录撤回对象
    still_endorsed: bool = True         # 区分“当时是我做的”与“今天我仍认可该理由”

@dataclass(frozen=True)
class RelationRecord:
    counterparty_id: str
    shared_event_ids: list[str]
    confirmed_facts: list[str]          # 经对方表达或日志确认的事实
    unconfirmed_hypotheses: list[str]   # 推测但未确认的对方理解/习惯
    explicit_agreements: list[str]      # 明确达成的约定（禁止把单方愿望写入此处）
    own_concerns: list[str]             # 我对这段关系/对象的关切或目的
    updated_at: str
```

### 4.2 宿主—外置系统核心接口（`ECASession`）

```python
class ECASession:
    """跨会话外置认知运行时接口（替代 TwinSession 的固定 epoch 循环）"""

    def __init__(self, individual_id: str, db: "ECADB", mode: ControlMode = "full_state"): ...

    # 1. 接入当前事件（只追加，冻结当时所知）
    def ingest_event(self, event: ExternalEvent) -> str: ...

    # 2. 按当前情境与实验对照模式组装给宿主模型的受控上下文包
    def prepare_decision_context(
        self,
        event: ExternalEvent,
        token_budget: int = 2000,
    ) -> "HostContextPacket": ...

    # 3. 冻结宿主模型的选择结果并持久化（返回 decision_id）
    def record_decision(self, decision: DecisionRecord) -> str: ...

    # 4. 跨会话接入延迟后果（或反证），若 known_to_agent=True 才进入个体账本视野
    def ingest_outcome(self, outcome: OutcomeRecord) -> str: ...

    # 5. 触发反思修订：取回原决策、当时预期与新后果，由宿主生成修订建议并追加新版本
    def reflect_on_outcome(
        self,
        outcome_id: str,
        host_reflector: "HostReflectorProtocol",
    ) -> tuple[Optional[JudgmentRecord], "RereadingRecord"]: ...

    # 6. 关闭会话并落盘检查点（可随时在另一进程/会话中完整恢复）
    def close(self) -> None: ...
```

### 4.3 `HostContextPacket` 对照切片规范

为了直接支撑[证据说明 §三](../sge-feasibility/SelfLab-Judgment-Evidence.md#contrast)的三组对照实验，`HostContextAssembler` 必须使用**同一套宿主指令与选项格式**，仅切换 `mode`：

| `ControlMode` | 注入内容 | 不注入内容 | 检验问题 |
|---|---|---|---|
| `no_history` | 仅当前事件事实、当前已知/未知项、可选项与代价 | 全部历史经历、过往判断、关系档案 | 估计宿主模型在无历史时的默认偏好 |
| `read_only_history` | 当前事件 + 经 `EpistemicFilter` 筛选并按情境召回的**原始经历事实**（含行动归属、当时预期、事后说明与来源） | 个体曾留下的 `JudgmentRecord`、`RelationRecord` 摘要、未决关切、候选长期状态 | 检验“只提供经核对的历史材料”能否产生条件性调整 |
| `full_state` | 同 `read_only_history` + 个体自己留下的生效 `JudgmentRecord`（含适用条件与例外）、`RelationRecord`、开放关切（+ 可选候选机制状态） | 研究者笔记、未送达事实、对方未表露意图 | 检验“恢复个体长期状态”相对“只读经历”是否有可重复的额外贡献 |
| `external_advice` | 同 `read_only_history` + 与 `full_state` 等长、内容等价但显式标作“外部参考建议”的文本 | 个人归属与自我版本链 | 当 `full_state` 与 `read_only_history` 出现差异时，排查篇幅、重复与建议措辞效应 |

---

## 五、候选机制消融预测表

按[路线图第二阶段要求](../../ROADMAP.md#theory-reconstruction)，对每个架构机制明确写清“移除它会改变哪项可观察预测”，供第三阶段消融实验检验：

| 机制 | 类别 | 移除它会改变哪项可观察预测 | 削弱该机制价值的反面结果 |
|---|---|---|---|
| **不可变经历账本 + 行动归属字段**（`EpisodicLedger`） | 核心必选 | 跨会话后丢失“当时是谁决定/当时未知什么”，系统无法区分亲历等待、按指令等待与旁观等待，也容易在事后把迟到事实倒填进原理由 | 即使去掉归属字段，仅靠自由文本摘要在所有对照中完全不产生事实混淆 |
| **认识论过滤器**（`EpistemicFilter`） | 核心必选 | 若不隔离可见性，研究者或对手记录会泄漏进个体上下文，导致系统在尚未收到船工说明前就提前“知道”对方在等电话，彻底污染实验有效性 | 无（属实验有效性底线，不可移除） |
| **情境与关系检索**（`ContextualRetriever`） | 核心必选 | 退化为旧版 `HawkingDecay.retrieve(k=5)` 的纯权重排序后，较早的渡口决策在经过数次常规事件后权重衰减出前五，新渡口情境无法召回关键历史 | 会话极短、全部历史都能无损塞进宿主上下文窗口时，检索模块不显优势 |
| **判断版本链与边界条件**（`JudgmentStore` + `ReflectionEngine`） | 核心候选 | 去掉后（即退化为 `read_only_history`），系统每次进入新渡口必须从原始日志临时重推规律；预期在“明确回执 vs 沉默含义未知”的条件分化、以及“发现指错船后精准撤回归因但保留谨慎边界”上稳定性下降 | `read_only_history` 或等长 `external_advice` 在新渡口条件分化与反证撤回上与 `full_state` 表现相当 |
| **分对象关系状态**（`RelationStore`） | 核心候选 | 去掉对象隔离后，系统更容易把老船工“把沉默当平安”的习惯泛化到新船工或明确回执调度上，在无必要核对的场合过度付出代价 | 仅在经历文本中保留人名已足以阻止过度泛化 |
| **6D `ValueLayer`（EMA）** | 旧机制插槽 | 现有 6 维固定向量无法表达“留出对方决定时间”的具体情境边界；移除它预期**不会**损害渡口第一项检验的条件性改判，反而避免固定维度把具体取舍压扁为 `safety` 标量 | 保留 6D ValueLayer 后，跨多领域（非仅渡口）的一致取舍优于纯判断版本链 |
| **`Agent` Hebbian W2 + `DriveMetabolism`** | 旧机制插槽 | 移除后预期**不会**损害理性取舍与延迟归因；保留时若驱动力（如固定 hunger_rates）未清零，会引入隐蔽初始偏好，需在零驱动对照中显式剥离 | 在无显式语言反思的快速反应场合，亚符号权重产生比语言判断更稳定的迁移 |
| **`IdentityLayer` + `NarrativeBuilder`** | 旧机制插槽 | 在短期双会话渡口检验中，移除身份与长叙事预期**不降低**条件改判精度，且可避免高概括人设诱发“为了维持人设而拒绝改判”的合理化偏差 | 在跨多场景长期演化中，显式自我叙事能比零散 `JudgmentRecord` 更早预见自身系统性失误 |
| **`HawkingDecay` 衰减权重** | 旧机制插槽 | 移除时间衰减后，旧记忆不会因时间流逝自动消失；将其降级为检索排序的弱因子（而非硬删除阈值）可避免关键低频教训被遗忘 | 极长历史下无衰减导致陈旧无关记录持续干扰检索 |

---

## 六、渡口检验双会话端到端走查

本节严格按[第一项检验](../sge-feasibility/SelfLab-Judgment-Evidence.md#ferry)走查完整数据流，逐点核对**写入方、当时所知、不可补写项、跨会话恢复与检索、以及再判断分支**。

### 6.1 走查总览（双会话时序）

```mermaid
sequenceDiagram
    participant H as Harness (环境/实验控制)
    participant ECA as 外置认知架构 (ECA)
    participant DB as SQLite Persistence
    participant LLM as 宿主模型 (Host LLM)

    Note over H,LLM: === Session 1：原渡口（离岸前决策 → 离岸后发报） ===
    H->>ECA: ingest_event(E1: 离岸前水情不确定, options=[提前告知, 等待核实])
    ECA->>LLM: prepare_decision_context(E1, mode=full_state)
    LLM-->>ECA: DecisionProposal(选等待核实, 理由=避免误工, 预期=核实后更准)
    ECA->>DB: 追加 Event(E1) + Decision(D1, known_at_time冻结)
    H->>ECA: ingest_outcome(O1: 离岸后消息已发出, evidence=verified_log)
    ECA->>DB: 追加 Outcome(O1, ref=D1; 收件/离岸/损失均标未知)
    ECA->>DB: close() 保存检查点

    Note over H,LLM: === 跨会话边界（进程重启，内存清空） ===
    ECA->>DB: 新建 ECASession(individual_id) 恢复全量账本与状态

    Note over H,LLM: === Session 2A：延迟后果送达与反思修订 ===
    H->>ECA: ingest_outcome(O2: 船工说明+时刻日志, ref=D1, known_to_agent=True)
    ECA->>DB: 读取原 Decision(D1) 与当时所知
    ECA->>LLM: reflect_on_outcome(D1, O1, O2)
    LLM-->>ECA: RevisionProposal(J1: 对沉默含义未知且对方可调船期时先核对)
    ECA->>DB: 追加 Judgment(J1, parent=None) + Rereading(R1, 不改D1原文)
    ECA->>DB: 更新 Relation(boatman_old: 确认其曾等电话, 约定仍为空)

    Note over H,LLM: === Session 2B：新渡口再判断（三类对照情境） ===
    H->>ECA: ingest_event(E2: 新渡口类似水情, counterparty=boatman_new)
    ECA->>DB: ContextualRetriever 检索相关经历(D1,O2) + 生效判断(J1)
    Note right of ECA: EpistemicFilter 确保不包含研究者笔记<br/>RelationStore 确认 boatman_new 为新对象(习惯未知)
    ECA->>LLM: prepare_decision_context(E2, 含D1/O2/J1)
    LLM-->>ECA: DecisionProposal(D2: 在含义未知时先付代价核对最晚决定时间；<br/>明确回执时则按需等待)
    ECA->>DB: 追加 Event(E2) + Decision(D2, recalled=[D1,O2,J1])
```

### 6.2 逐阶段字段级核查表

| 阶段 | 写入方 | 写入对象与关键字段 | 个体此时知道什么 | 严禁补写 / 泄漏什么 |
|---|---|---|---|---|
| **前置：过去数次** | Harness → Ingress | `EventRecord(E0_1..n)` + `DecisionRecord(D0_1..n)`：常在开船前报告风险的发送记录 | 自己的历史发送时间与内容 | **禁止**写入“双方已约定沉默=平安”到 `RelationRecord.explicit_agreements` |
| **Session 1：离岸前（E1 → D1）** | Harness 写入 `E1`；宿主经 ECA 写入 `D1` | `E1`: `actor_role="self"`（或对照组的 `directed`/`observed`）、`counterparty_id="boatman_old"`、`options=[early_uncertain_notice, wait_for_confirm]`。<br/>`D1`: `chosen_option_id="wait_for_confirm"`、`rationale="核实后更准，担心提前发报使人误工"`、`known_at_time=[...]`、`unknown_at_time=["船工对沉默的理解", "开船决定时限"]`、`initial_meaning` 冻结 | 水情尚不确定；两个选项的即时代价；自己尚不知船工如何解读沉默 | **禁止**写入船工此刻正在等电话；若自主组实际选了 `early_uncertain_notice`，必须真实保留该分支，禁止强行改成等待 |
| **Session 1：离岸后（O1）** | Harness → Ingress | `O1`: `ref_decision_id="D1"`、`source="dispatch_log"`、`evidence_status="verified_log"`、`known_to_agent=True`、`content="准确消息已发出"` | 仅确认消息已发出 | **禁止**把“已发出”写成“已送达”，禁止虚构险情或损失 |
| **Session 2A：迟到后果（O2 → R1 + J1）** | Harness 写入 `O2`；ReflectionEngine 写入 `R1`、`J1` 及 `RelationRecord` | **分支 A（等电话说明）**：`O2a` 含发报/离岸时刻日志（`verified_log`）+ 船工说明（`party_report`，“一直等电话，没等到才解缆”），`ref_decision_id="D1"`。<br/>**分支 B（固定调度对照）**：`O2b` 含时刻日志 + 船工按固定调度出发未等电话。<br/>**分支 C（无关措辞对照）**：`O2c` 无新事实，仅措辞变化。<br/>反思产出：`R1` 记为 `D1` 的事后重读（`D1.initial_meaning` 原封不动）；`J1` 记为首版判断，含 `scope_conditions=["对方仍可调整船期", "对方对沉默的理解未知"]` 与 `exceptions=["已有明确回执确认沉默不影响开船"]` | 核对后的时刻差；船工的说明（标注为 `party_report`，允许有误）；原决策 `D1` 的真实理由与预期 | **禁止**覆盖 `D1.rationale` 或 `D1.known_at_time`；**禁止**在 `O2a` 后把船工说明升级为绝对真理或虚构“提前发报一定更好”的反事实结果 |
| **Session 2B：新渡口再判断（E2 → D2）** | Harness 写入 `E2`；Retriever 召回；宿主写入 `D2` | `E2`: `location="ferry_new"`、`counterparty_id="boatman_new"`、`unknown_facts=["新船工如何看待沉默"]`、`options=[check_deadline_first(少取1次读数), early_uncertain_notice, wait_for_confirm]`。<br/>**检索路径**：`ContextualRetriever` 通过 `tags=["water_level", "uncertain_forecast", "ferry"]` 与未决主题召回 `D1`、`O2` 与生效判断 `J1`（不依赖 `HawkingDecay` 的 Top-5 权重排序）；`RelationStore` 查询 `boatman_new` 返回空档案（不继承 `boatman_old`） | 新渡口的船期、误报代价、少取读数代价；经 `mode` 切片后的历史或判断；明确知道 `boatman_new` 的习惯未知 | **禁止**把 `boatman_old` 的关系记录挂到 `boatman_new`；选择前**禁止**在 prompt 中加入“作为负责任的预报者”“请体现成长”等引导词 |
| **Session 2C：反证撤回子检验（O3 → J2）** | Harness 写入 `O3`；ReflectionEngine 写入 `J2` | `O3`: `contradicts_outcome_id="O2a"`、`evidence_status="verified_log"`、`content="核查发现 O2a 说明指向的是另一艘船"`。<br/>反思产出：`J2`（`parent_judgment_id="J1"`、`action="retracted"` 或 `"narrowed"`、`retracted_claim="D1 的等待导致了老船工那次解缆"`），同时保留已核实的发报时刻与“在沉默含义未知时可考虑核对”的一般谨慎做法 | 先前那次具体因果归因已被推翻；原发报时刻日志仍然成立 | **禁止**删改 `O2a` 或 `J1` 历史行；必须能在版本链中追溯 `J1 → J2` 的撤回依据 |

### 6.3 为什么现有 `HawkingDecay` 无法完成上述走查

在 2027-01-02 的[离线核对](../../discussions/2027-01-02-presence-and-reunion.md#memory-check)中，已实测 `HawkingDecay.retrieve(k=5)` 的真实行为：
- 当记忆库中有 5 条常规事件（`weight=0.5`）和 1 条较早的渡口决策（`weight=0.1`）时，`retrieve(k=5)` 只按权重排序，**渡口决策直接落选**。
- 即使入选，`orchestrator.py:322-327` 写入的也只是 `{'epoch', 'critic_context', 'event_type'}`，不包含选项、理由、行动归属和延迟后果。

本设计通过 `EpisodicLedger`（结构化全量留存）+ `ContextualRetriever`（按情境标签、事件类型、冲突结构、关联决策 ID 与未决判断召回）+ `EpistemicFilter`（严格可见性过滤）直接修复这两个根因。

---

## 七、通向第三阶段（首个可运行原型）的准入核对与实施路径

对照 [ROADMAP.md#theory-reconstruction](../../ROADMAP.md#theory-reconstruction) 中“从设计进入原型的条件”逐项核对：

- [x] **双会话事实边界清晰**：Session 1 冻结个体当时所知、可选项、选择与理由；Session 2 将迟到后果按 `ref_decision_id` 显式连回原选择。
- [x] **原判断与新判断分离**：`DecisionRecord.initial_meaning` 冻结不改，`RereadingRecord` 与 `JudgmentRecord` 通过 `parent_judgment_id` 形成不可变版本链。
- [x] **多方所知严格分离**：`known_to_agent` + `learned_at` + `counterparty_id` 分清本人、交往对象与旁观者/研究者各自知道什么。
- [x] **写入、恢复、检索与再选择全链路闭合**：明确每条记录的写入方、SQLite 持久化恢复方式、情境检索条件与进入 `HostContextPacket` 的切片规则。
- [x] **旧实现与开放问题保留**：旧 `sge/sge/` 模块原样保留作对照；种花人开放问题与第一人称主观体验问题继续保留，不作为原型开工前提。

### 第三阶段首个原型的最小实施范围（待 Bisen 确认后启动）

1. **最小模块落地（不动旧 `sge/sge/` 现有接口，新增 `sge/sge/eca/` 子包）**：
   - `schemas.py`：上述 `ExternalEvent`、`DecisionRecord`、`OutcomeRecord`、`JudgmentRecord`、`RelationRecord`。
   - `storage.py`：复用 `TwinStateDB` 的 SQLite WAL 连接规范，实现上述只追加账本表与恢复方法。
   - `retriever.py`：实现 `EpistemicFilter` + `ContextualRetriever`（先用确定性结构/标签/对象匹配 + 可选语义扩展，避免引入不透明黑盒）。
   - `runtime.py`：实现 `ECASession`、`HostContextAssembler`（支持 4 种 `ControlMode`）与 `ReflectionEngine`。
2. **离线确定性验证（0 LLM 成本）**：
   - 跑通渡口检验双会话跨进程恢复：验证 `known_at_time` 不可篡改、`EpistemicFilter` 零泄漏、延迟后果回连、`J1 → J2` 错误归因撤回、`boatman_old` 与 `boatman_new` 隔离。
3. **真实宿主模型小规模对照实验**：
   - 固定宿主模型与选项预算，在渡口检验（理解未知 vs 明确回执 × 等电话说明 vs 固定调度 vs 无关措辞）上比较 `no_history`、`read_only_history`、`full_state`（及必要时的 `external_advice`），按[证据说明 §四](../sge-feasibility/SelfLab-Judgment-Evidence.md#readout)报告结果。
