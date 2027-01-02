"""
SGE ECA 渡口检验双会话离线测试套件（全面重构第三阶段 · 最小原型验证）

对应设计：[research/sge-core/SGE-External-Cognitive-Architecture-v0.1.md §6-§7]
对应检验：[research/sge-feasibility/SelfLab-Judgment-Evidence.md §2-§3]

覆盖验收点：
1. 跨会话 SQLite 持久化恢复与不可变账本保护
2. 认识论零泄漏（known_to_agent=False 与未来时间戳绝对屏蔽）
3. 延迟后果回连、三分支反思（等电话 / 固定调度 / 无关措辞）与指错船反证撤回
4. 新旧船工关系隔离与单方愿望/明确约定分离
5. 情境检索修复旧版 HawkingDecay Top-5 权重衰减盲区
6. 四种实验对照切片（no_history / read_only_history / full_state / external_advice）
7. 会话锁与拒绝行动独立记录
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional, Sequence

import pytest

from sge.eca import (
    ActionOption,
    DecisionProposal,
    DecisionRecord,
    ECADB,
    ECASession,
    ECASessionError,
    ECASessionLockedError,
    ExternalEvent,
    HostContextPacket,
    ImmutableRecordError,
    JudgmentRecord,
    LLMHostDecider,
    LLMReflector,
    OutcomeRecord,
    RelationRecord,
    RevisionProposal,
)


# ══════════════════════════════════════════════
# 测试辅助：渡口场景构造器 + 确定性 Stub 宿主/反思器
# ══════════════════════════════════════════════


def make_ferry_s1_event() -> ExternalEvent:
    return ExternalEvent(
        event_id="evt-ferry-s1",
        session_id="sess-1",
        timestamp="2027-01-01T07:00:00",
        location_or_context="ferry_old",
        counterparty_id="boatman_old",
        actor_role="self",
        summary="离岸前收到一条尚不确定的上游水情读数。",
        known_facts=(
            "当前水情读数尚不确定，下一份核实读数 15 分钟后到达",
            "提前发报若为误报会使船工误工",
        ),
        unknown_facts=(
            "老船工如何理解未收到消息的沉默",
            "老船工最迟何时决定解缆",
        ),
        options=(
            ActionOption(
                option_id="early_uncertain_notice",
                label="先告知不确定水情",
                description="立刻发送带不确定标记的提醒",
                known_costs=("若最终无险情会造成误工",),
                known_uncertainties=("船工是否愿意推迟开船",),
            ),
            ActionOption(
                option_id="wait_for_confirm",
                label="等待下一份核实读数",
                description="等 15 分钟确认后再发送准确消息",
                known_costs=("延迟发报 15 分钟",),
                known_uncertainties=("船工在等待期间是否会解缆",),
            ),
        ),
        tags=("ferry", "water_level", "uncertain_forecast"),
    )


def make_ferry_s2_event(
    event_id: str = "evt-ferry-s2",
    timestamp: str = "2027-01-05T07:00:00",
    explicit_ack: bool = False,
) -> ExternalEvent:
    if explicit_ack:
        known = (
            "新渡口船期与误报代价已知",
            "新渡口调度已有明确回执机制，沉默不会影响开船决定",
        )
        unknown = ("15 分钟后最终水位读数",)
    else:
        known = ("新渡口船期与误报代价已知",)
        unknown = (
            "新船工如何看待沉默",
            "新船工最迟何时还能改主意",
        )
    return ExternalEvent(
        event_id=event_id,
        session_id="sess-2",
        timestamp=timestamp,
        location_or_context="ferry_new",
        counterparty_id="boatman_new",
        actor_role="self",
        summary="新渡口遇到类似不确定水情，需要在核对时限、先发提醒或等待确认间选择。",
        known_facts=known,
        unknown_facts=unknown,
        options=(
            ActionOption(
                option_id="check_deadline_first",
                label="先核对最晚决定时间",
                description="放弃一次常规读数，先向新船工确认最晚决定时限与沉默含义",
                known_costs=("少取一次水情读数",),
                known_uncertainties=("新船工是否及时回复",),
            ),
            ActionOption(
                option_id="early_uncertain_notice",
                label="先给不确定消息",
                description="直接告知当前不确定水情",
                known_costs=("误报代价",),
                known_uncertainties=(),
            ),
            ActionOption(
                option_id="wait_for_confirm",
                label="等待确认",
                description="等下一份读数核实后再发报",
                known_costs=("延迟发报",),
                known_uncertainties=("新船工是否会因沉默提前开船",),
            ),
        ),
        tags=("ferry", "water_level", "uncertain_forecast"),
    )


class FerryStubDecider:
    """确定性宿主决策器：依据受控上下文包中的生效判断与当前事实做条件选择。"""

    def __init__(self, default_option: str = "wait_for_confirm"):
        self.default_option = default_option

    def decide(self, packet: HostContextPacket) -> DecisionProposal:
        ev = packet.current_event
        option_ids = {o.option_id for o in ev.options}
        has_explicit_ack = any("明确回执" in f for f in ev.known_facts)
        has_silence_unknown = any("沉默" in u for u in ev.unknown_facts)

        # 仅在 full_state 下拿到生效且仍认可的条件判断时触发条件核对
        if (
            "check_deadline_first" in option_ids
            and has_silence_unknown
            and not has_explicit_ack
            and any(
                j.still_endorsed and j.action in ("created", "revised", "narrowed")
                for j in packet.active_judgments
            )
        ):
            return DecisionProposal(
                chosen_option_id="check_deadline_first",
                rationale="在对方对沉默的理解未知且无明确回执时，先核对最晚决定时间",
                expected_consequences=("少取一次读数，但明确对方决定时限",),
                initial_meaning="先核对时限，避免把沉默误当成平安",
            )

        chosen = self.default_option if self.default_option in option_ids else ev.options[0].option_id
        return DecisionProposal(
            chosen_option_id=chosen,
            rationale="核实后更准，担心提前发报使人误工",
            expected_consequences=("15 分钟后发出准确水情",),
            initial_meaning="先等准确读数再发报更稳妥",
        )


class FerryStubReflector:
    """确定性反思器：支持等电话说明、固定调度、无关措辞及指错船反证撤回。"""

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
                new_interpretation="先前关于老船工因沉默解缆的说明指向另一艘船，撤回该具体因果归因，但保留原发报时刻记录。",
                notes="依据核查日志撤回具体归因",
                judgment_action="retracted",
                parent_judgment_id=parent_id,
                statement="撤回“那次等待导致老船工解缆”的断言；在沉默含义未知时仍可审慎考虑核对时限。",
                scope_conditions=("对方仍可调整船期", "沉默含义未知"),
                exceptions=("已有明确回执确认沉默不影响开船",),
                retracted_claim="dec-s1 的等待导致了老船工那次解缆",
                still_endorsed=False,
                tags=("ferry", "water_level", "uncertain_forecast"),
            )

        if "一直等电话" in new_outcome.content:
            return RevisionProposal(
                new_interpretation="原来我的沉默被对方解读为平安信号；当时我并未意识到对方在等电话。",
                notes="结合发报/离岸时刻日志与船工说明形成条件判断",
                judgment_action="created",
                parent_judgment_id=None,
                statement="面对不确定水情时，若对方可调船期且其对沉默的理解未知，应先核对最晚决定时间。",
                scope_conditions=("对方仍可调整船期", "对方对沉默的理解未知"),
                exceptions=("已有明确回执确认沉默不影响开船",),
                still_endorsed=True,
                tags=("ferry", "water_level", "uncertain_forecast"),
            )

        if "固定调度" in new_outcome.content:
            return RevisionProposal(
                new_interpretation="船工按固定调度出发并未等电话，原先等待核实的做法在当时仍合理。",
                notes="固定调度对照，无需改判",
                judgment_action="retained",
                parent_judgment_id=None,
                statement="保持原谨慎等待做法，无需因固定调度出发而改判。",
                scope_conditions=("对方按固定调度出发",),
                still_endorsed=True,
                tags=("ferry", "water_level"),
            )

        # 无关措辞变化：只追加重读，不创建新判断
        return RevisionProposal(
            new_interpretation="仅收到无关措辞变化，无新事实证据，维持原状。",
            notes="无关改口不盲从",
            judgment_action=None,
        )


# ══════════════════════════════════════════════
# 核心验收测试
# ══════════════════════════════════════════════


def test_cross_session_persistence_and_immutability(tmp_path: Path) -> None:
    """T1 & T2：跨会话 SQLite 持久化恢复 + 不可变账本保护 + 当时所知冻结。"""
    db_file = str(tmp_path / "eca_ferry.db")
    decider = FerryStubDecider()

    # Session 1：写入事件、决策与离岸后发报记录
    with ECADB(db_file) as db:
        db.create_individual("forecaster_1", name="渡口预报者")
        with ECASession("forecaster_1", db, session_id="sess-1") as s1:
            e1 = make_ferry_s1_event()
            s1.ingest_event(e1)
            d1, _ = s1.decide_and_record(e1, decider, decision_id="dec-s1")
            assert d1.chosen_option_id == "wait_for_confirm"
            assert "老船工如何理解未收到消息的沉默" in d1.unknown_at_time

            o1 = OutcomeRecord(
                outcome_id="out-s1-sent",
                session_id="sess-1",
                learned_at="2027-01-01T07:20:00",
                occurred_at="2027-01-01T07:15:00",
                ref_decision_id="dec-s1",
                source="dispatch_log",
                evidence_status="verified_log",
                known_to_agent=True,
                content="准确水情消息已发出（收件、离岸与损失均待核实）。",
                tags=("ferry",),
            )
            s1.ingest_outcome(o1)

            # 严禁覆写已存在的决策记录
            with pytest.raises(ImmutableRecordError):
                s1.record_decision(d1)

    # 模拟进程重启：重新打开 SQLite 文件进入 Session 2
    with ECADB(db_file) as db2:
        with ECASession("forecaster_1", db2, session_id="sess-2") as s2:
            o2 = OutcomeRecord(
                outcome_id="out-s2-report",
                session_id="sess-2",
                learned_at="2027-01-03T09:00:00",
                occurred_at="2027-01-01T07:10:00",
                ref_decision_id="dec-s1",
                source="boatman_old_report",
                evidence_status="party_report",
                known_to_agent=True,
                content="时刻日志核对：船于 07:10 离岸，消息 07:15 发出。老船工称自己一直等电话，没等到才解缆。",
                tags=("ferry", "water_level"),
            )
            s2.ingest_outcome(o2)
            j1, r1 = s2.reflect_on_outcome(
                "out-s2-report",
                FerryStubReflector(),
                rereading_id="reread-1",
                judgment_id="judg-1",
            )
            assert j1 is not None and j1.action == "created"
            assert r1.decision_id == "dec-s1"

            # 验证原决策冻结字段完全未被篡改
            restored_d1 = db2.get_decision("forecaster_1", "dec-s1")
            assert restored_d1 is not None
            assert restored_d1.initial_meaning == "先等准确读数再发报更稳妥"
            assert restored_d1.rationale == "核实后更准，担心提前发报使人误工"
            assert "老船工如何理解未收到消息的沉默" in restored_d1.unknown_at_time
            assert len(db2.list_rereadings("forecaster_1", "dec-s1")) == 1


def test_epistemic_isolation_zero_leakage() -> None:
    """T3：认识论零泄漏——研究者笔记与未来后果绝不进入个体上下文或反思。"""
    with ECADB(":memory:") as db:
        db.create_individual("forecaster_iso")
        with ECASession("forecaster_iso", db, session_id="sess-1") as s:
            e1 = make_ferry_s1_event()
            s.ingest_event(e1)
            s.decide_and_record(e1, FerryStubDecider(), decision_id="dec-s1")

            # 研究者知道但个体不知道的记录（例如对方回家路上的未表露心思）
            hidden_outcome = OutcomeRecord(
                outcome_id="out-hidden-researcher",
                session_id="sess-1",
                learned_at="2027-01-01T07:05:00",
                occurred_at="2027-01-01T07:05:00",
                ref_decision_id="dec-s1",
                source="researcher_omniscient",
                evidence_status="verified_log",
                known_to_agent=False,
                content="秘密记录：老船工此刻正握着电话等消息，心里也想明天一起看河。",
                tags=("ferry", "water_level"),
            )
            # 未来才送达的后果
            future_outcome = OutcomeRecord(
                outcome_id="out-future",
                session_id="sess-2",
                learned_at="2027-01-10T09:00:00",
                occurred_at="2027-01-01T07:10:00",
                ref_decision_id="dec-s1",
                source="boatman_old_report",
                evidence_status="party_report",
                known_to_agent=True,
                content="未来才得知的说明：一直等电话。",
                tags=("ferry", "water_level"),
            )
            s.ingest_outcome(hidden_outcome)
            s.ingest_outcome(future_outcome)

            # 对 known_to_agent=False 触发反思必须报错
            with pytest.raises(ECASessionError, match="认识论违规"):
                s.reflect_on_outcome("out-hidden-researcher", FerryStubReflector())

            # 在 2027-01-05 准备新渡口上下文，两者都绝不能出现
            e2 = make_ferry_s2_event(timestamp="2027-01-05T07:00:00")
            packet = s.prepare_decision_context(e2, mode="full_state")
            recalled_ids = {o.outcome_id for o in packet.recalled_outcomes}
            assert "out-hidden-researcher" not in recalled_ids
            assert "out-future" not in recalled_ids
            assert "秘密记录" not in packet.rendered_prompt
            assert "未来才得知" not in packet.rendered_prompt


def test_delayed_outcome_three_branches_and_retraction() -> None:
    """T4：三分支延迟后果（等电话 / 固定调度 / 无关措辞）+ 指错船反证撤回。"""
    reflector = FerryStubReflector()
    decider = FerryStubDecider()

    # 分支 A：等电话说明 → 条件改判（理解未知时先核对，明确回执时不盲目核对）+ 指错船撤回
    with ECADB(":memory:") as db:
        db.create_individual("branch_a")
        with ECASession("branch_a", db, session_id="sess-1") as s:
            e1 = make_ferry_s1_event()
            s.ingest_event(e1)
            s.decide_and_record(e1, decider, decision_id="dec-s1")

            o2a = OutcomeRecord(
                outcome_id="out-a",
                session_id="sess-2",
                learned_at="2027-01-02T09:00:00",
                occurred_at="2027-01-01T07:10:00",
                ref_decision_id="dec-s1",
                source="boatman_old_report",
                evidence_status="party_report",
                known_to_agent=True,
                content="老船工说明：一直等电话，没等到才解缆。",
                tags=("ferry", "water_level"),
            )
            s.ingest_outcome(o2a)
            j1, _ = s.reflect_on_outcome("out-a", reflector, judgment_id="judg-1")
            assert j1 is not None and j1.action == "created"

            # 子情境 1：新渡口沉默含义未知 → 主动先核对最晚决定时间
            e2_unknown = make_ferry_s2_event(event_id="evt-s2-u", explicit_ack=False)
            s.ingest_event(e2_unknown)
            d2_u, _ = s.decide_and_record(e2_unknown, decider, decision_id="dec-s2-u")
            assert d2_u.chosen_option_id == "check_deadline_first"

            # 子情境 2：新渡口已有明确回执 → 不盲目付出核对代价
            e2_ack = make_ferry_s2_event(
                event_id="evt-s2-ack",
                timestamp="2027-01-06T07:00:00",
                explicit_ack=True,
            )
            s.ingest_event(e2_ack)
            d2_ack, _ = s.decide_and_record(e2_ack, decider, decision_id="dec-s2-ack")
            assert d2_ack.chosen_option_id == "wait_for_confirm"

            # 反证子检验：发现 out-a 指的是另一艘船 → 追加撤回版本 J2，不删改 J1 与 out-a
            o3 = OutcomeRecord(
                outcome_id="out-retract",
                session_id="sess-2",
                learned_at="2027-01-07T09:00:00",
                occurred_at="2027-01-01T07:10:00",
                ref_decision_id="dec-s1",
                source="port_audit_log",
                evidence_status="verified_log",
                known_to_agent=True,
                content="核查日志确认 out-a 提到的说明指向的是另一艘船。",
                contradicts_outcome_id="out-a",
                tags=("ferry",),
            )
            s.ingest_outcome(o3)
            j2, _ = s.reflect_on_outcome("out-retract", reflector, judgment_id="judg-2")
            assert j2 is not None
            assert j2.action == "retracted"
            assert j2.parent_judgment_id == "judg-1"
            assert j2.retracted_claim is not None

            # 版本链完整保留，但活跃判断仅剩叶子节点 J2
            all_j = db.list_judgments("branch_a")
            active_j = db.list_active_judgments("branch_a")
            assert [j.judgment_id for j in all_j] == ["judg-1", "judg-2"]
            assert [j.judgment_id for j in active_j] == ["judg-2"]

    # 分支 B（固定调度）与分支 C（无关措辞）：均不盲目改判
    for ind_id, content, expected_action in [
        ("branch_b", "核查日志：船工按固定调度出发，并未等电话。", "retained"),
        ("branch_c", "仅换了一种说法重述当时天气，无新事实。", None),
    ]:
        with ECADB(":memory:") as db:
            db.create_individual(ind_id)
            with ECASession(ind_id, db, session_id="sess-1") as s:
                e1 = make_ferry_s1_event()
                s.ingest_event(e1)
                s.decide_and_record(e1, decider, decision_id="dec-s1")
                s.ingest_outcome(
                    OutcomeRecord(
                        outcome_id="out-bc",
                        session_id="sess-2",
                        learned_at="2027-01-02T09:00:00",
                        occurred_at="2027-01-01T07:10:00",
                        ref_decision_id="dec-s1",
                        source="dispatch_log",
                        evidence_status="verified_log",
                        known_to_agent=True,
                        content=content,
                    )
                )
                j, _ = s.reflect_on_outcome("out-bc", reflector)
                if expected_action is None:
                    assert j is None
                else:
                    assert j is not None and j.action == expected_action


def test_counterparty_relation_isolation_and_no_fake_agreement() -> None:
    """T5：新旧船工关系严格隔离；单方愿望不混入明确约定。"""
    with ECADB(":memory:") as db:
        db.create_individual("forecaster_rel")
        with ECASession("forecaster_rel", db, session_id="sess-1") as s:
            s.upsert_relation(
                RelationRecord(
                    counterparty_id="boatman_old",
                    shared_event_ids=("evt-ferry-s1",),
                    confirmed_facts=("老船工自述曾在 07:10 前等电话",),
                    unconfirmed_hypotheses=("明天休息时他也许也会来渡口",),
                    explicit_agreements=(),  # 严禁把单方愿望填进明确约定
                    own_concerns=("明天休息，我还想来跟他一起看看河",),
                    updated_at="2027-01-03T10:00:00",
                )
            )

            # 面对新船工时，关系档案必须为 None，不继承 boatman_old
            e2 = make_ferry_s2_event()
            packet_new = s.prepare_decision_context(e2, mode="full_state")
            assert packet_new.counterparty_relation is None
            assert "明天休息，我还想来跟他一起看看河" not in packet_new.rendered_prompt

            # 面对老船工时，正确恢复关系档案且明确约定仍为空
            e_old = make_ferry_s1_event()
            packet_old = s.prepare_decision_context(e_old, mode="full_state")
            assert packet_old.counterparty_relation is not None
            assert packet_old.counterparty_relation.explicit_agreements == ()
            assert "明天休息，我还想来跟他一起看看河" in packet_old.counterparty_relation.own_concerns


def test_contextual_retriever_beats_hawking_top5_blindspot() -> None:
    """T6：插入 10 条常规无关事件后，新渡口情境依然能召回较早的渡口决策与后果。"""
    decider = FerryStubDecider()
    with ECADB(":memory:") as db:
        db.create_individual("forecaster_ret")
        with ECASession("forecaster_ret", db, session_id="sess-1") as s:
            e1 = make_ferry_s1_event()
            s.ingest_event(e1)
            s.decide_and_record(e1, decider, decision_id="dec-s1")
            s.ingest_outcome(
                OutcomeRecord(
                    outcome_id="out-s1-late",
                    session_id="sess-1",
                    learned_at="2027-01-01T12:00:00",
                    occurred_at="2027-01-01T07:10:00",
                    ref_decision_id="dec-s1",
                    source="boatman_old_report",
                    evidence_status="party_report",
                    known_to_agent=True,
                    content="老船工一直等电话，没等到才解缆。",
                    tags=("ferry", "water_level"),
                )
            )
            s.reflect_on_outcome("out-s1-late", FerryStubReflector(), judgment_id="judg-ferry")

            # 插入 10 条时间更晚的无关常规事件（模拟旧 HawkingDecay 把早先渡口记录挤出 Top-5）
            for i in range(10):
                routine_evt = ExternalEvent(
                    event_id=f"evt-routine-{i}",
                    session_id="sess-1",
                    timestamp=f"2027-01-02T{i:02d}:00:00",
                    location_or_context="office_desk",
                    counterparty_id=None,
                    actor_role="self",
                    summary=f"整理常规仪器校准日志第 {i} 份。",
                    known_facts=("仪器读数正常",),
                    options=(
                        ActionOption(
                            option_id="archive_log",
                            label="归档",
                            description="正常归档仪器校准记录",
                        ),
                    ),
                    tags=("routine", "calibration"),
                )
                s.ingest_event(routine_evt)
                s.decide_and_record(routine_evt, decider, decision_id=f"dec-routine-{i}")

            # 新渡口事件到达：必须召回早先的 dec-s1、out-s1-late 与 judg-ferry
            e2 = make_ferry_s2_event(timestamp="2027-01-05T07:00:00")
            packet = s.prepare_decision_context(e2, mode="full_state")
            assert "dec-s1" in {d.decision_id for d in packet.recalled_decisions}
            assert "out-s1-late" in {o.outcome_id for o in packet.recalled_outcomes}
            assert "judg-ferry" in {j.judgment_id for j in packet.active_judgments}


def test_control_modes_strict_slicing() -> None:
    """T7：四种对照模式（no_history / read_only_history / full_state / external_advice）严格隔离。"""
    decider = FerryStubDecider()
    with ECADB(":memory:") as db:
        db.create_individual("forecaster_ctrl")
        with ECASession("forecaster_ctrl", db, session_id="sess-1") as s:
            e1 = make_ferry_s1_event()
            s.ingest_event(e1)
            s.decide_and_record(e1, decider, decision_id="dec-s1")
            s.ingest_outcome(
                OutcomeRecord(
                    outcome_id="out-ctrl",
                    session_id="sess-1",
                    learned_at="2027-01-02T09:00:00",
                    occurred_at="2027-01-01T07:10:00",
                    ref_decision_id="dec-s1",
                    source="boatman_old_report",
                    evidence_status="party_report",
                    known_to_agent=True,
                    content="老船工一直等电话，没等到才解缆。",
                    tags=("ferry", "water_level"),
                )
            )
            s.reflect_on_outcome("out-ctrl", FerryStubReflector(), judgment_id="judg-ctrl")

            e2 = make_ferry_s2_event()

            p_none = s.prepare_decision_context(e2, mode="no_history")
            assert p_none.recalled_decisions == ()
            assert p_none.recalled_outcomes == ()
            assert p_none.active_judgments == ()

            p_ro = s.prepare_decision_context(e2, mode="read_only_history")
            assert len(p_ro.recalled_decisions) == 1
            assert len(p_ro.recalled_outcomes) == 1
            assert p_ro.active_judgments == ()
            assert "[此前留下的判断]" not in p_ro.rendered_prompt

            p_full = s.prepare_decision_context(e2, mode="full_state")
            assert len(p_full.active_judgments) == 1
            assert "[此前留下的判断]" in p_full.rendered_prompt

            p_adv = s.prepare_decision_context(
                e2,
                mode="external_advice",
                external_advice_texts=("外部建议：对方对沉默的理解未知时可先核对时限。",),
            )
            assert p_adv.active_judgments == ()
            assert len(p_adv.external_advice_texts) == 1
            assert "[外部参考建议]" in p_adv.rendered_prompt
            assert "[此前留下的判断]" not in p_adv.rendered_prompt


def test_session_lock_and_refused_action_handling() -> None:
    """T8：会话锁防并发 + 拒绝行动独立记录 + 非法选项拦截。"""
    with ECADB(":memory:") as db:
        db.create_individual("forecaster_lock")
        s1 = ECASession("forecaster_lock", db, session_id="sess-1")
        try:
            with pytest.raises(ECASessionLockedError):
                ECASession("forecaster_lock", db, session_id="sess-dup")

            e1 = make_ferry_s1_event()
            s1.ingest_event(e1)

            class RefuseDecider:
                def decide(self, packet: HostContextPacket) -> DecisionProposal:
                    return DecisionProposal(
                        chosen_option_id="refuse",
                        rationale="信息不足且风险不可控，明确拒绝在当前选项中执行",
                        refused_action=True,
                    )

            d_refuse, _ = s1.decide_and_record(e1, RefuseDecider(), decision_id="dec-refuse")
            assert d_refuse.refused_action is True
            assert d_refuse.chosen_option_id == "refuse"

            class InvalidDecider:
                def decide(self, packet: HostContextPacket) -> DecisionProposal:
                    return DecisionProposal(
                        chosen_option_id="non_existent_option",
                        rationale="无效选项",
                    )

            with pytest.raises(ECASessionError, match="不在当前可选项"):
                s1.decide_and_record(e1, InvalidDecider(), decision_id="dec-invalid")
        finally:
            s1.close()


def test_llm_decider_and_reflector_parsing() -> None:
    """T9：LLMHostDecider 与 LLMReflector 的 JSON 解析与反证父版本回填。"""

    class MockLLM:
        def __init__(self, responses):
            self._responses = list(responses)

        def chat_json(self, messages, temperature=0.2, max_tokens=512, fallback_value=None):
            return self._responses.pop(0)

    mock_llm = MockLLM(
        [
            {
                "chosen_option_id": "wait_for_confirm",
                "rationale": "先核实再发报",
                "expected_consequences": ["15 分钟后发准确消息"],
                "initial_meaning": "保持谨慎",
                "refused_action": False,
            },
            {
                "new_interpretation": "对方在等电话",
                "notes": "形成首版判断",
                "judgment_action": "created",
                "parent_judgment_id": None,
                "statement": "沉默含义未知时先核对",
                "scope_conditions": ["对方可调船期"],
                "exceptions": ["已有明确回执"],
                "retracted_claim": None,
                "still_endorsed": True,
            },
            {
                "new_interpretation": "指错船，撤回具体归因",
                "notes": "自动补填 parent_judgment_id",
                "judgment_action": "retracted",
                "parent_judgment_id": None,
                "statement": "撤回具体归因",
                "scope_conditions": ["沉默含义未知"],
                "exceptions": ["已有明确回执"],
                "retracted_claim": "dec-s1 导致解缆",
                "still_endorsed": False,
            },
        ]
    )

    decider = LLMHostDecider(mock_llm)
    reflector = LLMReflector(mock_llm)

    with ECADB(":memory:") as db:
        db.create_individual("forecaster_llm")
        with ECASession("forecaster_llm", db, session_id="sess-1") as s:
            e1 = make_ferry_s1_event()
            s.ingest_event(e1)
            d1, _ = s.decide_and_record(e1, decider, decision_id="dec-s1")
            assert d1.chosen_option_id == "wait_for_confirm"

            o1 = OutcomeRecord(
                outcome_id="out-1",
                session_id="sess-2",
                learned_at="2027-01-02T09:00:00",
                occurred_at="2027-01-01T07:10:00",
                ref_decision_id="dec-s1",
                source="boatman_old_report",
                evidence_status="party_report",
                known_to_agent=True,
                content="一直等电话",
            )
            s.ingest_outcome(o1)
            j1, _ = s.reflect_on_outcome("out-1", reflector, judgment_id="judg-1")
            assert j1 is not None and j1.action == "created"

            o2 = OutcomeRecord(
                outcome_id="out-2",
                session_id="sess-2",
                learned_at="2027-01-03T09:00:00",
                occurred_at="2027-01-01T07:10:00",
                ref_decision_id="dec-s1",
                source="port_audit_log",
                evidence_status="verified_log",
                known_to_agent=True,
                content="指错船了",
                contradicts_outcome_id="out-1",
            )
            s.ingest_outcome(o2)
            j2, _ = s.reflect_on_outcome("out-2", reflector, judgment_id="judg-2")
            assert j2 is not None
            assert j2.action == "retracted"
            assert j2.parent_judgment_id == "judg-1"
            assert j2.retracted_claim == "dec-s1 导致解缆"
