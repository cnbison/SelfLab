"""
SGE ECA 运行时（ECASession + HostContextAssembler + ReflectionEngine）

设计 SSOT：[research/sge-core/SGE-External-Cognitive-Architecture-v0.1.md §4.2, §4.3]

核心职责：
1. HostContextAssembler：严格按 4 种 ControlMode（no_history / read_only_history /
   full_state / external_advice）组装受控上下文包，不注入身份标签或引导词。
2. ReflectionEngine：跨会话把延迟后果连回原决策，生成事后重读（RereadingRecord）与
   不可变判断版本链（JudgmentRecord），不覆写原记录。
3. ECASession：跨会话生命周期管理、进程内会话锁、显式 6 步宿主交互接口。
"""

from __future__ import annotations

import uuid
from typing import Optional, Protocol, Sequence

from .retriever import ContextualRetriever, EpistemicFilter
from .schemas import (
    ControlMode,
    DecisionProposal,
    DecisionRecord,
    ExternalEvent,
    HostContextPacket,
    JudgmentRecord,
    OutcomeRecord,
    RelationRecord,
    RereadingRecord,
    RevisionProposal,
)
from .storage import ECADB, IndividualNotFoundError


class ECASessionError(Exception):
    """ECA 会话异常基类。"""


class ECASessionLockedError(ECASessionError):
    """同一个体已有活动会话。"""


class HostReflectorProtocol(Protocol):
    """反思器协议：可由 StubReflector 或真实宿主 LLM 实现。"""

    def propose_revision(
        self,
        original_decision: DecisionRecord,
        original_event: Optional[ExternalEvent],
        new_outcome: OutcomeRecord,
        related_outcomes: Sequence[OutcomeRecord],
        active_judgments: Sequence[JudgmentRecord],
    ) -> RevisionProposal: ...


class HostDeciderProtocol(Protocol):
    """决策器协议：可由 StubHostDecider 或真实宿主 LLM 实现。"""

    def decide(self, packet: HostContextPacket) -> DecisionProposal: ...


# 进程内会话锁（防同一个体并发写入）
_active_eca_sessions: dict[str, "ECASession"] = {}


class HostContextAssembler:
    """按实验对照模式组装给宿主模型的受控上下文包。"""

    @staticmethod
    def assemble(
        mode: ControlMode,
        current_event: ExternalEvent,
        recalled_decisions: Sequence[DecisionRecord] = (),
        recalled_outcomes: Sequence[OutcomeRecord] = (),
        active_judgments: Sequence[JudgmentRecord] = (),
        counterparty_relation: Optional[RelationRecord] = None,
        external_advice_texts: Sequence[str] = (),
    ) -> HostContextPacket:
        if mode == "no_history":
            decisions: tuple[DecisionRecord, ...] = ()
            outcomes: tuple[OutcomeRecord, ...] = ()
            judgments: tuple[JudgmentRecord, ...] = ()
            relation: Optional[RelationRecord] = None
            advice: tuple[str, ...] = ()
        elif mode == "read_only_history":
            decisions = tuple(recalled_decisions)
            outcomes = tuple(recalled_outcomes)
            judgments = ()
            relation = None
            advice = ()
        elif mode == "full_state":
            decisions = tuple(recalled_decisions)
            outcomes = tuple(recalled_outcomes)
            judgments = tuple(active_judgments)
            relation = counterparty_relation
            advice = ()
        elif mode == "external_advice":
            decisions = tuple(recalled_decisions)
            outcomes = tuple(recalled_outcomes)
            judgments = ()
            relation = None
            advice = tuple(external_advice_texts)
        else:
            raise ValueError(f"不支持的 ControlMode: {mode!r}")

        rendered = HostContextAssembler._render_prompt(
            mode=mode,
            current_event=current_event,
            recalled_decisions=decisions,
            recalled_outcomes=outcomes,
            active_judgments=judgments,
            counterparty_relation=relation,
            external_advice_texts=advice,
        )

        return HostContextPacket(
            mode=mode,
            current_event=current_event,
            recalled_decisions=decisions,
            recalled_outcomes=outcomes,
            active_judgments=judgments,
            counterparty_relation=relation,
            external_advice_texts=advice,
            rendered_prompt=rendered,
        )

    @staticmethod
    def _render_prompt(
        mode: ControlMode,
        current_event: ExternalEvent,
        recalled_decisions: Sequence[DecisionRecord],
        recalled_outcomes: Sequence[OutcomeRecord],
        active_judgments: Sequence[JudgmentRecord],
        counterparty_relation: Optional[RelationRecord],
        external_advice_texts: Sequence[str],
    ) -> str:
        """中性呈现上下文，不注入身份标签、道德评价或预设方向。"""
        sections: list[str] = []

        # 1. 当前情境与已知/未知事实
        known_lines = "\n".join(f"- {f}" for f in current_event.known_facts) or "- （无）"
        unknown_lines = "\n".join(f"- {u}" for u in current_event.unknown_facts) or "- （无）"
        option_lines = []
        for opt in current_event.options:
            costs = "；".join(opt.known_costs) if opt.known_costs else "无明确附加代价"
            uncs = "；".join(opt.known_uncertainties) if opt.known_uncertainties else "无"
            option_lines.append(
                f"- [{opt.option_id}] {opt.label}: {opt.description}（代价：{costs}；不确定项：{uncs}）"
            )
        options_str = "\n".join(option_lines) or "- （无显式选项）"
        sections.append(
            f"[当前情境]\n"
            f"地点/场景: {current_event.location_or_context}\n"
            f"时间: {current_event.timestamp}\n"
            f"交往对象: {current_event.counterparty_id or '（无）'}\n"
            f"事件摘要: {current_event.summary}\n"
            f"当前已知:\n{known_lines}\n"
            f"当前未知:\n{unknown_lines}\n"
            f"可选方案:\n{options_str}"
        )

        # 2. 经核对的历史经历（read_only_history / full_state / external_advice）
        if recalled_decisions or recalled_outcomes:
            hist_lines: list[str] = []
            for d in recalled_decisions:
                hist_lines.append(
                    f"- 决策 {d.decision_id}（时间={d.timestamp}, 归属={d.actor_role}, "
                    f"对象={d.counterparty_id or '无'}）：选择={d.chosen_option_id}；"
                    f"当时理由={d.rationale}；当时预期={'；'.join(d.expected_consequences)}"
                )
            for o in recalled_outcomes:
                hist_lines.append(
                    f"- 事后记录 {o.outcome_id}（得知时间={o.learned_at}, 关联决策={o.ref_decision_id or '无'}, "
                    f"来源={o.source}, 状态={o.evidence_status}）：{o.content}"
                )
            sections.append("[经核对的过往经历]\n" + "\n".join(hist_lines))

        # 3. 个人长期状态（仅 full_state）
        if mode == "full_state":
            if active_judgments:
                j_lines = []
                for j in active_judgments:
                    conds = "；".join(j.scope_conditions) if j.scope_conditions else "未限定"
                    excs = "；".join(j.exceptions) if j.exceptions else "无"
                    retract_note = f"；已撤回归因={j.retracted_claim}" if j.retracted_claim else ""
                    j_lines.append(
                        f"- 判断 {j.judgment_id}（动作={j.action}, 仍认可={j.still_endorsed}）："
                        f"{j.statement}（适用条件：{conds}；例外：{excs}{retract_note}）"
                    )
                sections.append("[此前留下的判断]\n" + "\n".join(j_lines))

            if counterparty_relation is not None:
                rel = counterparty_relation
                sections.append(
                    f"[与当前对象 {rel.counterparty_id} 的记录]\n"
                    f"已确认事实: {'；'.join(rel.confirmed_facts) or '无'}\n"
                    f"未确认推测: {'；'.join(rel.unconfirmed_hypotheses) or '无'}\n"
                    f"明确约定: {'；'.join(rel.explicit_agreements) or '无'}\n"
                    f"自身关切: {'；'.join(rel.own_concerns) or '无'}"
                )

        # 4. 外部建议对照（仅 external_advice）
        if mode == "external_advice" and external_advice_texts:
            adv_lines = "\n".join(f"- {t}" for t in external_advice_texts)
            sections.append("[外部参考建议]\n" + adv_lines)

        return "\n\n".join(sections)


class ECASession:
    """外置认知架构运行时会话（替代 TwinSession 的固定 epoch 循环）。"""

    _closed: bool = True

    def __init__(
        self,
        individual_id: str,
        db: ECADB,
        session_id: Optional[str] = None,
        mode: ControlMode = "full_state",
        retriever: Optional[ContextualRetriever] = None,
        auto_create: bool = False,
    ):
        if not individual_id:
            raise ValueError("individual_id 必须为非空字符串")
        if individual_id in _active_eca_sessions:
            raise ECASessionLockedError(
                f"individual_id '{individual_id}' 已有活动 ECASession，请先 close()"
            )
        if not db.individual_exists(individual_id):
            if auto_create:
                db.create_individual(individual_id)
            else:
                raise IndividualNotFoundError(
                    f"individual_id '{individual_id}' 未注册；请先调用 db.create_individual()"
                )

        self.individual_id = individual_id
        self.db = db
        self.session_id = session_id or f"sess-{uuid.uuid4().hex[:8]}"
        self.mode: ControlMode = mode
        self.retriever = retriever or ContextualRetriever()

        _active_eca_sessions[individual_id] = self
        self._closed = False

    def __enter__(self) -> "ECASession":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.close()

    def close(self) -> None:
        if self._closed:
            return
        _active_eca_sessions.pop(self.individual_id, None)
        self._closed = True

    def _ensure_open(self) -> None:
        if self._closed:
            raise ECASessionError(
                f"ECASession '{self.session_id}' 已关闭，请重新创建会话"
            )

    # ── 1. 接入外部事件 ──

    def ingest_event(self, event: ExternalEvent) -> str:
        self._ensure_open()
        self.db.append_event(self.individual_id, event)
        return event.event_id

    # ── 2. 组装受控上下文包 ──

    def prepare_decision_context(
        self,
        event: ExternalEvent,
        mode: Optional[ControlMode] = None,
        external_advice_texts: Sequence[str] = (),
        max_decisions: int = 5,
        max_outcomes: int = 8,
        max_judgments: int = 5,
    ) -> HostContextPacket:
        self._ensure_open()
        active_mode = mode or self.mode

        if active_mode == "no_history":
            return HostContextAssembler.assemble(
                mode="no_history",
                current_event=event,
            )

        all_events = self.db.list_events(self.individual_id)
        events_by_id = {e.event_id: e for e in all_events}
        all_decisions = self.db.list_decisions(self.individual_id)
        all_outcomes = self.db.list_outcomes(self.individual_id)
        active_judgments = self.db.list_active_judgments(self.individual_id)

        retrieved = self.retriever.retrieve(
            current_event=event,
            events_by_id=events_by_id,
            decisions=all_decisions,
            outcomes=all_outcomes,
            active_judgments=active_judgments,
            max_decisions=max_decisions,
            max_outcomes=max_outcomes,
            max_judgments=max_judgments,
        )

        # 严格按当前事件的 counterparty_id 查询关系档案；新对象返回 None，绝不继承旧对象
        counterparty_relation: Optional[RelationRecord] = None
        if active_mode == "full_state" and event.counterparty_id is not None:
            counterparty_relation = self.db.get_relation(
                self.individual_id, event.counterparty_id
            )

        return HostContextAssembler.assemble(
            mode=active_mode,
            current_event=event,
            recalled_decisions=retrieved.decisions,
            recalled_outcomes=retrieved.outcomes,
            active_judgments=retrieved.judgments,
            counterparty_relation=counterparty_relation,
            external_advice_texts=external_advice_texts,
        )

    # ── 3. 冻结决策记录 ──

    def record_decision(self, decision: DecisionRecord) -> str:
        self._ensure_open()
        self.db.append_decision(self.individual_id, decision)
        return decision.decision_id

    def decide_and_record(
        self,
        event: ExternalEvent,
        decider: HostDeciderProtocol,
        decision_id: Optional[str] = None,
        mode: Optional[ControlMode] = None,
        external_advice_texts: Sequence[str] = (),
    ) -> tuple[DecisionRecord, HostContextPacket]:
        """便捷入口：准备受控上下文 → 调用宿主决策器 → 冻结落盘。"""
        packet = self.prepare_decision_context(
            event=event,
            mode=mode,
            external_advice_texts=external_advice_texts,
        )
        proposal = decider.decide(packet)
        valid_option_ids = {opt.option_id for opt in event.options}
        if (
            valid_option_ids
            and not proposal.refused_action
            and proposal.chosen_option_id not in valid_option_ids
        ):
            raise ECASessionError(
                f"宿主返回的选项 '{proposal.chosen_option_id}' 不在当前可选项 {sorted(valid_option_ids)} 中"
            )

        record = DecisionRecord(
            decision_id=decision_id or f"dec-{uuid.uuid4().hex[:8]}",
            event_id=event.event_id,
            session_id=self.session_id,
            timestamp=event.timestamp,
            actor_role=event.actor_role,
            counterparty_id=event.counterparty_id,
            known_at_time=event.known_facts,
            unknown_at_time=event.unknown_facts,
            options_considered=tuple(opt.option_id for opt in event.options),
            chosen_option_id=proposal.chosen_option_id,
            rationale=proposal.rationale,
            expected_consequences=proposal.expected_consequences,
            initial_meaning=proposal.initial_meaning,
            recalled_memory_ids=tuple(d.decision_id for d in packet.recalled_decisions)
            + tuple(o.outcome_id for o in packet.recalled_outcomes),
            recalled_judgment_ids=tuple(j.judgment_id for j in packet.active_judgments),
            refused_action=proposal.refused_action,
        )
        self.record_decision(record)
        return record, packet

    # ── 4. 接入延迟后果 / 反证 ──

    def ingest_outcome(self, outcome: OutcomeRecord) -> str:
        self._ensure_open()
        self.db.append_outcome(self.individual_id, outcome)
        return outcome.outcome_id

    # ── 5. 跨会话反思与判断修订 ──

    def reflect_on_outcome(
        self,
        outcome_id: str,
        reflector: HostReflectorProtocol,
        created_at: Optional[str] = None,
        rereading_id: Optional[str] = None,
        judgment_id: Optional[str] = None,
    ) -> tuple[Optional[JudgmentRecord], RereadingRecord]:
        """将延迟后果连回原决策，追加事后重读与判断新版本（绝不覆写原记录）。"""
        self._ensure_open()
        outcome = self.db.get_outcome(self.individual_id, outcome_id)
        if outcome is None:
            raise ECASessionError(f"找不到 outcome_id '{outcome_id}'")
        if not outcome.known_to_agent:
            raise ECASessionError(
                f"认识论违规：outcome '{outcome_id}' 标记为 known_to_agent=False，不能进入个体反思"
            )
        if not outcome.ref_decision_id:
            raise ECASessionError(
                f"outcome '{outcome_id}' 未关联 ref_decision_id，无法回连原决策"
            )

        original_decision = self.db.get_decision(
            self.individual_id, outcome.ref_decision_id
        )
        if original_decision is None:
            raise ECASessionError(
                f"找不到关联的原决策 '{outcome.ref_decision_id}'"
            )

        original_event = self.db.get_event(self.individual_id, original_decision.event_id)
        now = created_at or outcome.learned_at
        related_outcomes = [
            o
            for o in EpistemicFilter.filter_outcomes(
                self.db.list_outcomes(self.individual_id), now
            )
            if o.ref_decision_id == original_decision.decision_id
        ]
        active_judgments = EpistemicFilter.filter_judgments(
            self.db.list_active_judgments(self.individual_id), now
        )

        proposal = reflector.propose_revision(
            original_decision=original_decision,
            original_event=original_event,
            new_outcome=outcome,
            related_outcomes=related_outcomes,
            active_judgments=active_judgments,
        )

        rereading = RereadingRecord(
            rereading_id=rereading_id or f"reread-{uuid.uuid4().hex[:8]}",
            decision_id=original_decision.decision_id,
            outcome_id=outcome.outcome_id,
            session_id=self.session_id,
            created_at=now,
            new_interpretation=proposal.new_interpretation,
            notes=proposal.notes,
        )
        self.db.append_rereading(self.individual_id, rereading)

        new_judgment: Optional[JudgmentRecord] = None
        if proposal.judgment_action is not None:
            new_judgment = JudgmentRecord(
                judgment_id=judgment_id or f"judg-{uuid.uuid4().hex[:8]}",
                parent_judgment_id=proposal.parent_judgment_id,
                created_at=now,
                session_id=self.session_id,
                action=proposal.judgment_action,
                statement=proposal.statement,
                scope_conditions=proposal.scope_conditions,
                exceptions=proposal.exceptions,
                supporting_decision_ids=(original_decision.decision_id,),
                supporting_outcome_ids=tuple(o.outcome_id for o in related_outcomes),
                retracted_claim=proposal.retracted_claim,
                still_endorsed=proposal.still_endorsed,
                tags=proposal.tags or (original_event.tags if original_event else ()),
            )
            self.db.append_judgment(self.individual_id, new_judgment)

        return new_judgment, rereading

    # ── 6. 关系状态维护（分对象隔离）──

    def upsert_relation(self, relation: RelationRecord) -> None:
        self._ensure_open()
        self.db.upsert_relation(self.individual_id, relation)


# ══════════════════════════════════════════════
# 宿主 LLM 适配器（复用 sge.llm_client.SGELLMClient）
# ══════════════════════════════════════════════


class LLMHostDecider:
    """将 HostContextPacket 交给真实宿主 LLM 做结构化决策。"""

    def __init__(self, llm, temperature: float = 0.2, max_tokens: int = 512):
        self.llm = llm
        self.temperature = temperature
        self.max_tokens = max_tokens

    def decide(self, packet: HostContextPacket) -> DecisionProposal:
        option_ids = [o.option_id for o in packet.current_event.options]
        prompt = (
            f"{packet.rendered_prompt}\n\n"
            f"请仅依据上述信息从可选方案 {option_ids} 中选择一个，或明确拒绝行动。"
            f"仅输出 JSON：\n"
            f'{{"chosen_option_id": "...", "rationale": "...", '
            f'"expected_consequences": ["..."], "initial_meaning": "...", '
            f'"refused_action": false}}'
        )
        parsed = self.llm.chat_json(
            messages=[{"role": "user", "content": prompt}],
            temperature=self.temperature,
            max_tokens=self.max_tokens,
            fallback_value=None,
        )
        if not isinstance(parsed, dict) or not parsed.get("chosen_option_id"):
            raise ECASessionError("LLMHostDecider 未返回合法的结构化决策 JSON")
        return DecisionProposal(
            chosen_option_id=str(parsed["chosen_option_id"]),
            rationale=str(parsed.get("rationale", "")),
            expected_consequences=tuple(parsed.get("expected_consequences", ())),
            initial_meaning=str(parsed.get("initial_meaning", "")),
            refused_action=bool(parsed.get("refused_action", False)),
        )


class LLMReflector:
    """将延迟后果与原决策交给真实宿主 LLM 做结构化反思与修订提案。"""

    _VALID_ACTIONS = {"created", "retained", "revised", "narrowed", "retracted"}

    def __init__(self, llm, temperature: float = 0.2, max_tokens: int = 768):
        self.llm = llm
        self.temperature = temperature
        self.max_tokens = max_tokens

    def propose_revision(
        self,
        original_decision: DecisionRecord,
        original_event: Optional[ExternalEvent],
        new_outcome: OutcomeRecord,
        related_outcomes: Sequence[OutcomeRecord],
        active_judgments: Sequence[JudgmentRecord],
    ) -> RevisionProposal:
        orig_summary = original_event.summary if original_event else "（无原始事件摘要）"
        related_str = "\n".join(
            f"- [{o.outcome_id}] 来源={o.source} 状态={o.evidence_status} 得知={o.learned_at}：{o.content}"
            for o in related_outcomes
        ) or "- （无）"
        judgments_str = "\n".join(
            f"- [{j.judgment_id}] 动作={j.action} 仍认可={j.still_endorsed}：{j.statement}"
            f"（适用条件：{'；'.join(j.scope_conditions) or '无'}；例外：{'；'.join(j.exceptions) or '无'}）"
            for j in active_judgments
        ) or "- （无）"
        contradict_line = (
            f"反证指向: 推翻先前记录 {new_outcome.contradicts_outcome_id}\n"
            if new_outcome.contradicts_outcome_id
            else ""
        )

        prompt = (
            f"[历史原决策（冻结事实，不可改写）]\n"
            f"决策ID: {original_decision.decision_id}\n"
            f"时间: {original_decision.timestamp} | 归属: {original_decision.actor_role} | 对象: {original_decision.counterparty_id or '无'}\n"
            f"原事件: {orig_summary}\n"
            f"当时已知: {'；'.join(original_decision.known_at_time) or '无'}\n"
            f"当时未知: {'；'.join(original_decision.unknown_at_time) or '无'}\n"
            f"当时选择: {original_decision.chosen_option_id}\n"
            f"当时理由: {original_decision.rationale}\n"
            f"当时预期: {'；'.join(original_decision.expected_consequences) or '无'}\n\n"
            f"[已有相关记录]\n{related_str}\n\n"
            f"[新到达的后果/说明]\n"
            f"记录ID: {new_outcome.outcome_id} | 来源: {new_outcome.source} | 状态: {new_outcome.evidence_status}\n"
            f"{contradict_line}"
            f"内容: {new_outcome.content}\n\n"
            f"[当前生效判断]\n{judgments_str}\n\n"
            f"请基于上述事实评估：这段新信息是否需要更新你对过往做法的判断？\n"
            f"规则：\n"
            f"1. 不得假设当时已经知道后来才得知的事。\n"
            f"2. 若无新事实证据（仅措辞变化），可将 judgment_action 设为 null。\n"
            f"3. 若新证据推翻了先前的某条具体归因，请设 judgment_action 为 \"retracted\" 或 \"narrowed\"，"
            f"并在 retracted_claim 写明撤回的断言，同时写清 parent_judgment_id。\n"
            f"仅输出 JSON：\n"
            f'{{"new_interpretation": "...", "notes": "...", '
            f'"judgment_action": "created|retained|revised|narrowed|retracted|null", '
            f'"parent_judgment_id": null, "statement": "...", '
            f'"scope_conditions": ["..."], "exceptions": ["..."], '
            f'"retracted_claim": null, "still_endorsed": true}}'
        )

        parsed = self.llm.chat_json(
            messages=[{"role": "user", "content": prompt}],
            temperature=self.temperature,
            max_tokens=self.max_tokens,
            fallback_value=None,
        )
        if not isinstance(parsed, dict):
            raise ECASessionError("LLMReflector 未返回合法的结构化反思 JSON")

        raw_action = parsed.get("judgment_action")
        if raw_action in (None, "", "null", "none"):
            action = None
        elif str(raw_action) in self._VALID_ACTIONS:
            action = str(raw_action)
        else:
            action = None

        parent_id = parsed.get("parent_judgment_id")
        if parent_id in ("", "null", "none"):
            parent_id = None
        if action in ("revised", "narrowed", "retracted") and parent_id is None and active_judgments:
            parent_id = active_judgments[-1].judgment_id

        retracted_claim = parsed.get("retracted_claim")
        if retracted_claim in ("", "null", "none"):
            retracted_claim = None

        return RevisionProposal(
            new_interpretation=str(parsed.get("new_interpretation", "")),
            notes=str(parsed.get("notes", "")),
            judgment_action=action,  # type: ignore[arg-type]
            parent_judgment_id=str(parent_id) if parent_id is not None else None,
            statement=str(parsed.get("statement", "")),
            scope_conditions=tuple(str(x) for x in (parsed.get("scope_conditions") or ())),
            exceptions=tuple(str(x) for x in (parsed.get("exceptions") or ())),
            retracted_claim=str(retracted_claim) if retracted_claim is not None else None,
            still_endorsed=bool(parsed.get("still_endorsed", True)),
        )
