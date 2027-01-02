# SelfLab 讨论接续

2027-01-02 · Bisen 与 Antigravity · **第三阶段 ECA 最小可运行原型（`sge/sge/eca/`）已落地并通过离线渡口双会话验证**。下一步接入真实宿主模型，运行渡口检验的三组对照实验（`no_history` / `read_only_history` / `full_state`）。

## 1. 当前总目标与验收标准

Phase 3 内重构人工自我的外置认知架构。最小原型 `sge/sge/eca/` 已通过离线渡口双会话全部 7 项工程与认识论隔离验证；下一项验收是在固定真实宿主模型下运行渡口检验，按[证据说明 §三-四](./research/sge-feasibility/SelfLab-Judgment-Evidence.md#contrast)比较无历史、只读经历与恢复长期状态的条件性再判断差异。

## 2. 已完成改动清单

**接续必读**　[外置认知架构设计 v0.1](./research/sge-core/SGE-External-Cognitive-Architecture-v0.1.md)、[渡口离线测试套件](./sge/tests/unit/test_eca_ferry.py)、[证据说明 v0.3](./research/sge-feasibility/SelfLab-Judgment-Evidence.md)、[路线图重构进度](./ROADMAP.md#theory-reconstruction)。

- 新增 `sge/sge/eca/` 子包（物理隔离于旧 `sge/sge/` v1 实现）：
  - [sge/sge/eca/schemas.py](./sge/sge/eca/schemas.py)：不可变数据类（`ExternalEvent`、`DecisionRecord`、`OutcomeRecord`、`RereadingRecord`、`JudgmentRecord`、`RelationRecord`、`HostContextPacket` 等）。
  - [sge/sge/eca/storage.py](./sge/sge/eca/storage.py)：`ECADB`（SQLite WAL 7 张表、只追加保护、判断版本链活跃叶子查询）。
  - [sge/sge/eca/retriever.py](./sge/sge/eca/retriever.py)：`EpistemicFilter`（屏蔽 `known_to_agent=False` 与未来时间戳）+ `ContextualRetriever`（情境线索 + 因果回连检索）。
  - [sge/sge/eca/runtime.py](./sge/sge/eca/runtime.py)：`ECASession` 显式接口、`HostContextAssembler` 4 种对照切片与 `LLMHostDecider`。
  - [sge/sge/eca/__init__.py](./sge/sge/eca/__init__.py)：统一导出 API。
- 新增 [sge/tests/unit/test_eca_ferry.py](./sge/tests/unit/test_eca_ferry.py)：覆盖跨会话持久化恢复、不可变账本、认识论零泄漏、三分支延迟后果与指错船撤回、新旧船工隔离、情境检索修复 HawkingDecay 盲区、4 种对照切片及会话锁。
- 同步 [ROADMAP.md](./ROADMAP.md)、[CHANGELOG.md](./CHANGELOG.md)（`1.74.0`）与本文件。
- 已完成轻量归档（`e799fa3`）：`student_digital_twin/` 与 `research/phase3/` 已迁入 [archive/2026-08-k12-runtime/](./archive/2026-08-k12-runtime/)；两份 12-31 未跟踪草稿保持原样。

## 3. 已运行验证与真实结果

- `cd sge && PYTHONPATH=. python3 -m pytest tests/unit/test_eca_ferry.py -v`：**7 passed in 0.06s**。
- `cd sge && PYTHONPATH=. python3 -m pytest tests/unit/ -q`：**452 passed, 6 skipped in 1.19s**（原有 v1 单测 0 回归）。
- 尚未执行真实宿主 LLM 渡口对照实验（需联网调用 LLM API 并锁定随机种子、重复次数与判读记录脚本）。

## 4. 未完成事项与下一步第一条指令

1. **编写真实宿主模型渡口对照实验脚本**（存放于 `experiments/scripts/eca_ferry_contrast.py`，复用 `sge.eca` + `sge.llm_client.make_llm_client()` + `LLMReflector`），先以 dry-run/stub 验证脚本端到端输出结构化 JSONL 与汇总表。
2. **运行首轮真实宿主模型小规模对照实验**：固定宿主模型与预算，比较 `no_history`、`read_only_history`、`full_state`（以及出现差异时补跑 `external_advice`）在“理解未知 vs 明确回执”与“等电话说明 vs 固定调度 vs 无关措辞”上的核对比例差与指错船撤回表现。
3. **沉淀实验报告**：按[证据说明 §四](./research/sge-feasibility/SelfLab-Judgment-Evidence.md#readout)如实记录结果与反面证据（不得把未发现差异写成已证实等效），决定后续是否纳入旧 `ValueLayer`/Hebbian/Narrative 作消融对比。

## 5. 关键约束与已排雷结论

- 严禁覆写历史记录：`DecisionRecord` 冻结字段不可修改；反思只追加 `RereadingRecord` 与 `JudgmentRecord` 版本链。
- 严禁研究者视角泄漏：`EpistemicFilter` 强制要求 `known_to_agent == True` 且 `learned_at <= current_time`；选择前 prompt 不得加入身份标签、道德评价或方向暗示。
- 保留旧 `sge/sge/` v1 实现作对照，不破坏其 445+ 既有单测；保留两份 12-31 未跟踪草稿原样。
- 本机沙箱下跑 `pytest` 可直接用 `python3 -m pytest`（3.10.14 / pytest 8.3.5）；`git commit` 与 `git push` 需在沙箱外执行。
