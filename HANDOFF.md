# SelfLab 讨论接续

2027-01-02 · Bisen 与 Antigravity · **第二阶段外置认知架构设计 v0.1 已交付，待评审后启动第三阶段最小原型**。Bisen 指示继续执行后，已完成 `sge/sge/` 14 模块代码审计，交付架构图、模块复用/缺口清单、宿主接口契约、候选机制消融预测与渡口检验双会话走查。尚未修改 `sge/sge/` 现有运行代码。

## 1. 当前总目标与验收标准

Phase 3 内重构人工自我的外置认知架构。第二阶段设计已满足[路线图准入条件](./ROADMAP.md#theory-reconstruction)；下一项验收为实施 `sge/sge/eca/` 最小可运行原型，离线跑通渡口检验双会话跨进程恢复与认识论隔离，再在真实宿主模型上比较无历史、只读经历与恢复长期状态的条件性再判断。

## 2. 已完成改动清单

**接续必读**　[外置认知架构设计 v0.1](./research/sge-core/SGE-External-Cognitive-Architecture-v0.1.md)、[本轮会话记录](./discussions/2027-01-02-external-cognitive-architecture.md)、[路线图重构进度](./ROADMAP.md#theory-reconstruction)、[研究纲领 v0.3](./research/sge-core/Artificial-Self-Research-v0.3.md)、[证据说明 v0.3](./research/sge-feasibility/SelfLab-Judgment-Evidence.md)。

- 新增 [research/sge-core/SGE-External-Cognitive-Architecture-v0.1.md](./research/sge-core/SGE-External-Cognitive-Architecture-v0.1.md)：
  - 完整审计 `sge/sge/` 14 个模块（7,391 行），给出复用 / 修改 / 保留对照 / 缺失项清单（核心缺失：`EpisodicLedger`、`ContextualRetriever+EpistemicFilter`、`JudgmentStore+RelationStore`、`ReflectionEngine`）。
  - 给出 Mermaid 架构全景图、核心 Python 数据结构（`ExternalEvent`、`DecisionRecord`、`OutcomeRecord`、`JudgmentRecord`、`RelationRecord`）、`ECASession` 宿主接口及 4 种受控对照切片（`no_history` / `read_only_history` / `full_state` / `external_advice`）。
  - 给出候选机制消融预测表，对新旧每个机制写明“移除它会改变哪项可观察预测”。
  - 给出[渡口检验](./research/sge-feasibility/SelfLab-Judgment-Evidence.md#ferry)双会话字段级端到端走查（含延迟后果三分支、新旧船工隔离、指错船反证撤回）。
- 新增 [discussions/2027-01-02-external-cognitive-architecture.md](./discussions/2027-01-02-external-cognitive-architecture.md)。
- 同步更新 [ROADMAP.md](./ROADMAP.md#theory-reconstruction)、[ARCH.md](./ARCH.md)、[SGE-Status-Map.md](./SGE-Status-Map.md)、[CHANGELOG.md](./CHANGELOG.md)（升至 `1.73.1`）。
- 完成轻量归档：已通过 `git mv` 将退出主线的 `student_digital_twin/` 与 `research/phase3/` 移入 [archive/2026-08-k12-runtime/](./archive/2026-08-k12-runtime/) 并附 [README.md](./archive/2026-08-k12-runtime/README.md)，同步更新 [README.md](./README.md)、[CLAUDE.md](./CLAUDE.md) 与 [sge/README.md](./sge/README.md) 中的活跃链接。
- 保留第一阶段全部理论文档（[洞察 53-66](./SGE-Key-Insights.md)、[2027-01-01](./discussions/2027-01-01-theory-reconstruction.md) 与 [2027-01-02](./discussions/2027-01-02-presence-and-reunion.md) 讨论记录）、两份 12-31 未跟踪草稿及现有 `sge/sge/` 实现不变。

## 3. 已运行验证与真实结果

- 已完整读取并核对 `sge/sge/` 下 `session.py`、`orchestrator.py`、`event.py`、`experience.py`、`baseline.py`、`persistence.py`、`context_injection.py`、`critic.py`、`actor.py`、`identity.py`、`narrative.py`、`__init__.py` 的真实代码实现（类、方法、快照字段与检索逻辑），未依赖过时文档假设。
- 通过 `/Library/Developer/CommandLineTools/usr/bin/git` 核对工作区状态，保留两份 12 月 31 日未跟踪文件原样，仅提交本轮 7 份设计及同步文档。
- 尚未编写或运行 `sge/sge/eca/` 原型代码，尚未执行行为实验。

## 4. 未完成事项与下一步第一条指令

1. **待 Bisen 审阅**：确认 [外置认知架构设计 v0.1](./research/sge-core/SGE-External-Cognitive-Architecture-v0.1.md) 中的模块边界、数据结构和对照切片是否需要调整。
2. **启动第三阶段最小原型（确认后立刻执行）**：在不修改旧 `sge/sge/` 接口的前提下新增 `sge/sge/eca/`（`schemas.py`、`storage.py`、`retriever.py`、`runtime.py`），并编写离线单元测试验证渡口双会话跨进程恢复、认识论零泄漏、延迟后果回连、错误归因撤回与新旧船工隔离。
3. **运行首组真实宿主模型对照实验**：按[证据说明 §三-四](./research/sge-feasibility/SelfLab-Judgment-Evidence.md#contrast)比较 `no_history`、`read_only_history` 与 `full_state`。

## 5. 关键约束与已排雷结论

- 严禁覆写历史记录：`DecisionRecord` 的 `known_at_time`、`rationale`、`initial_meaning` 只追加不修改；事后重读与改判走 `RereadingRecord` 与 `JudgmentRecord` 版本链。
- 严禁研究者视角泄漏：所有召回必须经 `EpistemicFilter` 校验 `known_to_agent == True` 且 `learned_at <= now`；`RelationRecord` 严禁把单方愿望写成约定，严禁将老船工习惯自动泛化给新船工。
- 保留旧实现作对照：现有 `sge/sge/` 的 `ValueLayer`、`DriveMetabolism`、`Agent`、`HawkingDecay`、`IdentityLayer`、`NarrativeBuilder` 不删除、不破坏其现有单测。
- 保留种花人开放问题与第一人称主观体验问题，不作为原型开工前提；学生演示与 A→B 不决定主线。
- 同步 git 时注意本机沙箱下 `git` 需要 `xcode_select_link` 访问权限（或由用户在本地终端 / 授权后执行 `git add / commit / push`）。
