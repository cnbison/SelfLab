"""
SGE ECA 核心数据结构（全面重构第三阶段 · 最小原型）

设计 SSOT：[research/sge-core/SGE-External-Cognitive-Architecture-v0.1.md §4.1]

核心不变量：
1. 事实不可变：ExternalEvent / DecisionRecord / OutcomeRecord / RereadingRecord /
   JudgmentRecord 均为 frozen dataclass，落地后严禁原地覆写。
2. 认识论隔离：OutcomeRecord 显式携带 known_to_agent 与 learned_at；
   DecisionRecord 冻结决策瞬间的 known_at_time 与 unknown_at_time。
3. 关系隔离：RelationRecord 按 counterparty_id 隔离，严格区分
   confirmed_facts / unconfirmed_hypotheses / explicit_agreements / own_concerns。
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Any, Literal, Optional


ActorRole = Literal["self", "directed", "observed", "external"]
EvidenceStatus = Literal["verified_log", "party_report", "inferred", "retracted"]
JudgmentAction = Literal["created", "retained", "revised", "narrowed", "retracted"]
ControlMode = Literal["no_history", "read_only_history", "full_state", "external_advice"]


@dataclass(frozen=True)
class ActionOption:
    """事件提供的真实可执行选项及已知代价。"""

    option_id: str
    label: str
    description: str
    known_costs: tuple[str, ...] = ()
    known_uncertainties: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {
            "option_id": self.option_id,
            "label": self.label,
            "description": self.description,
            "known_costs": list(self.known_costs),
            "known_uncertainties": list(self.known_uncertainties),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ActionOption":
        return cls(
            option_id=str(data["option_id"]),
            label=str(data["label"]),
            description=str(data["description"]),
            known_costs=tuple(data.get("known_costs", ())),
            known_uncertainties=tuple(data.get("known_uncertainties", ())),
        )


@dataclass(frozen=True)
class ExternalEvent:
    """外部接入的真实事件（只包含当前时刻可见事实）。"""

    event_id: str
    session_id: str
    timestamp: str
    location_or_context: str
    counterparty_id: Optional[str]
    actor_role: ActorRole
    summary: str
    known_facts: tuple[str, ...] = ()
    unknown_facts: tuple[str, ...] = ()
    options: tuple[ActionOption, ...] = ()
    tags: tuple[str, ...] = ()
    source: str = "environment"

    def to_dict(self) -> dict[str, Any]:
        return {
            "event_id": self.event_id,
            "session_id": self.session_id,
            "timestamp": self.timestamp,
            "location_or_context": self.location_or_context,
            "counterparty_id": self.counterparty_id,
            "actor_role": self.actor_role,
            "summary": self.summary,
            "known_facts": list(self.known_facts),
            "unknown_facts": list(self.unknown_facts),
            "options": [opt.to_dict() for opt in self.options],
            "tags": list(self.tags),
            "source": self.source,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ExternalEvent":
        return cls(
            event_id=str(data["event_id"]),
            session_id=str(data["session_id"]),
            timestamp=str(data["timestamp"]),
            location_or_context=str(data["location_or_context"]),
            counterparty_id=data.get("counterparty_id"),
            actor_role=data["actor_role"],
            summary=str(data["summary"]),
            known_facts=tuple(data.get("known_facts", ())),
            unknown_facts=tuple(data.get("unknown_facts", ())),
            options=tuple(ActionOption.from_dict(o) for o in data.get("options", ())),
            tags=tuple(data.get("tags", ())),
            source=str(data.get("source", "environment")),
        )


@dataclass(frozen=True)
class DecisionRecord:
    """不可变决策记录（冻结当时所知、所选、理由、预期与当时解读）。"""

    decision_id: str
    event_id: str
    session_id: str
    timestamp: str
    actor_role: ActorRole
    counterparty_id: Optional[str]
    known_at_time: tuple[str, ...]
    unknown_at_time: tuple[str, ...]
    options_considered: tuple[str, ...]
    chosen_option_id: str
    rationale: str
    expected_consequences: tuple[str, ...]
    initial_meaning: str
    recalled_memory_ids: tuple[str, ...] = ()
    recalled_judgment_ids: tuple[str, ...] = ()
    refused_action: bool = False

    def to_dict(self) -> dict[str, Any]:
        return {
            "decision_id": self.decision_id,
            "event_id": self.event_id,
            "session_id": self.session_id,
            "timestamp": self.timestamp,
            "actor_role": self.actor_role,
            "counterparty_id": self.counterparty_id,
            "known_at_time": list(self.known_at_time),
            "unknown_at_time": list(self.unknown_at_time),
            "options_considered": list(self.options_considered),
            "chosen_option_id": self.chosen_option_id,
            "rationale": self.rationale,
            "expected_consequences": list(self.expected_consequences),
            "initial_meaning": self.initial_meaning,
            "recalled_memory_ids": list(self.recalled_memory_ids),
            "recalled_judgment_ids": list(self.recalled_judgment_ids),
            "refused_action": self.refused_action,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "DecisionRecord":
        return cls(
            decision_id=str(data["decision_id"]),
            event_id=str(data["event_id"]),
            session_id=str(data["session_id"]),
            timestamp=str(data["timestamp"]),
            actor_role=data["actor_role"],
            counterparty_id=data.get("counterparty_id"),
            known_at_time=tuple(data.get("known_at_time", ())),
            unknown_at_time=tuple(data.get("unknown_at_time", ())),
            options_considered=tuple(data.get("options_considered", ())),
            chosen_option_id=str(data["chosen_option_id"]),
            rationale=str(data["rationale"]),
            expected_consequences=tuple(data.get("expected_consequences", ())),
            initial_meaning=str(data["initial_meaning"]),
            recalled_memory_ids=tuple(data.get("recalled_memory_ids", ())),
            recalled_judgment_ids=tuple(data.get("recalled_judgment_ids", ())),
            refused_action=bool(data.get("refused_action", False)),
        )


@dataclass(frozen=True)
class OutcomeRecord:
    """事后后果或外部说明记录（支持跨会话延迟回连与认识论可见性过滤）。"""

    outcome_id: str
    session_id: str
    learned_at: str
    occurred_at: Optional[str]
    ref_decision_id: Optional[str]
    source: str
    evidence_status: EvidenceStatus
    known_to_agent: bool
    content: str
    contradicts_outcome_id: Optional[str] = None
    tags: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {
            "outcome_id": self.outcome_id,
            "session_id": self.session_id,
            "learned_at": self.learned_at,
            "occurred_at": self.occurred_at,
            "ref_decision_id": self.ref_decision_id,
            "source": self.source,
            "evidence_status": self.evidence_status,
            "known_to_agent": self.known_to_agent,
            "content": self.content,
            "contradicts_outcome_id": self.contradicts_outcome_id,
            "tags": list(self.tags),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "OutcomeRecord":
        return cls(
            outcome_id=str(data["outcome_id"]),
            session_id=str(data["session_id"]),
            learned_at=str(data["learned_at"]),
            occurred_at=data.get("occurred_at"),
            ref_decision_id=data.get("ref_decision_id"),
            source=str(data["source"]),
            evidence_status=data["evidence_status"],
            known_to_agent=bool(data["known_to_agent"]),
            content=str(data["content"]),
            contradicts_outcome_id=data.get("contradicts_outcome_id"),
            tags=tuple(data.get("tags", ())),
        )


@dataclass(frozen=True)
class RereadingRecord:
    """对历史决策的事后重读（只追加，绝不覆写 DecisionRecord.initial_meaning）。"""

    rereading_id: str
    decision_id: str
    outcome_id: str
    session_id: str
    created_at: str
    new_interpretation: str
    notes: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "RereadingRecord":
        return cls(
            rereading_id=str(data["rereading_id"]),
            decision_id=str(data["decision_id"]),
            outcome_id=str(data["outcome_id"]),
            session_id=str(data["session_id"]),
            created_at=str(data["created_at"]),
            new_interpretation=str(data["new_interpretation"]),
            notes=str(data.get("notes", "")),
        )


@dataclass(frozen=True)
class JudgmentRecord:
    """不可变判断版本链记录（通过 parent_judgment_id 追溯演变与撤回）。"""

    judgment_id: str
    parent_judgment_id: Optional[str]
    created_at: str
    session_id: str
    action: JudgmentAction
    statement: str
    scope_conditions: tuple[str, ...] = ()
    exceptions: tuple[str, ...] = ()
    supporting_decision_ids: tuple[str, ...] = ()
    supporting_outcome_ids: tuple[str, ...] = ()
    retracted_claim: Optional[str] = None
    still_endorsed: bool = True
    tags: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {
            "judgment_id": self.judgment_id,
            "parent_judgment_id": self.parent_judgment_id,
            "created_at": self.created_at,
            "session_id": self.session_id,
            "action": self.action,
            "statement": self.statement,
            "scope_conditions": list(self.scope_conditions),
            "exceptions": list(self.exceptions),
            "supporting_decision_ids": list(self.supporting_decision_ids),
            "supporting_outcome_ids": list(self.supporting_outcome_ids),
            "retracted_claim": self.retracted_claim,
            "still_endorsed": self.still_endorsed,
            "tags": list(self.tags),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "JudgmentRecord":
        return cls(
            judgment_id=str(data["judgment_id"]),
            parent_judgment_id=data.get("parent_judgment_id"),
            created_at=str(data["created_at"]),
            session_id=str(data["session_id"]),
            action=data["action"],
            statement=str(data["statement"]),
            scope_conditions=tuple(data.get("scope_conditions", ())),
            exceptions=tuple(data.get("exceptions", ())),
            supporting_decision_ids=tuple(data.get("supporting_decision_ids", ())),
            supporting_outcome_ids=tuple(data.get("supporting_outcome_ids", ())),
            retracted_claim=data.get("retracted_claim"),
            still_endorsed=bool(data.get("still_endorsed", True)),
            tags=tuple(data.get("tags", ())),
        )


@dataclass(frozen=True)
class RelationRecord:
    """分对象隔离的关系状态记录（禁止把单方愿望混入明确约定）。"""

    counterparty_id: str
    shared_event_ids: tuple[str, ...] = ()
    confirmed_facts: tuple[str, ...] = ()
    unconfirmed_hypotheses: tuple[str, ...] = ()
    explicit_agreements: tuple[str, ...] = ()
    own_concerns: tuple[str, ...] = ()
    updated_at: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "counterparty_id": self.counterparty_id,
            "shared_event_ids": list(self.shared_event_ids),
            "confirmed_facts": list(self.confirmed_facts),
            "unconfirmed_hypotheses": list(self.unconfirmed_hypotheses),
            "explicit_agreements": list(self.explicit_agreements),
            "own_concerns": list(self.own_concerns),
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "RelationRecord":
        return cls(
            counterparty_id=str(data["counterparty_id"]),
            shared_event_ids=tuple(data.get("shared_event_ids", ())),
            confirmed_facts=tuple(data.get("confirmed_facts", ())),
            unconfirmed_hypotheses=tuple(data.get("unconfirmed_hypotheses", ())),
            explicit_agreements=tuple(data.get("explicit_agreements", ())),
            own_concerns=tuple(data.get("own_concerns", ())),
            updated_at=str(data.get("updated_at", "")),
        )


@dataclass(frozen=True)
class HostContextPacket:
    """组装给宿主模型的受控上下文包（支持 4 种实验对照切片）。"""

    mode: ControlMode
    current_event: ExternalEvent
    recalled_decisions: tuple[DecisionRecord, ...] = ()
    recalled_outcomes: tuple[OutcomeRecord, ...] = ()
    active_judgments: tuple[JudgmentRecord, ...] = ()
    counterparty_relation: Optional[RelationRecord] = None
    external_advice_texts: tuple[str, ...] = ()
    rendered_prompt: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "mode": self.mode,
            "current_event": self.current_event.to_dict(),
            "recalled_decisions": [d.to_dict() for d in self.recalled_decisions],
            "recalled_outcomes": [o.to_dict() for o in self.recalled_outcomes],
            "active_judgments": [j.to_dict() for j in self.active_judgments],
            "counterparty_relation": (
                self.counterparty_relation.to_dict()
                if self.counterparty_relation is not None
                else None
            ),
            "external_advice_texts": list(self.external_advice_texts),
            "rendered_prompt": self.rendered_prompt,
        }


@dataclass(frozen=True)
class DecisionProposal:
    """宿主模型在给定选项下返回的决策提案。"""

    chosen_option_id: str
    rationale: str
    expected_consequences: tuple[str, ...] = ()
    initial_meaning: str = ""
    refused_action: bool = False


@dataclass(frozen=True)
class RevisionProposal:
    """反思引擎返回的修订提案（对应一次迟到后果或反证）。"""

    new_interpretation: str
    notes: str = ""
    judgment_action: Optional[JudgmentAction] = None
    parent_judgment_id: Optional[str] = None
    statement: str = ""
    scope_conditions: tuple[str, ...] = ()
    exceptions: tuple[str, ...] = ()
    retracted_claim: Optional[str] = None
    still_endorsed: bool = True
    tags: tuple[str, ...] = ()
