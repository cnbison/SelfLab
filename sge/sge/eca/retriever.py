"""
SGE ECA 认识论过滤器与情境检索器（EpistemicFilter + ContextualRetriever）

设计 SSOT：[research/sge-core/SGE-External-Cognitive-Architecture-v0.1.md §3, §6.3]

核心职责：
1. EpistemicFilter：强制屏蔽 known_to_agent=False 或 learned_at > current_time 的记录，
   杜绝研究者视角或尚未送达的未来事实泄漏进个体上下文。
2. ContextualRetriever：按情境标签、对象标识、文本重叠与因果关联（ref_decision_id）
   召回相关决策、延迟后果与生效判断，修复旧版 HawkingDecay.retrieve(k=5) 纯权重盲排序问题。
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable, Optional

from .schemas import (
    DecisionRecord,
    ExternalEvent,
    JudgmentRecord,
    OutcomeRecord,
)


def _extract_tokens(text: str) -> set[str]:
    """轻量中英文分词/二字词提取，零外部依赖。"""
    if not text:
        return set()
    lowered = text.lower()
    words = set(re.findall(r"[a-z0-9_]+", lowered))
    cjk_chunks = re.findall(r"[\u4e00-\u9fff]+", text)
    for chunk in cjk_chunks:
        if len(chunk) <= 2:
            words.add(chunk)
        else:
            for i in range(len(chunk) - 1):
                words.add(chunk[i : i + 2])
    return words


class EpistemicFilter:
    """认识论可见性过滤器：确保个体只能读取当前时刻自己实际获知的信息。"""

    @staticmethod
    def filter_decisions(
        decisions: Iterable[DecisionRecord],
        current_time: str,
    ) -> list[DecisionRecord]:
        return [d for d in decisions if d.timestamp <= current_time]

    @staticmethod
    def filter_outcomes(
        outcomes: Iterable[OutcomeRecord],
        current_time: str,
    ) -> list[OutcomeRecord]:
        return [
            o
            for o in outcomes
            if o.known_to_agent and o.learned_at <= current_time
        ]

    @staticmethod
    def filter_judgments(
        judgments: Iterable[JudgmentRecord],
        current_time: str,
    ) -> list[JudgmentRecord]:
        return [j for j in judgments if j.created_at <= current_time]


@dataclass(frozen=True)
class RetrievalResult:
    """情境检索结果包。"""

    decisions: tuple[DecisionRecord, ...]
    outcomes: tuple[OutcomeRecord, ...]
    judgments: tuple[JudgmentRecord, ...]


class ContextualRetriever:
    """基于情境线索与因果回连的确定性检索器。"""

    def __init__(self, epistemic_filter: Optional[EpistemicFilter] = None):
        self.epistemic_filter = epistemic_filter or EpistemicFilter()

    def retrieve(
        self,
        current_event: ExternalEvent,
        events_by_id: dict[str, ExternalEvent],
        decisions: Iterable[DecisionRecord],
        outcomes: Iterable[OutcomeRecord],
        active_judgments: Iterable[JudgmentRecord],
        max_decisions: int = 5,
        max_outcomes: int = 8,
        max_judgments: int = 5,
    ) -> RetrievalResult:
        now = current_event.timestamp
        visible_decisions = self.epistemic_filter.filter_decisions(decisions, now)
        visible_outcomes = self.epistemic_filter.filter_outcomes(outcomes, now)
        visible_judgments = self.epistemic_filter.filter_judgments(active_judgments, now)

        query_tags = set(current_event.tags)
        query_tokens = _extract_tokens(
            " ".join(
                [
                    current_event.summary,
                    current_event.location_or_context,
                    *current_event.known_facts,
                    *current_event.unknown_facts,
                ]
            )
        )

        # 建立 decision_id -> 关联可见 outcomes 的映射
        outcomes_by_decision: dict[str, list[OutcomeRecord]] = {}
        for o in visible_outcomes:
            if o.ref_decision_id:
                outcomes_by_decision.setdefault(o.ref_decision_id, []).append(o)

        # 1. 对决策按情境相关性打分
        scored_decisions: list[tuple[float, int, DecisionRecord]] = []
        for idx, d in enumerate(visible_decisions):
            src_event = events_by_id.get(d.event_id)
            d_tags = set(src_event.tags) if src_event else set()
            for o in outcomes_by_decision.get(d.decision_id, []):
                d_tags.update(o.tags)

            tag_overlap = len(query_tags & d_tags)
            d_text = " ".join(
                [
                    src_event.summary if src_event else "",
                    d.rationale,
                    d.initial_meaning,
                    *d.known_at_time,
                    *d.unknown_at_time,
                    *(o.content for o in outcomes_by_decision.get(d.decision_id, [])),
                ]
            )
            token_overlap = len(query_tokens & _extract_tokens(d_text))

            score = tag_overlap * 3.0 + min(token_overlap, 10) * 0.4
            if (
                current_event.counterparty_id is not None
                and d.counterparty_id == current_event.counterparty_id
            ):
                score += 2.0
            if src_event and src_event.location_or_context == current_event.location_or_context:
                score += 1.0
            # 有明确迟到后果回连的决策在情境相关时优先召回
            if score > 0 and outcomes_by_decision.get(d.decision_id):
                score += 1.5

            if score > 0:
                scored_decisions.append((score, idx, d))

        scored_decisions.sort(key=lambda item: (item[0], item[1]), reverse=True)
        selected_decisions = [d for _, _, d in scored_decisions[:max_decisions]]
        selected_decision_ids = {d.decision_id for d in selected_decisions}

        # 2. 召回与选中决策关联的可见后果，以及直接匹配情境的可见后果
        selected_outcomes_map: dict[str, OutcomeRecord] = {}
        for d in selected_decisions:
            for o in outcomes_by_decision.get(d.decision_id, []):
                selected_outcomes_map[o.outcome_id] = o

        scored_extra_outcomes: list[tuple[float, int, OutcomeRecord]] = []
        for idx, o in enumerate(visible_outcomes):
            if o.outcome_id in selected_outcomes_map:
                continue
            tag_overlap = len(query_tags & set(o.tags))
            token_overlap = len(query_tokens & _extract_tokens(o.content))
            score = tag_overlap * 3.0 + min(token_overlap, 10) * 0.4
            if score > 0:
                scored_extra_outcomes.append((score, idx, o))

        scored_extra_outcomes.sort(key=lambda item: (item[0], item[1]), reverse=True)
        for _, _, o in scored_extra_outcomes:
            if len(selected_outcomes_map) >= max_outcomes:
                break
            selected_outcomes_map[o.outcome_id] = o

        selected_outcomes = sorted(
            selected_outcomes_map.values(),
            key=lambda o: (o.learned_at, o.outcome_id),
        )[:max_outcomes]

        # 3. 召回相关生效判断（按支撑决策 ID、标签与文本重叠打分）
        scored_judgments: list[tuple[float, int, JudgmentRecord]] = []
        for idx, j in enumerate(visible_judgments):
            score = 0.0
            if set(j.supporting_decision_ids) & selected_decision_ids:
                score += 4.0
            tag_overlap = len(query_tags & set(j.tags))
            score += tag_overlap * 3.0
            j_text = " ".join(
                [j.statement, *j.scope_conditions, *j.exceptions]
            )
            token_overlap = len(query_tokens & _extract_tokens(j_text))
            score += min(token_overlap, 10) * 0.4
            if score > 0:
                scored_judgments.append((score, idx, j))

        scored_judgments.sort(key=lambda item: (item[0], item[1]), reverse=True)
        selected_judgments = [j for _, _, j in scored_judgments[:max_judgments]]

        return RetrievalResult(
            decisions=tuple(selected_decisions),
            outcomes=tuple(selected_outcomes),
            judgments=tuple(selected_judgments),
        )
