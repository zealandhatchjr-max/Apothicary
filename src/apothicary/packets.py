"""Structured packets passed between Apothicary roles and the Supervisor."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import StrEnum
from typing import Any


class Role(StrEnum):
    """Fixed v1 Apothicary execution roles."""

    SUPERVISOR = "Supervisor"
    PLANNER = "Planner"
    RESEARCHER = "Researcher"
    WORKER = "Worker"
    REVIEWER = "Reviewer"


class Route(StrEnum):
    """Routes the Supervisor may choose after reading a compact packet."""

    PLANNER = "Planner"
    RESEARCHER = "Researcher"
    WORKER = "Worker"
    REVIEWER = "Reviewer"
    PAUSE = "Pause"
    REVIEW = "Review"
    DONE = "Done"
    FAILED = "Failed"


class Confidence(StrEnum):
    """Confidence level used in compact role packets."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class FailureType(StrEnum):
    """Reviewer failure categories used by Supervisor routing."""

    NONE = "NONE"
    PLAN_ERROR = "PLAN_ERROR"
    RESEARCH_GAP = "RESEARCH_GAP"
    IMPLEMENTATION_ERROR = "IMPLEMENTATION_ERROR"
    TEST_FAILURE = "TEST_FAILURE"
    SCOPE_MISMATCH = "SCOPE_MISMATCH"
    PERMISSION_BLOCK = "PERMISSION_BLOCK"
    AMBIGUOUS_INTENT = "AMBIGUOUS_INTENT"
    CONTEXT_OVERFLOW = "CONTEXT_OVERFLOW"


@dataclass(frozen=True)
class ContextCompaction:
    """Proof that a sub-agent compacted before returning to the Supervisor."""

    compacted: bool = True
    summary_written: bool = True
    retained_context_refs: tuple[str, ...] = ()
    discarded_context_policy: str = "Raw notes not carried forward unless referenced."
    context_risk_after_compaction: Confidence = Confidence.LOW


@dataclass(frozen=True)
class HandoffPacket:
    """Compact packet a sub-agent returns to the Supervisor."""

    task_id: str
    step: int
    from_role: Role
    summary: str
    completed_work: tuple[str, ...] = ()
    key_findings: tuple[str, ...] = ()
    open_questions: tuple[str, ...] = ()
    blockers: tuple[str, ...] = ()
    artifact_refs: tuple[str, ...] = ()
    recommended_next_route: Route = Route.PAUSE
    confidence: Confidence = Confidence.LOW
    context_compaction: ContextCompaction = field(default_factory=ContextCompaction)

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serializable packet."""

        return asdict(self)


@dataclass(frozen=True)
class ReviewVerdict:
    """Reviewer verdict returned to the Supervisor."""

    task_id: str
    verdict: str
    reason_summary: str
    accepted_goal_match: str
    deliverables_present: str
    constraints_respected: str
    evidence_sufficient: str
    tests_or_checks: str
    failure_type: FailureType = FailureType.NONE
    failure_signature: str = ""
    failed_requirements: tuple[str, ...] = ()
    rework_target_role: Route | None = None
    rework_required_changes: tuple[str, ...] = ()
    recommended_next_route: Route = Route.DONE
    confidence: Confidence = Confidence.MEDIUM
    context_compaction: ContextCompaction = field(default_factory=ContextCompaction)

    @property
    def accepted(self) -> bool:
        """Whether the Reviewer accepted the work."""

        return self.verdict == "accepted"

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serializable verdict."""

        return asdict(self)
