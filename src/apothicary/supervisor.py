"""Custom Apothicary supervisor loop."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from apothicary.artifacts import ArtifactWorkspace
from apothicary.packets import HandoffPacket, Role, Route
from apothicary.roles import PlannerRole, ResearcherRole, ReviewerRole, RoleContext, WorkerRole
from apothicary.skills import default_skills_for
from apothicary.taskforce import TaskClaim, TaskForceClient


MAX_REVIEWER_REJECTIONS = 20


@dataclass
class SupervisorState:
    """Compact active run state intended for TaskForceAI DB persistence."""

    task_id: str
    current_route: Route = Route.PLANNER
    step: int = 0
    reviewer_rejection_count: int = 0
    failure_signatures: dict[str, int] = field(default_factory=dict)
    material_progress: list[str] = field(default_factory=list)
    terminal_status: str | None = None
    resume_marker: str | None = None


@dataclass(frozen=True)
class SupervisorResult:
    """Final result returned after a supervised run."""

    task_id: str
    status: str
    summary: str
    state: SupervisorState
    packets: tuple[HandoffPacket, ...]


class ApothicarySupervisor:
    """Routes fixed Apothicary roles using compact packets only."""

    def __init__(self) -> None:
        self.planner = PlannerRole()
        self.researcher = ResearcherRole()
        self.worker = WorkerRole()
        self.reviewer = ReviewerRole()

    def run_claim(self, claim: TaskClaim) -> SupervisorResult:
        """Run one already-validated TaskForceAI claim."""

        claim.validate_for_apothicary()
        workspace = ArtifactWorkspace(Path(claim.workspace), claim.task_id)
        workspace.ensure()
        workspace.write_text("accepted-backbrief.md", claim.markdown)
        workspace.write_json(
            "supervisor/assigned-skills.json",
            {
                "task_id": claim.task_id,
                "role": Role.SUPERVISOR.value,
                "skills": [skill.to_dict() for skill in default_skills_for(Role.SUPERVISOR)],
                "policy": "Supervisor uses only compact packets and routes work; sub-agents may request more skills.",
            },
        )

        state = SupervisorState(
            task_id=claim.task_id,
            current_route=claim.resume_route or Route.PLANNER,
            reviewer_rejection_count=claim.reviewer_rejection_count,
        )
        packets: list[HandoffPacket] = []
        forced_review_defect: str | None = _extract_marker(claim.markdown, "Force-Review-Defect:")

        while state.terminal_status is None:
            state.step += 1
            context = RoleContext(
                task_id=claim.task_id,
                markdown=claim.markdown,
                workspace=workspace,
                capabilities=claim.capabilities,
                step=state.step,
                requires_human_review=claim.requires_human_review,
                forced_review_defect=forced_review_defect,
                active_skills=default_skills_for(_role_for_route(state.current_route)),
            )

            if state.current_route == Route.PLANNER:
                packet = self.planner.run(context)
            elif state.current_route == Route.RESEARCHER:
                packet = self.researcher.run(context)
            elif state.current_route == Route.WORKER:
                packet = self.worker.run(context)
            elif state.current_route == Route.REVIEWER:
                packet, verdict = self.reviewer.run(context)
                if not verdict.accepted:
                    state.reviewer_rejection_count += 1
                    repeated = self._record_failure(state, verdict.failure_signature)
                    if state.reviewer_rejection_count >= MAX_REVIEWER_REJECTIONS or repeated > 1:
                        packet = _override_route(packet, Route.PAUSE)
                else:
                    state.terminal_status = verdict.recommended_next_route.value
            else:
                state.terminal_status = state.current_route.value
                break

            packet_ref = workspace.write_packet(packet)
            state.resume_marker = packet_ref
            packets.append(packet)
            state.material_progress.extend(packet.artifact_refs)

            if state.terminal_status is None:
                next_route = packet.recommended_next_route
                if next_route in (Route.DONE, Route.REVIEW, Route.PAUSE, Route.FAILED):
                    state.terminal_status = next_route.value
                else:
                    state.current_route = next_route

            workspace.write_json("current-state.json", state)

        summary = f"Apothicary completed with status {state.terminal_status}."
        workspace.write_text("deliverables/final-apothicary-result.md", f"# Apothicary Result\n\n{summary}\n")
        return SupervisorResult(
            task_id=claim.task_id,
            status=state.terminal_status or Route.FAILED.value,
            summary=summary,
            state=state,
            packets=tuple(packets),
        )

    def _record_failure(self, state: SupervisorState, signature: str) -> int:
        signature = signature or "unknown-review-failure"
        state.failure_signatures[signature] = state.failure_signatures.get(signature, 0) + 1
        return state.failure_signatures[signature]


def run_one_taskforce_claim(client: TaskForceClient) -> SupervisorResult | None:
    """Claim and run one TaskForceAI task, reporting progress and completion."""

    claim = client.claim_ready_task()
    if claim is None:
        return None

    client.write_progress(claim.task_id, "Claimed", "Apothicary claimed a Ready task.")
    result = ApothicarySupervisor().run_claim(claim)
    client.write_update(claim.task_id, result.summary)
    client.complete_task(claim.task_id, result.status, result.summary)
    return result


def _override_route(packet: HandoffPacket, route: Route) -> HandoffPacket:
    return HandoffPacket(
        task_id=packet.task_id,
        step=packet.step,
        from_role=packet.from_role,
        summary=packet.summary,
        completed_work=packet.completed_work,
        key_findings=packet.key_findings,
        open_questions=packet.open_questions,
        blockers=packet.blockers,
        artifact_refs=packet.artifact_refs,
        recommended_next_route=route,
        confidence=packet.confidence,
        context_compaction=packet.context_compaction,
    )


def _extract_marker(markdown: str, marker: str) -> str | None:
    for line in markdown.splitlines():
        if line.lower().startswith(marker.lower()):
            return line.split(":", 1)[1].strip() or None
    return None


def _role_for_route(route: Route) -> Role:
    if route == Route.RESEARCHER:
        return Role.RESEARCHER
    if route == Route.WORKER:
        return Role.WORKER
    if route == Route.REVIEWER:
        return Role.REVIEWER
    return Role.PLANNER
