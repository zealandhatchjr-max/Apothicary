"""TaskForceAI integration contracts for the Apothicary worker."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol

from apothicary.capabilities import CapabilitySnapshot
from apothicary.packets import Route


APOTHICARY_AGENT_NAME = "Apothicary"


@dataclass(frozen=True)
class TaskClaim:
    """A TaskForceAI task claimed by Apothicary."""

    task_id: str
    assigned_agent: str
    status: str
    markdown: str
    workspace: str
    requires_human_review: bool = False
    capabilities: CapabilitySnapshot = field(default_factory=CapabilitySnapshot)
    resume_route: Route | None = None
    reviewer_rejection_count: int = 0

    def validate_for_apothicary(self) -> None:
        """Enforce Apothicary claim boundaries."""

        if self.assigned_agent != APOTHICARY_AGENT_NAME:
            raise ValueError("Apothicary can only claim tasks assigned to Apothicary")
        if self.status != "Ready":
            raise ValueError("Apothicary can only start tasks marked Ready")
        if not self.markdown.strip():
            raise ValueError("Apothicary requires Winston's accepted markdown task brief")


class TaskForceClient(Protocol):
    """Minimal TaskForceAI client contract used by the worker."""

    def claim_ready_task(self) -> TaskClaim | None:
        """Claim the next Ready task assigned to Apothicary."""

    def write_update(self, task_id: str, message: str) -> None:
        """Write a human-readable Mission Control task update."""

    def write_progress(self, task_id: str, phase: str, message: str) -> None:
        """Write structured run progress."""

    def complete_task(self, task_id: str, status: str, summary: str) -> None:
        """Set final status for a task through TaskForceAI."""


@dataclass
class InMemoryTaskForceClient:
    """Deterministic local TaskForceAI test double."""

    claims: list[TaskClaim] = field(default_factory=list)
    updates: list[tuple[str, str]] = field(default_factory=list)
    progress: list[tuple[str, str, str]] = field(default_factory=list)
    completions: list[tuple[str, str, str]] = field(default_factory=list)

    def claim_ready_task(self) -> TaskClaim | None:
        while self.claims:
            claim = self.claims.pop(0)
            claim.validate_for_apothicary()
            return claim
        return None

    def write_update(self, task_id: str, message: str) -> None:
        self.updates.append((task_id, message))

    def write_progress(self, task_id: str, phase: str, message: str) -> None:
        self.progress.append((task_id, phase, message))

    def complete_task(self, task_id: str, status: str, summary: str) -> None:
        self.completions.append((task_id, status, summary))
