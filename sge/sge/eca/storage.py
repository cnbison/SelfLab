"""
SGE ECA 持久化存储层（ECADB）

复用 TwinStateDB 的 SQLite WAL + 外键 + 参数化查询规范，去学生化为通用的
individual_id，严格执行“事实只追加、判断版本链、关系分对象隔离”。

表结构（7 张表）：
1. individuals        — 个体注册表
2. episodic_events    — 只追加原始事件账本
3. decisions          — 只追加不可变决策记录
4. outcomes           — 只追加后果/外部说明（含 known_to_agent 与 learned_at）
5. rereadings         — 只追加事后重读记录（绝不覆盖 decisions.initial_meaning）
6. judgments          — 只追加判断版本链（通过 parent_judgment_id 链接）
7. relations          — 按 (individual_id, counterparty_id) 隔离的关系档案
"""

from __future__ import annotations

import json
import sqlite3
from typing import Optional

from .schemas import (
    DecisionRecord,
    ExternalEvent,
    JudgmentRecord,
    OutcomeRecord,
    RelationRecord,
    RereadingRecord,
)


class ECAStorageError(Exception):
    """ECA 存储层异常基类。"""


class IndividualNotFoundError(ECAStorageError):
    """个体未注册。"""


class ImmutableRecordError(ECAStorageError):
    """试图覆写已落盘的不可变账本记录。"""


class ECADB:
    """外置认知架构 SQLite 持久化层。"""

    def __init__(self, db_path: str = ":memory:", wal: bool = True):
        self.db_path = db_path
        self._closed = False
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys=ON")
        if wal and db_path != ":memory:":
            self.conn.execute("PRAGMA journal_mode=WAL")
            self.conn.execute("PRAGMA synchronous=NORMAL")
        self._init_schema()

    def __enter__(self) -> "ECADB":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.close()

    def close(self) -> None:
        if not self._closed:
            self.conn.close()
            self._closed = True

    def _init_schema(self) -> None:
        with self.conn:
            self.conn.execute(
                """
                CREATE TABLE IF NOT EXISTS individuals (
                    individual_id TEXT PRIMARY KEY,
                    name TEXT,
                    metadata_json TEXT NOT NULL DEFAULT '{}',
                    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            self.conn.execute(
                """
                CREATE TABLE IF NOT EXISTS episodic_events (
                    event_id TEXT PRIMARY KEY,
                    individual_id TEXT NOT NULL,
                    session_id TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    location_or_context TEXT NOT NULL,
                    counterparty_id TEXT,
                    actor_role TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    FOREIGN KEY(individual_id) REFERENCES individuals(individual_id)
                )
                """
            )
            self.conn.execute(
                """
                CREATE TABLE IF NOT EXISTS decisions (
                    decision_id TEXT PRIMARY KEY,
                    individual_id TEXT NOT NULL,
                    event_id TEXT NOT NULL,
                    session_id TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    actor_role TEXT NOT NULL,
                    counterparty_id TEXT,
                    chosen_option_id TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    FOREIGN KEY(individual_id) REFERENCES individuals(individual_id),
                    FOREIGN KEY(event_id) REFERENCES episodic_events(event_id)
                )
                """
            )
            self.conn.execute(
                """
                CREATE TABLE IF NOT EXISTS outcomes (
                    outcome_id TEXT PRIMARY KEY,
                    individual_id TEXT NOT NULL,
                    session_id TEXT NOT NULL,
                    learned_at TEXT NOT NULL,
                    ref_decision_id TEXT,
                    evidence_status TEXT NOT NULL,
                    known_to_agent INTEGER NOT NULL,
                    payload_json TEXT NOT NULL,
                    FOREIGN KEY(individual_id) REFERENCES individuals(individual_id)
                )
                """
            )
            self.conn.execute(
                """
                CREATE TABLE IF NOT EXISTS rereadings (
                    rereading_id TEXT PRIMARY KEY,
                    individual_id TEXT NOT NULL,
                    decision_id TEXT NOT NULL,
                    outcome_id TEXT NOT NULL,
                    session_id TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    FOREIGN KEY(individual_id) REFERENCES individuals(individual_id),
                    FOREIGN KEY(decision_id) REFERENCES decisions(decision_id),
                    FOREIGN KEY(outcome_id) REFERENCES outcomes(outcome_id)
                )
                """
            )
            self.conn.execute(
                """
                CREATE TABLE IF NOT EXISTS judgments (
                    judgment_id TEXT PRIMARY KEY,
                    individual_id TEXT NOT NULL,
                    parent_judgment_id TEXT,
                    session_id TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    action TEXT NOT NULL,
                    still_endorsed INTEGER NOT NULL,
                    payload_json TEXT NOT NULL,
                    FOREIGN KEY(individual_id) REFERENCES individuals(individual_id)
                )
                """
            )
            self.conn.execute(
                """
                CREATE TABLE IF NOT EXISTS relations (
                    individual_id TEXT NOT NULL,
                    counterparty_id TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    PRIMARY KEY(individual_id, counterparty_id),
                    FOREIGN KEY(individual_id) REFERENCES individuals(individual_id)
                )
                """
            )
            self.conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_eca_events_ind_ts "
                "ON episodic_events(individual_id, timestamp)"
            )
            self.conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_eca_decisions_ind_ts "
                "ON decisions(individual_id, timestamp)"
            )
            self.conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_eca_outcomes_ind_ref "
                "ON outcomes(individual_id, ref_decision_id)"
            )
            self.conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_eca_judgments_ind_ts "
                "ON judgments(individual_id, created_at)"
            )

    # ── 个体管理 ──

    def create_individual(
        self,
        individual_id: str,
        name: Optional[str] = None,
        metadata: Optional[dict] = None,
    ) -> None:
        with self.conn:
            self.conn.execute(
                """
                INSERT INTO individuals(individual_id, name, metadata_json)
                VALUES (?, ?, ?)
                """,
                (individual_id, name, json.dumps(metadata or {}, ensure_ascii=False)),
            )

    def individual_exists(self, individual_id: str) -> bool:
        row = self.conn.execute(
            "SELECT 1 FROM individuals WHERE individual_id = ?",
            (individual_id,),
        ).fetchone()
        return row is not None

    def _require_individual(self, individual_id: str) -> None:
        if not self.individual_exists(individual_id):
            raise IndividualNotFoundError(
                f"individual_id '{individual_id}' 未注册，请先调用 create_individual()"
            )

    # ── 只追加账本写入 ──

    def append_event(self, individual_id: str, event: ExternalEvent) -> None:
        self._require_individual(individual_id)
        try:
            with self.conn:
                self.conn.execute(
                    """
                    INSERT INTO episodic_events(
                        event_id, individual_id, session_id, timestamp,
                        location_or_context, counterparty_id, actor_role, payload_json
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        event.event_id,
                        individual_id,
                        event.session_id,
                        event.timestamp,
                        event.location_or_context,
                        event.counterparty_id,
                        event.actor_role,
                        json.dumps(event.to_dict(), ensure_ascii=False),
                    ),
                )
        except sqlite3.IntegrityError as exc:
            raise ImmutableRecordError(
                f"事件 '{event.event_id}' 已存在，不可覆写: {exc}"
            ) from exc

    def append_decision(self, individual_id: str, decision: DecisionRecord) -> None:
        self._require_individual(individual_id)
        try:
            with self.conn:
                self.conn.execute(
                    """
                    INSERT INTO decisions(
                        decision_id, individual_id, event_id, session_id, timestamp,
                        actor_role, counterparty_id, chosen_option_id, payload_json
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        decision.decision_id,
                        individual_id,
                        decision.event_id,
                        decision.session_id,
                        decision.timestamp,
                        decision.actor_role,
                        decision.counterparty_id,
                        decision.chosen_option_id,
                        json.dumps(decision.to_dict(), ensure_ascii=False),
                    ),
                )
        except sqlite3.IntegrityError as exc:
            raise ImmutableRecordError(
                f"决策 '{decision.decision_id}' 已存在或关联事件无效，不可覆写: {exc}"
            ) from exc

    def append_outcome(self, individual_id: str, outcome: OutcomeRecord) -> None:
        self._require_individual(individual_id)
        try:
            with self.conn:
                self.conn.execute(
                    """
                    INSERT INTO outcomes(
                        outcome_id, individual_id, session_id, learned_at,
                        ref_decision_id, evidence_status, known_to_agent, payload_json
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        outcome.outcome_id,
                        individual_id,
                        outcome.session_id,
                        outcome.learned_at,
                        outcome.ref_decision_id,
                        outcome.evidence_status,
                        1 if outcome.known_to_agent else 0,
                        json.dumps(outcome.to_dict(), ensure_ascii=False),
                    ),
                )
        except sqlite3.IntegrityError as exc:
            raise ImmutableRecordError(
                f"后果 '{outcome.outcome_id}' 已存在，不可覆写: {exc}"
            ) from exc

    def append_rereading(self, individual_id: str, rereading: RereadingRecord) -> None:
        self._require_individual(individual_id)
        try:
            with self.conn:
                self.conn.execute(
                    """
                    INSERT INTO rereadings(
                        rereading_id, individual_id, decision_id, outcome_id,
                        session_id, created_at, payload_json
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        rereading.rereading_id,
                        individual_id,
                        rereading.decision_id,
                        rereading.outcome_id,
                        rereading.session_id,
                        rereading.created_at,
                        json.dumps(rereading.to_dict(), ensure_ascii=False),
                    ),
                )
        except sqlite3.IntegrityError as exc:
            raise ImmutableRecordError(
                f"重读 '{rereading.rereading_id}' 已存在，不可覆写: {exc}"
            ) from exc

    def append_judgment(self, individual_id: str, judgment: JudgmentRecord) -> None:
        self._require_individual(individual_id)
        try:
            with self.conn:
                self.conn.execute(
                    """
                    INSERT INTO judgments(
                        judgment_id, individual_id, parent_judgment_id, session_id,
                        created_at, action, still_endorsed, payload_json
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        judgment.judgment_id,
                        individual_id,
                        judgment.parent_judgment_id,
                        judgment.session_id,
                        judgment.created_at,
                        judgment.action,
                        1 if judgment.still_endorsed else 0,
                        json.dumps(judgment.to_dict(), ensure_ascii=False),
                    ),
                )
        except sqlite3.IntegrityError as exc:
            raise ImmutableRecordError(
                f"判断 '{judgment.judgment_id}' 已存在，不可覆写: {exc}"
            ) from exc

    def upsert_relation(self, individual_id: str, relation: RelationRecord) -> None:
        self._require_individual(individual_id)
        with self.conn:
            self.conn.execute(
                """
                INSERT INTO relations(individual_id, counterparty_id, updated_at, payload_json)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(individual_id, counterparty_id) DO UPDATE SET
                    updated_at = excluded.updated_at,
                    payload_json = excluded.payload_json
                """,
                (
                    individual_id,
                    relation.counterparty_id,
                    relation.updated_at,
                    json.dumps(relation.to_dict(), ensure_ascii=False),
                ),
            )

    # ── 查询与恢复 ──

    def list_events(self, individual_id: str) -> list[ExternalEvent]:
        rows = self.conn.execute(
            "SELECT payload_json FROM episodic_events WHERE individual_id = ? ORDER BY rowid ASC",
            (individual_id,),
        ).fetchall()
        return [ExternalEvent.from_dict(json.loads(r["payload_json"])) for r in rows]

    def get_event(self, individual_id: str, event_id: str) -> Optional[ExternalEvent]:
        row = self.conn.execute(
            "SELECT payload_json FROM episodic_events WHERE individual_id = ? AND event_id = ?",
            (individual_id, event_id),
        ).fetchone()
        return ExternalEvent.from_dict(json.loads(row["payload_json"])) if row else None

    def list_decisions(self, individual_id: str) -> list[DecisionRecord]:
        rows = self.conn.execute(
            "SELECT payload_json FROM decisions WHERE individual_id = ? ORDER BY rowid ASC",
            (individual_id,),
        ).fetchall()
        return [DecisionRecord.from_dict(json.loads(r["payload_json"])) for r in rows]

    def get_decision(self, individual_id: str, decision_id: str) -> Optional[DecisionRecord]:
        row = self.conn.execute(
            "SELECT payload_json FROM decisions WHERE individual_id = ? AND decision_id = ?",
            (individual_id, decision_id),
        ).fetchone()
        return DecisionRecord.from_dict(json.loads(row["payload_json"])) if row else None

    def list_outcomes(self, individual_id: str) -> list[OutcomeRecord]:
        rows = self.conn.execute(
            "SELECT payload_json FROM outcomes WHERE individual_id = ? ORDER BY rowid ASC",
            (individual_id,),
        ).fetchall()
        return [OutcomeRecord.from_dict(json.loads(r["payload_json"])) for r in rows]

    def get_outcome(self, individual_id: str, outcome_id: str) -> Optional[OutcomeRecord]:
        row = self.conn.execute(
            "SELECT payload_json FROM outcomes WHERE individual_id = ? AND outcome_id = ?",
            (individual_id, outcome_id),
        ).fetchone()
        return OutcomeRecord.from_dict(json.loads(row["payload_json"])) if row else None

    def list_rereadings(
        self, individual_id: str, decision_id: Optional[str] = None
    ) -> list[RereadingRecord]:
        if decision_id is None:
            rows = self.conn.execute(
                "SELECT payload_json FROM rereadings WHERE individual_id = ? ORDER BY rowid ASC",
                (individual_id,),
            ).fetchall()
        else:
            rows = self.conn.execute(
                """
                SELECT payload_json FROM rereadings
                WHERE individual_id = ? AND decision_id = ?
                ORDER BY rowid ASC
                """,
                (individual_id, decision_id),
            ).fetchall()
        return [RereadingRecord.from_dict(json.loads(r["payload_json"])) for r in rows]

    def list_judgments(self, individual_id: str) -> list[JudgmentRecord]:
        rows = self.conn.execute(
            "SELECT payload_json FROM judgments WHERE individual_id = ? ORDER BY rowid ASC",
            (individual_id,),
        ).fetchall()
        return [JudgmentRecord.from_dict(json.loads(r["payload_json"])) for r in rows]

    def list_active_judgments(self, individual_id: str) -> list[JudgmentRecord]:
        """返回判断版本链的叶子节点（未被子版本取代的最新判断）。"""
        all_judgments = self.list_judgments(individual_id)
        superseded_ids = {
            j.parent_judgment_id for j in all_judgments if j.parent_judgment_id is not None
        }
        return [j for j in all_judgments if j.judgment_id not in superseded_ids]

    def get_relation(
        self, individual_id: str, counterparty_id: str
    ) -> Optional[RelationRecord]:
        row = self.conn.execute(
            """
            SELECT payload_json FROM relations
            WHERE individual_id = ? AND counterparty_id = ?
            """,
            (individual_id, counterparty_id),
        ).fetchone()
        return RelationRecord.from_dict(json.loads(row["payload_json"])) if row else None

    def list_relations(self, individual_id: str) -> list[RelationRecord]:
        rows = self.conn.execute(
            "SELECT payload_json FROM relations WHERE individual_id = ? ORDER BY counterparty_id ASC",
            (individual_id,),
        ).fetchall()
        return [RelationRecord.from_dict(json.loads(r["payload_json"])) for r in rows]
