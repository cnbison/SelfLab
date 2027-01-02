# 外置认知架构设计 v0.1（全面重构第二阶段）

2027-01-02 · Bisen 与 Antigravity · 接续[暂停讨论与下一项工作](./2027-01-02-presence-and-reunion.md#pause)

## 会话背景

Bisen 指示继续执行[交接文件](../HANDOFF.md)中的下一步任务，正式进入 Phase 3 全面重构第二阶段（外置认知架构设计），不再延续渡口故事的纯理论追问。

## 核心结论

1. **现有 `sge/sge/` 14 个模块（7,391 行）真实审计结论**：
   - **可直接复用或扩展**：`persistence.py`（`TwinStateDB` SQLite WAL + checkpoint + schema migration 基础设施）、`session.py`（会话锁与生命周期骨架）、`llm_client.py`（统一 LLM 客户端）。
   - **结构性缺口（4 个必须新增的核心模块）**：
     1. `EpisodicLedger`（不可变只追加经历账本，冻结当时所知、可选项、行动归属与当时解读）；
     2. `ContextualRetriever` + `EpistemicFilter`（按情境/对象/未决事项召回，替代 `HawkingDecay.retrieve(k=5)` 的纯权重排序，并强制过滤个体当时无权知晓的记录）；
     3. `JudgmentStore` + `RelationStore`（判断不可变版本链与适用边界条件、分对象隔离的关系状态，避免把单方愿望写成约定或把旧船工习惯泛化给新船工）；
     4. `ReflectionEngine`（跨会话延迟后果回连原决策、比对当时预期与事后事实、支持改判/收窄边界/撤回错误归因而不覆写旧记录）。
   - **保留旧实现作可插拔对照**：`ValueLayer`（6D EMA）、`DriveMetabolism`、`Agent`（Hebbian W2）、`HawkingDecay`、`MemoryCrystallizer`、`IdentityLayer`、`NarrativeBuilder`、`metrics.py` 全部保留，逐项写明消融预测。
2. **宿主—外置系统接口与对照切片**：
   - 定义 `ECASession` 显式接口（`ingest_event` / `prepare_decision_context` / `record_decision` / `ingest_outcome` / `reflect_on_outcome` / `close`）和 `HostContextPacket` 4 种对照切片（`no_history` / `read_only_history` / `full_state` / `external_advice`）。
3. **渡口检验双会话端到端走查通过**：
   - 完整走查 Session 1（离岸前决策冻结 → 离岸后发报）→ 跨会话重启恢复 → Session 2A（迟到后果三分支回连与反思）→ Session 2B（新渡口再判断与新旧船工隔离）→ Session 2C（指错船反证撤回）。已满足[路线图](../ROADMAP.md#theory-reconstruction)规定的进入第三阶段原型的设计准入条件。

## 产出与同步文件

- 新增架构设计：[research/sge-core/SGE-External-Cognitive-Architecture-v0.1.md](../research/sge-core/SGE-External-Cognitive-Architecture-v0.1.md)
- 新增会话记录：[discussions/2027-01-02-external-cognitive-architecture.md](./2027-01-02-external-cognitive-architecture.md)
- 同步项目文档：[ROADMAP.md](../ROADMAP.md#theory-reconstruction)、[ARCH.md](../ARCH.md)、[SGE-Status-Map.md](../SGE-Status-Map.md)、[CHANGELOG.md](../CHANGELOG.md)、[HANDOFF.md](../HANDOFF.md)
- 未修改 `sge/sge/` 现有运行代码与历史实验数据。

## 下一步待确认

待 Bisen 审阅 [SGE-External-Cognitive-Architecture-v0.1.md](../research/sge-core/SGE-External-Cognitive-Architecture-v0.1.md) 后，若无结构性异议，即可启动第三阶段首个最小可运行原型（新增 `sge/sge/eca/` 子包 + 离线双会话渡口恢复验证 + 真实宿主模型对照实验）。
