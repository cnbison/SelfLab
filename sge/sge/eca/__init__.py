"""
SGE ECA（External Cognitive Architecture / SGE v2）最小可运行原型。

关联设计：[research/sge-core/SGE-External-Cognitive-Architecture-v0.1.md]
与现有 sge/sge/ v1 实现物理隔离，不修改旧模块接口。
"""

from .schemas import (
    ActionOption,
    ActorRole,
    ControlMode,
    DecisionProposal,
    DecisionRecord,
    EvidenceStatus,
    ExternalEvent,
    HostContextPacket,
    JudgmentAction,
    JudgmentRecord,
    OutcomeRecord,
    RelationRecord,
    RereadingRecord,
    RevisionProposal,
)
from .storage import (
    ECADB,
    ECAStorageError,
    ImmutableRecordError,
    IndividualNotFoundError,
)
from .retriever import (
    ContextualRetriever,
    EpistemicFilter,
    RetrievalResult,
)
from .runtime import (
    ECASession,
    ECASessionError,
    ECASessionLockedError,
    HostContextAssembler,
    HostDeciderProtocol,
    HostReflectorProtocol,
    LLMHostDecider,
    LLMReflector,
)

__all__ = [
    "ActionOption",
    "ActorRole",
    "ControlMode",
    "DecisionProposal",
    "DecisionRecord",
    "EvidenceStatus",
    "ExternalEvent",
    "HostContextPacket",
    "JudgmentAction",
    "JudgmentRecord",
    "OutcomeRecord",
    "RelationRecord",
    "RereadingRecord",
    "RevisionProposal",
    "ECADB",
    "ECAStorageError",
    "ImmutableRecordError",
    "IndividualNotFoundError",
    "ContextualRetriever",
    "EpistemicFilter",
    "RetrievalResult",
    "ECASession",
    "ECASessionError",
    "ECASessionLockedError",
    "HostContextAssembler",
    "HostDeciderProtocol",
    "HostReflectorProtocol",
    "LLMHostDecider",
    "LLMReflector",
]
