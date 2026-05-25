"""Deterministic v1 role runners for the Apothicary supervisor loop."""

from __future__ import annotations

from dataclasses import dataclass

from apothicary.artifacts import ArtifactWorkspace
from apothicary.capabilities import CapabilitySnapshot
from apothicary.packets import Confidence, FailureType, HandoffPacket, ReviewVerdict, Role, Route
from apothicary.skills import RoleSkill


@dataclass(frozen=True)
class RoleContext:
    """Inputs visible to a sub-agent role for one compacted step."""

    task_id: str
    markdown: str
    workspace: ArtifactWorkspace
    capabilities: CapabilitySnapshot
    step: int
    requires_human_review: bool = False
    forced_review_defect: str | None = None
    active_skills: tuple[RoleSkill, ...] = ()


class PlannerRole:
    """Creates an executable plan or blocks on missing requirements."""

    def run(self, context: RoleContext) -> HandoffPacket:
        skills_ref = _write_role_skills(context, Role.PLANNER)
        text = context.markdown.lower()
        if "contradiction:" in text or "impossible:" in text:
            return _packet(
                context,
                Role.PLANNER,
                "Accepted brief appears impossible or contradictory.",
                blockers=("Accepted goal cannot be reconciled from the markdown brief.",),
                artifact_refs=(skills_ref,),
                route=Route.FAILED,
                confidence=Confidence.MEDIUM,
            )
        if "clarify:" in text or "unclear:" in text:
            return _packet(
                context,
                Role.PLANNER,
                "Planner needs commander clarification before safe execution.",
                open_questions=("Clarify the accepted task goal marked unclear in Winston's brief.",),
                blockers=("Unclear accepted goal.",),
                artifact_refs=(skills_ref,),
                route=Route.PAUSE,
                confidence=Confidence.HIGH,
            )

        required_tools = _extract_csv_marker(context.markdown, "Required-Tools:")
        required_skills = _extract_csv_marker(context.markdown, "Required-Skills:")
        required_permissions = _extract_csv_marker(context.markdown, "Required-Permissions:")
        missing = context.capabilities.missing(
            required_tools=set(required_tools),
            required_skills=set(required_skills),
            required_permissions=set(required_permissions),
        )
        if any(missing.values()):
            blockers = []
            for kind, values in missing.items():
                blockers.extend(f"Missing {kind[:-1]}: {value}" for value in values)
            return _packet(
                context,
                Role.PLANNER,
                "Planner found missing capabilities required by the accepted brief.",
                blockers=tuple(blockers),
                artifact_refs=(skills_ref,),
                route=Route.PAUSE,
                confidence=Confidence.HIGH,
            )

        plan_ref = context.workspace.write_text(
            "planner/execution-plan.md",
            "\n".join(
                (
                    "# Execution Plan",
                    "",
                    "1. Research task context and constraints.",
                    "2. Produce deliverables inside the Apothicary run workspace.",
                    "3. Review against Winston's accepted markdown brief.",
                )
            ),
        )
        context.workspace.write_json(
            "planner/planner-state.json",
            {
                "task_id": context.task_id,
                "plan_version": 1,
                "active_skills": _skill_names(context),
                "worker_ready": False,
                "recommended_next_route": Route.RESEARCHER.value,
            },
        )
        return _packet(
            context,
            Role.PLANNER,
            "Planner created an initial execution plan.",
            completed_work=("Created execution plan.",),
            artifact_refs=(plan_ref, skills_ref),
            route=Route.RESEARCHER,
            confidence=Confidence.HIGH,
        )


class ResearcherRole:
    """Collects task-scoped evidence without implementing."""

    def run(self, context: RoleContext) -> HandoffPacket:
        report_ref = context.workspace.write_text(
            "researcher/research-report.md",
            "\n".join(
                (
                    "# Research Report",
                    "",
                    "Winston's accepted markdown brief is present and treated as authoritative.",
                    "No plan-changing findings were discovered by the deterministic local researcher.",
                )
            ),
        )
        context.workspace.write_json(
            "researcher/research-state.json",
            {
                "task_id": context.task_id,
                "active_skills": _skill_names(context),
                "findings_that_change_plan": [],
                "recommended_next_route": Route.WORKER.value,
            },
        )
        skills_ref = _write_role_skills(context, Role.RESEARCHER)
        return _packet(
            context,
            Role.RESEARCHER,
            "Researcher collected task-scoped evidence and found no plan-changing facts.",
            key_findings=("Accepted brief is available.", "No blocking research gaps found."),
            artifact_refs=(report_ref, skills_ref),
            route=Route.WORKER,
            confidence=Confidence.HIGH,
        )


class WorkerRole:
    """Produces the task deliverable from the current plan."""

    def run(self, context: RoleContext) -> HandoffPacket:
        final_ref = context.workspace.write_text(
            "deliverables/final-supervisor-report.md",
            "\n".join(
                (
                    "# Final Supervisor Report",
                    "",
                    "Apothicary completed the deterministic local run.",
                    "",
                    "## Accepted Goal Source",
                    "",
                    "Winston's markdown brief remained authoritative.",
                )
            ),
        )
        context.workspace.write_json(
            "worker/worker-state.json",
            {
                "task_id": context.task_id,
                "active_skills": _skill_names(context),
                "deliverables": [final_ref],
                "recommended_next_route": Route.REVIEWER.value,
            },
        )
        skills_ref = _write_role_skills(context, Role.WORKER)
        return _packet(
            context,
            Role.WORKER,
            "Worker produced the final deliverable.",
            completed_work=("Created final supervisor report.",),
            artifact_refs=(final_ref, skills_ref),
            route=Route.REVIEWER,
            confidence=Confidence.HIGH,
        )


class ReviewerRole:
    """Validates worker artifacts against Winston's accepted brief."""

    def run(self, context: RoleContext) -> tuple[HandoffPacket, ReviewVerdict]:
        if context.forced_review_defect:
            verdict = ReviewVerdict(
                task_id=context.task_id,
                verdict="rejected",
                reason_summary=context.forced_review_defect,
                accepted_goal_match="fail",
                deliverables_present="pass",
                constraints_respected="pass",
                evidence_sufficient="fail",
                tests_or_checks="not_run",
                failure_type=FailureType.IMPLEMENTATION_ERROR,
                failure_signature=context.forced_review_defect,
                failed_requirements=(context.forced_review_defect,),
                rework_target_role=Route.WORKER,
                rework_required_changes=(context.forced_review_defect,),
                recommended_next_route=Route.WORKER,
                confidence=Confidence.HIGH,
            )
        else:
            final_route = Route.REVIEW if context.requires_human_review else Route.DONE
            verdict = ReviewVerdict(
                task_id=context.task_id,
                verdict="accepted",
                reason_summary="Deliverable satisfies the deterministic acceptance checks.",
                accepted_goal_match="pass",
                deliverables_present="pass",
                constraints_respected="pass",
                evidence_sufficient="pass",
                tests_or_checks="not_applicable",
                recommended_next_route=final_route,
                confidence=Confidence.HIGH,
            )

        verdict_ref = context.workspace.write_verdict(verdict)
        skills_ref = _write_role_skills(context, Role.REVIEWER)
        packet = _packet(
            context,
            Role.REVIEWER,
            "Reviewer returned a structured verdict.",
            completed_work=("Validated deliverables against accepted brief.",),
            blockers=verdict.failed_requirements,
            artifact_refs=(verdict_ref, skills_ref),
            route=verdict.recommended_next_route,
            confidence=verdict.confidence,
        )
        return packet, verdict


def _packet(
    context: RoleContext,
    role: Role,
    summary: str,
    *,
    completed_work: tuple[str, ...] = (),
    key_findings: tuple[str, ...] = (),
    open_questions: tuple[str, ...] = (),
    blockers: tuple[str, ...] = (),
    artifact_refs: tuple[str, ...] = (),
    route: Route,
    confidence: Confidence,
) -> HandoffPacket:
    return HandoffPacket(
        task_id=context.task_id,
        step=context.step,
        from_role=role,
        summary=summary,
        completed_work=completed_work,
        key_findings=key_findings,
        open_questions=open_questions,
        blockers=blockers,
        artifact_refs=artifact_refs,
        recommended_next_route=route,
        confidence=confidence,
    )


def _extract_csv_marker(markdown: str, marker: str) -> tuple[str, ...]:
    for line in markdown.splitlines():
        if line.lower().startswith(marker.lower()):
            values = line.split(":", 1)[1]
            return tuple(value.strip() for value in values.split(",") if value.strip())
    return ()


def _skill_names(context: RoleContext) -> list[str]:
    return [skill.name for skill in context.active_skills]


def _write_role_skills(context: RoleContext, role: Role) -> str:
    return context.workspace.write_json(
        f"{role.value.lower()}/assigned-skills.json",
        {
            "task_id": context.task_id,
            "role": role.value,
            "skills": [skill.to_dict() for skill in context.active_skills],
            "additional_skills_policy": (
                "If a needed skill is not assigned or already allowed, request it through "
                "Mission Control updates and Pause."
            ),
        },
    )
