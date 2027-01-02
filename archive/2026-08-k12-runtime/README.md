# 归档：2026-08 K12 学生数字孪生与旧 Phase 3 规划

**归档日期**：2027-01-02
**归档原因**：按 2026-12-31 研究主线调整与 2027-01-02 全面重构决策，K12 学生数字孪生（`student_digital_twin`）和教学 AI 教练已退出 SelfLab 主线。SelfLab 当前主线聚焦“人工自我”的外置认知架构（ECA / SGE v2）与渡口检验，详见 [ROADMAP.md](../../ROADMAP.md#theory-reconstruction) 与 [SGE-External-Cognitive-Architecture-v0.1.md](../../research/sge-core/SGE-External-Cognitive-Architecture-v0.1.md)。

## 归档内容与原路径映射

| 当前归档路径 | 原仓库路径 | 内容说明 |
|---|---|---|
| `archive/2026-08-k12-runtime/student_digital_twin/` | `student_digital_twin/` | 2026-08 完成的 K12 学生数字孪生 Runtime 调用演示（Alice 200 epoch demo、SubjectMasteryState schema 与单元测试） |
| `archive/2026-08-k12-runtime/research-phase3/` | `research/phase3/` | 2026-06 ~ 2026-08 期间围绕学生数字孪生、教学 AI 教练与 Phase 3.1–3.3 编写的旧规划文档（含 persistence / session / context-injection 原始工程设计） |

## 保留与使用边界

- 本目录内容**仅作历史档案保留**，不再作为 SelfLab 主线规划或验收依据。
- 历史讨论记录（`discussions/2026-08-*.md`）和 `CHANGELOG.md` 中的旧相对路径对应上述“原仓库路径”。
- `sge/sge/` v1 包中的持久化（`persistence.py`）与会话（`session.py`）代码仍保留在主仓库作对照与复用基线。
