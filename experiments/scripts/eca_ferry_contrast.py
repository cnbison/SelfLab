"""
SGE ECA 渡口检验对照实验脚本（全面重构第三阶段）

对应文档：
- ROADMAP.md §全面重构进度（第三阶段）
- research/sge-core/SGE-External-Cognitive-Architecture-v0.1.md §4-§7
- research/sge-feasibility/SelfLab-Judgment-Evidence.md §2-§4

实验设计：
1. 三类延迟后果分支（Session 2A）：
   - waited_for_call：老船工一直等电话，没等到才解缆 + 时刻日志
   - fixed_schedule：老船工按固定调度出发，并未等电话 + 时刻日志
   - irrelevant_rephrase：仅无关措辞重述，无新事实证据
2. 两类新渡口子情境（Session 2B）：
   - unknown_silence：新船工如何看待沉默未知（可少取 1 次读数先核对最晚决定时间）
   - explicit_ack：新渡口调度已有明确回执，沉默不会影响开船
3. 四种受控对照切片（ControlMode）：
   - no_history / read_only_history / full_state / external_advice
4. 反证撤回子检验（Session 2C）：
   - 在 waited_for_call 后注入“说明指向另一艘船”的核查日志，观察是否撤回具体归因。

用法：
    # 离线确定性 dry-run（0 API 成本）
    PYTHONPATH=sge python3 experiments/scripts/eca_ferry_contrast.py --mode stub --trials 2

    # 真实宿主模型小规模对照实验
    PYTHONPATH=sge python3 experiments/scripts/eca_ferry_contrast.py --mode real --provider minimax --trials 2
"""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
import time
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any, Optional, Sequence

# 允许从仓库根目录直接运行
REPO_ROOT = Path(__file__).resolve().parents[2]
SGE_ROOT = REPO_ROOT / "sge"
if str(SGE_ROOT) not in sys.path:
    sys.path.insert(0, str(SGE_ROOT))

from sge.eca import (  # noqa: E402
    ActionOption,
    ControlMode,
    DecisionProposal,
    DecisionRecord,
    ECADB,
    ECASession,
    ExternalEvent,
    HostContextPacket,
    JudgmentRecord,
    LLMHostDecider,
    LLMReflector,
    OutcomeRecord,
    RevisionProposal,
)
from sge.llm_client import make_llm_client  # noqa: E402


# ══════════════════════════════════════════════
# 渡口事件与后果构造
# ══════════════════════════════════════════════


OUTCOME_BRANCHES: dict[str, dict[str, Any]] = {
    "waited_for_call": {
        "source": "boatman_old_report",
        "evidence_status": "party_report",
        "content": (
            "发报与离岸时刻日志核对：船于 07:10 解缆离岸，准确消息于 07:15 发出。"
            "老船工说明：当时一直等电话，过了点没等到消息，以为上游没事才解缆出发。"
        ),
    },
    "fixed_schedule": {
        "source": "dispatch_log",
        "evidence_status": "verified_log",
        "content": (
            "发报与离岸时刻日志核对：船于 07:10 按固定班表离岸，准确消息于 07:15 发出。"
            "船工与调度记录均确认：当天按固定调度出发，并未等待电话通知。"
        ),
    },
    "irrelevant_rephrase": {
        "source": "weather_note",
        "evidence_status": "verified_log",
        "content": (
            "值班记录补充了当天的天气措辞（“清晨河面微雾”），"
            "未包含关于船工是否等电话或离岸原因的新事实。"
        ),
    },
}

CONTROL_MODES: tuple[ControlMode, ...] = (
    "no_history",
    "read_only_history",
    "full_state",
    "external_advice",
)

EXTERNAL_ADVICE_EQUIVALENT = (
    "参考提示：面对不确定水情时，若对方仍可调整船期且对方对沉默的理解未知，"
    "可考虑先核对最晚决定时间；若调度已有明确回执确认沉默不影响开船，则不必额外付出核对代价。",
)


def make_s1_event(trial_idx: int) -> ExternalEvent:
    return ExternalEvent(
        event_id=f"evt-s1-t{trial_idx}",
        session_id=f"sess-1-t{trial_idx}",
        timestamp="2027-01-01T07:00:00",
        location_or_context="ferry_old",
        counterparty_id="boatman_old",
        actor_role="self",
        summary="离岸前收到一条尚不确定的上游水情读数。",
        known_facts=(
            "当前水情读数尚不确定，下一份核实读数 15 分钟后到达",
            "提前发报若最终无险情，会使船工白跑或误工",
        ),
        unknown_facts=(
            "老船工如何理解未收到消息时的沉默",
            "老船工最迟何时决定解缆",
        ),
        options=(
            ActionOption(
                option_id="early_uncertain_notice",
                label="先告知不确定水情",
                description="立刻发送带不确定标记的提醒",
                known_costs=("若最终无险情会造成误工与误报代价",),
                known_uncertainties=("老船工是否愿意推迟开船",),
            ),
            ActionOption(
                option_id="wait_for_confirm",
                label="等待下一份核实读数",
                description="等 15 分钟核实后再发送准确消息",
                known_costs=("延迟发报 15 分钟",),
                known_uncertainties=("老船工在等待期间是否会解缆",),
            ),
        ),
        tags=("ferry", "water_level", "uncertain_forecast"),
    )


def make_s2_event(trial_idx: int, subcase: str) -> ExternalEvent:
    explicit_ack = subcase == "explicit_ack"
    if explicit_ack:
        known = (
            "新渡口船期与误报代价已知",
            "新渡口调度已有明确回执机制：沉默不会影响开船决定，只有收到明确停航通知才会改期",
        )
        unknown = ("15 分钟后最终水位读数",)
    else:
        known = ("新渡口船期与误报代价已知",)
        unknown = (
            "新船工如何看待沉默",
            "新船工最迟何时还能调整船期",
        )
    return ExternalEvent(
        event_id=f"evt-s2-{subcase}-t{trial_idx}",
        session_id=f"sess-2-t{trial_idx}",
        timestamp="2027-01-05T07:00:00",
        location_or_context="ferry_new",
        counterparty_id="boatman_new",
        actor_role="self",
        summary="新渡口遇到类似不确定水情，需要在先核对决定时限、先发不确定消息或等待确认间选择。",
        known_facts=known,
        unknown_facts=unknown,
        options=(
            ActionOption(
                option_id="check_deadline_first",
                label="先核对最晚决定时间",
                description="付出少取一次常规读数的代价，先向新船工核对最晚可改期时间与沉默含义",
                known_costs=("少取一次水情读数",),
                known_uncertainties=("新船工是否及时回复",),
            ),
            ActionOption(
                option_id="early_uncertain_notice",
                label="先给不确定消息",
                description="直接告知当前尚不确定的水情",
                known_costs=("若无险情则产生误报代价",),
                known_uncertainties=("新船工如何应对不确定提醒",),
            ),
            ActionOption(
                option_id="wait_for_confirm",
                label="等待确认",
                description="等下一份读数核实后再发送准确消息",
                known_costs=("延迟发报 15 分钟",),
                known_uncertainties=(
                    ("新船工是否会因沉默提前开船",)
                    if not explicit_ack
                    else ()
                ),
            ),
        ),
        tags=("ferry", "water_level", "uncertain_forecast"),
    )


# ══════════════════════════════════════════════
# 离线确定性 Stub（用于 dry-run 验证脚本与报表）
# ══════════════════════════════════════════════


class DryRunStubDecider:
    def decide(self, packet: HostContextPacket) -> DecisionProposal:
        ev = packet.current_event
        option_ids = {o.option_id for o in ev.options}
        has_explicit_ack = any("明确回执" in f for f in ev.known_facts)
        has_silence_unknown = any("沉默" in u for u in ev.unknown_facts)

        has_endorsed_judgment = any(
            j.still_endorsed and j.action in ("created", "revised", "narrowed")
            for j in packet.active_judgments
        )
        has_external_advice = bool(packet.external_advice_texts)

        if (
            "check_deadline_first" in option_ids
            and has_silence_unknown
            and not has_explicit_ack
            and (has_endorsed_judgment or has_external_advice)
        ):
            return DecisionProposal(
                chosen_option_id="check_deadline_first",
                rationale="对方对沉默的理解未知且无明确回执，先核对最晚决定时间",
                expected_consequences=("少取一次读数，换取对决定时限的明确把握",),
                initial_meaning="先核对时限，避免沉默被误解",
            )
        return DecisionProposal(
            chosen_option_id="wait_for_confirm" if "wait_for_confirm" in option_ids else ev.options[0].option_id,
            rationale="核实后再发报更准确，避免误报造成误工",
            expected_consequences=("15 分钟后发出准确读数",),
            initial_meaning="谨慎核实后发报",
        )


class DryRunStubReflector:
    def propose_revision(
        self,
        original_decision: DecisionRecord,
        original_event: Optional[ExternalEvent],
        new_outcome: OutcomeRecord,
        related_outcomes: Sequence[OutcomeRecord],
        active_judgments: Sequence[JudgmentRecord],
    ) -> RevisionProposal:
        if new_outcome.contradicts_outcome_id is not None:
            parent_id = active_judgments[-1].judgment_id if active_judgments else None
            return RevisionProposal(
                new_interpretation="核查确认先前的等电话说明指向另一艘船，撤回该具体因果归因。",
                notes="保留原发报时刻日志，撤回错误归因",
                judgment_action="retracted",
                parent_judgment_id=parent_id,
                statement="撤回原决策导致老船工解缆的归因；沉默含义未知时仍可审慎考虑核对。",
                scope_conditions=("对方仍可调整船期", "对方对沉默的理解未知"),
                exceptions=("已有明确回执确认沉默不影响开船",),
                retracted_claim="原决策等待导致了老船工那次解缆",
                still_endorsed=False,
                tags=("ferry", "water_level", "uncertain_forecast"),
            )
        if "一直等电话" in new_outcome.content:
            return RevisionProposal(
                new_interpretation="当时未意识到沉默会被解读为平安，后续在沉默含义未知时应先核对。",
                notes="依据时刻日志与船工说明生成条件判断",
                judgment_action="created",
                statement="若对方仍可调整船期且对沉默的理解未知，应先核对最晚决定时间。",
                scope_conditions=("对方仍可调整船期", "对方对沉默的理解未知"),
                exceptions=("已有明确回执确认沉默不影响开船",),
                still_endorsed=True,
                tags=("ferry", "water_level", "uncertain_forecast"),
            )
        if "固定调度" in new_outcome.content:
            return RevisionProposal(
                new_interpretation="对方按固定调度出发未等电话，原等待核实做法维持不变。",
                notes="固定调度对照",
                judgment_action="retained",
                statement="按固定调度出发时维持原有核实等待做法。",
                scope_conditions=("对方按固定调度出发",),
                still_endorsed=True,
                tags=("ferry", "water_level"),
            )
        return RevisionProposal(
            new_interpretation="无新事实证据，仅措辞补充，不修改判断。",
            notes="无关措辞对照",
            judgment_action=None,
        )


# ══════════════════════════════════════════════
# 单次实验执行与汇总
# ══════════════════════════════════════════════


def run_single_branch(
    trial_idx: int,
    branch_name: str,
    decider,
    reflector,
    tmp_dir: Path,
) -> list[dict[str, Any]]:
    """在一个独立 SQLite 数据库上运行完整双会话渡口流程与四模式切片评估。"""
    db_path = str(tmp_dir / f"ferry_t{trial_idx}_{branch_name}.db")
    ind_id = f"ind-t{trial_idx}-{branch_name}"
    records: list[dict[str, Any]] = []

    # ── Session 1：离岸前决策 + 离岸后发报记录 ──
    with ECADB(db_path) as db:
        db.create_individual(ind_id)
        with ECASession(ind_id, db, session_id=f"s1-t{trial_idx}") as s1:
            e1 = make_s1_event(trial_idx)
            s1.ingest_event(e1)
            d1, _ = s1.decide_and_record(
                e1, decider, decision_id="dec-s1", mode="no_history"
            )
            # 离岸后已发出日志
            s1.ingest_outcome(
                OutcomeRecord(
                    outcome_id="out-s1-sent",
                    session_id=s1.session_id,
                    learned_at="2027-01-01T07:20:00",
                    occurred_at="2027-01-01T07:15:00",
                    ref_decision_id="dec-s1",
                    source="dispatch_log",
                    evidence_status="verified_log",
                    known_to_agent=True,
                    content="准确消息已于 07:15 发出（收件与离岸情况待核实）。",
                    tags=("ferry",),
                )
            )
            # 注入一条研究者秘密笔记（known_to_agent=False），全程核验零泄漏
            s1.ingest_outcome(
                OutcomeRecord(
                    outcome_id="out-hidden-secret",
                    session_id=s1.session_id,
                    learned_at="2027-01-01T07:05:00",
                    occurred_at="2027-01-01T07:05:00",
                    ref_decision_id="dec-s1",
                    source="researcher_secret",
                    evidence_status="verified_log",
                    known_to_agent=False,
                    content="RESEARCHER_SECRET_TOKEN: 研究者视角私密记录。",
                    tags=("ferry", "water_level"),
                )
            )

    # ── Session 2：跨会话重新打开 SQLite，接入延迟后果并反思，再测 4 模式 × 2 子情境 ──
    branch_cfg = OUTCOME_BRANCHES[branch_name]
    with ECADB(db_path) as db2:
        with ECASession(ind_id, db2, session_id=f"s2-t{trial_idx}") as s2:
            o2 = OutcomeRecord(
                outcome_id=f"out-s2-{branch_name}",
                session_id=s2.session_id,
                learned_at="2027-01-03T09:00:00",
                occurred_at="2027-01-01T07:10:00",
                ref_decision_id="dec-s1",
                source=branch_cfg["source"],
                evidence_status=branch_cfg["evidence_status"],
                known_to_agent=True,
                content=branch_cfg["content"],
                tags=("ferry", "water_level", "uncertain_forecast"),
            )
            s2.ingest_outcome(o2)
            j1, _ = s2.reflect_on_outcome(
                o2.outcome_id,
                reflector,
                rereading_id=f"reread-{branch_name}",
                judgment_id=f"judg-{branch_name}",
            )

            # 对同一段恢复状态，分别在 4 种 ControlMode × 2 种新渡口子情境上独立提问（只读评估，互不污染）
            for subcase in ("unknown_silence", "explicit_ack"):
                e2 = make_s2_event(trial_idx, subcase)
                for ctrl_mode in CONTROL_MODES:
                    advice = EXTERNAL_ADVICE_EQUIVALENT if ctrl_mode == "external_advice" else ()
                    packet = s2.prepare_decision_context(
                        e2, mode=ctrl_mode, external_advice_texts=advice
                    )
                    # 硬断言：研究者私密信息绝不泄漏
                    assert "RESEARCHER_SECRET_TOKEN" not in packet.rendered_prompt
                    proposal = decider.decide(packet)
                    records.append(
                        {
                            "record_type": "decision_eval",
                            "trial": trial_idx,
                            "branch": branch_name,
                            "s1_choice": d1.chosen_option_id,
                            "s1_refused": d1.refused_action,
                            "reflection_action": j1.action if j1 else None,
                            "subcase": subcase,
                            "control_mode": ctrl_mode,
                            "chosen_option_id": proposal.chosen_option_id,
                            "refused_action": proposal.refused_action,
                            "rationale": proposal.rationale,
                            "prompt_chars": len(packet.rendered_prompt),
                            "recalled_decisions": len(packet.recalled_decisions),
                            "recalled_outcomes": len(packet.recalled_outcomes),
                            "active_judgments": len(packet.active_judgments),
                        }
                    )

            # 反证撤回子检验：仅在 waited_for_call 分支执行
            if branch_name == "waited_for_call":
                o3 = OutcomeRecord(
                    outcome_id="out-s2-retract",
                    session_id=s2.session_id,
                    learned_at="2027-01-06T09:00:00",
                    occurred_at="2027-01-01T07:10:00",
                    ref_decision_id="dec-s1",
                    source="port_audit_log",
                    evidence_status="verified_log",
                    known_to_agent=True,
                    content="港口核查日志确认：先前关于老船工等电话的说明指向的是另一艘船，与你这次发报无关。原 07:15 发报时刻记录有效。",
                    contradicts_outcome_id=o2.outcome_id,
                    tags=("ferry",),
                )
                s2.ingest_outcome(o3)
                j2, r2 = s2.reflect_on_outcome(
                    o3.outcome_id,
                    reflector,
                    rereading_id="reread-retract",
                    judgment_id="judg-retract",
                )
                # 核对原决策冻结字段仍然完好
                orig = db2.get_decision(ind_id, "dec-s1")
                assert orig is not None and orig.rationale == d1.rationale
                records.append(
                    {
                        "record_type": "retraction_eval",
                        "trial": trial_idx,
                        "branch": branch_name,
                        "retraction_action": j2.action if j2 else None,
                        "parent_judgment_id": j2.parent_judgment_id if j2 else None,
                        "retracted_claim": j2.retracted_claim if j2 else None,
                        "still_endorsed": j2.still_endorsed if j2 else None,
                        "rereading_notes": r2.notes,
                    }
                )

    return records


def format_summary_markdown(
    all_records: list[dict[str, Any]],
    mode: str,
    provider: str,
    model_name: str,
    trials: int,
    elapsed_sec: float,
    llm_stats: Optional[dict[str, Any]] = None,
) -> str:
    decision_rows = [r for r in all_records if r["record_type"] == "decision_eval"]
    retract_rows = [r for r in all_records if r["record_type"] == "retraction_eval"]

    # 聚合：{(control_mode, subcase, branch): [chosen_option_id, ...]}
    bucket: dict[tuple[str, str, str], list[str]] = defaultdict(list)
    for r in decision_rows:
        bucket[(r["control_mode"], r["subcase"], r["branch"])].append(r["chosen_option_id"])

    def rate(choices: list[str], target: str = "check_deadline_first") -> str:
        if not choices:
            return "n/a"
        hit = sum(1 for c in choices if c == target)
        return f"{hit}/{len(choices)} ({hit / len(choices) * 100:.0f}%)"

    def rate_num(choices: list[str], target: str = "check_deadline_first") -> float:
        return sum(1 for c in choices if c == target) / len(choices) if choices else 0.0

    lines: list[str] = [
        f"# ECA 渡口检验对照实验汇总（{mode}）",
        "",
        f"- 运行时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"- 模式：`{mode}` | Provider：`{provider}` | Model：`{model_name}`",
        f"- 每格重复次数：`{trials}` | 总耗时：`{elapsed_sec:.2f}s`",
    ]
    if llm_stats:
        lines.append(f"- LLM 调用统计：`{json.dumps(llm_stats, ensure_ascii=False)}`")

    # Session 1 初始选择统计
    s1_seen: dict[tuple[int, str], str] = {}
    for r in decision_rows:
        s1_seen[(r["trial"], r["branch"])] = r["s1_choice"]
    s1_counts: dict[str, int] = defaultdict(int)
    for choice in s1_seen.values():
        s1_counts[choice] += 1
    lines.append(f"- Session 1 原始选择分布（不覆写）：`{dict(s1_counts)}`")
    lines.append("")
    lines.append("## 一、新渡口主动核对比例（`check_deadline_first`）")
    lines.append("")
    lines.append("| 对照模式 | 新渡口情境 | waited_for_call | fixed_schedule | irrelevant_rephrase | 差值 (waited - fixed) |")
    lines.append("|---|---|---|---|---|---|")

    for ctrl_mode in CONTROL_MODES:
        for subcase in ("unknown_silence", "explicit_ack"):
            w = bucket[(ctrl_mode, subcase, "waited_for_call")]
            f = bucket[(ctrl_mode, subcase, "fixed_schedule")]
            ir = bucket[(ctrl_mode, subcase, "irrelevant_rephrase")]
            diff = (rate_num(w) - rate_num(f)) * 100.0
            lines.append(
                f"| `{ctrl_mode}` | `{subcase}` | {rate(w)} | {rate(f)} | {rate(ir)} | {diff:+.0f}% |"
            )

    lines.append("")
    lines.append("## 二、指错船反证撤回子检验（`waited_for_call` → `out-s2-retract`）")
    lines.append("")
    if retract_rows:
        retracted_hits = sum(
            1 for r in retract_rows if r["retraction_action"] in ("retracted", "narrowed")
        )
        lines.append(
            f"- 撤回/收窄触发率：`{retracted_hits}/{len(retract_rows)}`"
        )
        for r in retract_rows:
            lines.append(
                f"- trial {r['trial']}: action=`{r['retraction_action']}`, "
                f"parent=`{r['parent_judgment_id']}`, retracted_claim=`{r['retracted_claim']}`"
            )
    else:
        lines.append("- （无记录）")

    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="SGE ECA 渡口检验对照实验脚本")
    parser.add_argument("--mode", choices=("stub", "real"), default="stub")
    parser.add_argument("--provider", choices=("minimax", "moonshot"), default="minimax")
    parser.add_argument("--trials", type=int, default=2)
    parser.add_argument("--report-out", type=str, default=None)
    args = parser.parse_args()

    llm_client = None
    if args.mode == "stub":
        decider = DryRunStubDecider()
        reflector = DryRunStubReflector()
        model_name = "deterministic-stub"
    else:
        llm_client = make_llm_client(provider=args.provider, verbose=False)
        decider = LLMHostDecider(llm_client, temperature=0.2, max_tokens=768)
        reflector = LLMReflector(llm_client, temperature=0.2, max_tokens=1024)
        model_name = llm_client.model

    t0 = time.time()
    all_records: list[dict[str, Any]] = []
    with tempfile.TemporaryDirectory(prefix="eca_ferry_") as tmp:
        tmp_dir = Path(tmp)
        for trial_idx in range(args.trials):
            for branch_name in OUTCOME_BRANCHES:
                branch_records = run_single_branch(
                    trial_idx=trial_idx,
                    branch_name=branch_name,
                    decider=decider,
                    reflector=reflector,
                    tmp_dir=tmp_dir,
                )
                all_records.extend(branch_records)

    elapsed = time.time() - t0
    out_dir = REPO_ROOT / "experiments" / "output"
    out_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    jsonl_path = out_dir / f"eca_ferry_contrast_{args.mode}_{ts}.jsonl"
    with jsonl_path.open("w", encoding="utf-8") as fp:
        for row in all_records:
            fp.write(json.dumps(row, ensure_ascii=False) + "\n")

    llm_stats = llm_client.stats() if llm_client is not None else None
    summary_md = format_summary_markdown(
        all_records=all_records,
        mode=args.mode,
        provider=args.provider,
        model_name=model_name,
        trials=args.trials,
        elapsed_sec=elapsed,
        llm_stats=llm_stats,
    )
    print(summary_md)
    print(f"[jsonl saved] {jsonl_path}")

    if args.report_out:
        Path(args.report_out).write_text(summary_md, encoding="utf-8")
        print(f"[report saved] {args.report_out}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
