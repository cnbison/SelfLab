# SelfLab 讨论接续

2027-01-02 · Bisen 与 Antigravity · **渡口对照实验脚本与 `LLMReflector` 已就绪并通过离线 dry-run；真实宿主 LLM 试跑受外部 MiniMax API 配额上限阻塞**。配额恢复或切换 provider 后，一条命令即可跑出首份真实宿主对照报告。

## 1. 当前总目标与验收标准

Phase 3 内重构人工自我的外置认知架构。最小原型 `sge/sge/eca/` 与对照实验脚本 `experiments/scripts/eca_ferry_contrast.py` 已全部离线验通；下一项验收为配额恢复后运行真实宿主模型渡口对照实验，按[证据说明 §三-四](./research/sge-feasibility/SelfLab-Judgment-Evidence.md#contrast)产出实测报告。

## 2. 已完成改动清单

**接续必读**　[外置认知架构设计 v0.1](./research/sge-core/SGE-External-Cognitive-Architecture-v0.1.md)、[渡口对照实验脚本](./experiments/scripts/eca_ferry_contrast.py)、[渡口离线测试套件](./sge/tests/unit/test_eca_ferry.py)、[证据说明 v0.3](./research/sge-feasibility/SelfLab-Judgment-Evidence.md)。

- 新增 `sge/sge/eca/` 子包（`schemas.py`、`storage.py`、`retriever.py`、`runtime.py`、`__init__.py`），含 `ECASession`、`ECADB`、`EpistemicFilter`、`ContextualRetriever`、`HostContextAssembler`、`LLMHostDecider` 与 `LLMReflector`。
- 新增 [experiments/scripts/eca_ferry_contrast.py](./experiments/scripts/eca_ferry_contrast.py)：支持 `--mode stub|real`、`--provider minimax|moonshot`、`--trials N`、`--report-out`，覆盖 3 延迟后果分支 × 2 新渡口子情境 × 4 对照切片（`no_history` / `read_only_history` / `full_state` / `external_advice`）+ 指错船反证撤回子检验 + 认识论零泄漏硬断言。
- 新增 [sge/tests/unit/test_eca_ferry.py](./sge/tests/unit/test_eca_ferry.py)（8 项单测，含 `LLMHostDecider` 与 `LLMReflector` 解析测试）。
- 同步 [ROADMAP.md](./ROADMAP.md)、[CHANGELOG.md](./CHANGELOG.md)（`1.74.1`）与本文件。

## 3. 已运行验证与真实结果

- `cd sge && PYTHONPATH=. python3 -m pytest tests/unit/test_eca_ferry.py -v`：**8 passed in 0.06s**。
- `cd sge && PYTHONPATH=. python3 -m pytest tests/unit/ -q`：**452 passed, 6 skipped**（原有 v1 单测 0 回归）。
- `PYTHONPATH=sge python3 experiments/scripts/eca_ferry_contrast.py --mode stub --trials 2`：**0.04s 跑通**，成功输出 JSONL 与完整 Markdown 汇总表（`full_state` 在 `unknown_silence` 呈现 `+100%` 差值、`explicit_ack` 呈现 `+0%`，指错船撤回 `2/2`，全程认识论零泄漏）。
- `PYTHONPATH=sge ./venv/bin/python experiments/scripts/eca_ferry_contrast.py --mode real --provider minimax --trials 2`：**外部 API 配额阻塞**——LiteLLM 收到原样报错：`APIError: OpenAIException - 当前已达到 Token Plan 用量上限。为避免调用中断，请升级`。已主动终止重试任务，未产生空报告文件。

## 4. 未完成事项与下一步第一条指令

1. **恢复或切换 LLM 配额**：在 `.env` 更新可用的 `MINIMAX_API_KEY`（或配置 `MOONSHOT_API_KEY` 并使用 `--provider moonshot`）。
2. **运行真实宿主模型渡口对照实验**：
   ```bash
   PYTHONPATH=sge ./venv/bin/python experiments/scripts/eca_ferry_contrast.py --mode real --provider minimax --trials 3 --report-out experiments/ECA_FERRY_CONTRAST_PILOT_REPORT.md
   ```
3. **判读并沉淀报告**：按[证据说明 §四](./research/sge-feasibility/SelfLab-Judgment-Evidence.md#readout)核对条件性核对比例差、Session 1 初始选择分布与指错船撤回率，如实报告发现与反面证据，再决定是否做旧 `ValueLayer`/Hebbian/Narrative 消融对照。

## 5. 关键约束与已排雷结论

- 严禁覆写历史记录、严禁研究者视角泄漏、严禁把未发现差异写成已证实等效。
- 本机环境：`litellm` 与 `python-dotenv` 安装在 `./venv/bin/python` 中；离线单测可直接用系统 `python3 -m pytest` 运行。
- 两份 12-31 未跟踪草稿（`discussions/2026-12-31-project-review.md`、`discussions/2026-12-31-selflab-direction.md`）保持原样未提交。
