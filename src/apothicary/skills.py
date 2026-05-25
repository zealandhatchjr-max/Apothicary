"""Default TaskForceAI skill bundles for Apothicary roles."""

from __future__ import annotations

from dataclasses import asdict, dataclass

from apothicary.packets import Role


@dataclass(frozen=True)
class RoleSkill:
    """A library skill assigned to an Apothicary role by default."""

    name: str
    category: str
    library_path: str
    purpose: str

    def to_dict(self) -> dict[str, str]:
        """Return a JSON-serializable skill record."""

        return asdict(self)


DEFAULT_ROLE_SKILLS: dict[Role, tuple[RoleSkill, ...]] = {
    Role.SUPERVISOR: (
        RoleSkill(
            "routing",
            "Workflow & Orchestration Skills",
            "05-workflow-orchestration-skills/routing/Routing.md",
            "Decide the next role or terminal route from compact packets.",
        ),
        RoleSkill(
            "handoffs",
            "Workflow & Orchestration Skills",
            "05-workflow-orchestration-skills/handoffs/Handoffs.md",
            "Keep agent-to-agent transfer payloads concise and auditable.",
        ),
        RoleSkill(
            "context-compaction",
            "Agent Operations / Agent Management Skills",
            "19-agent-operations-agent-management-skills/context-compaction/Context compaction.md",
            "Prevent long-running tasks from bloating the Supervisor context.",
        ),
        RoleSkill(
            "failure-classification",
            "Agent Operations / Agent Management Skills",
            "19-agent-operations-agent-management-skills/failure-classification/Failure classification.md",
            "Separate Pause-worthy blockers from true Failed outcomes.",
        ),
        RoleSkill(
            "progress-tracking",
            "Workflow & Orchestration Skills",
            "05-workflow-orchestration-skills/progress-tracking/Progress tracking.md",
            "Maintain task updates, counters, blockers, and completion evidence.",
        ),
    ),
    Role.PLANNER: (
        RoleSkill(
            "task-decomposition",
            "Reasoning & Thinking Skills",
            "01-reasoning-thinking-skills/task-decomposition/Task decomposition.md",
            "Break Winston's accepted brief into executable phases.",
        ),
        RoleSkill(
            "planning",
            "Reasoning & Thinking Skills",
            "01-reasoning-thinking-skills/planning/Planning.md",
            "Create ordered plans, milestones, dependencies, and acceptance checks.",
        ),
        RoleSkill(
            "constraint-reasoning",
            "Reasoning & Thinking Skills",
            "01-reasoning-thinking-skills/constraint-reasoning/Constraint reasoning.md",
            "Plan within time, context, tool, permission, and safety limits.",
        ),
        RoleSkill(
            "capability-matching",
            "Agent Operations / Agent Management Skills",
            "19-agent-operations-agent-management-skills/capability-matching/Capability matching.md",
            "Match required tools and skills to the available role capabilities.",
        ),
        RoleSkill(
            "tool-permission-assignment",
            "Agent Operations / Agent Management Skills",
            "19-agent-operations-agent-management-skills/tool-permission-assignment/Tool permission assignment.md",
            "Identify missing tools, skills, and permissions before work starts.",
        ),
    ),
    Role.RESEARCHER: (
        RoleSkill(
            "deep-research",
            "Research & Intelligence Skills",
            "02-research-intelligence-skills/deep-research/deep-research.md",
            "Run multi-source investigations when the task needs depth.",
        ),
        RoleSkill(
            "web-research",
            "Research & Intelligence Skills",
            "02-research-intelligence-skills/web-research/Web research.md",
            "Gather current or external information when permission allows.",
        ),
        RoleSkill(
            "source-quality-assessment",
            "Research & Intelligence Skills",
            "02-research-intelligence-skills/source-quality-assessment/Source quality assessment.md",
            "Judge source reliability before findings influence the plan.",
        ),
        RoleSkill(
            "technical-documentation-research",
            "Research & Intelligence Skills",
            "02-research-intelligence-skills/technical-documentation-research/Technical documentation research.md",
            "Review docs, APIs, and repo-specific technical references.",
        ),
        RoleSkill(
            "repo-scan",
            "Research & Intelligence Skills",
            "02-research-intelligence-skills/technical-documentation-research/repo-scan.md",
            "Map unfamiliar codebases before the Worker edits anything.",
        ),
    ),
    Role.WORKER: (
        RoleSkill(
            "feature-implementation",
            "Software Engineering Skills",
            "09-software-engineering-skills/feature-implementation/Feature implementation.md",
            "Implement planned feature work in the task workspace.",
        ),
        RoleSkill(
            "bug-fixing",
            "Software Engineering Skills",
            "09-software-engineering-skills/bug-fixing/Bug fixing.md",
            "Diagnose and repair defects discovered during execution.",
        ),
        RoleSkill(
            "test-writing",
            "Software Engineering Skills",
            "09-software-engineering-skills/test-writing/Test writing.md",
            "Add focused tests when implementation risk calls for coverage.",
        ),
        RoleSkill(
            "build-validation",
            "Software Engineering Skills",
            "09-software-engineering-skills/build-validation/Build validation.md",
            "Run or prepare build checks before handing work to Reviewer.",
        ),
        RoleSkill(
            "refactoring",
            "Software Engineering Skills",
            "09-software-engineering-skills/refactoring/Refactoring.md",
            "Improve structure when it materially reduces task risk or complexity.",
        ),
    ),
    Role.REVIEWER: (
        RoleSkill(
            "acceptance-criteria-validation",
            "QA, Validation & Evaluation Skills",
            "10-qa-validation-evaluation-skills/acceptance-criteria-validation/Acceptance criteria validation.md",
            "Check deliverables against Winston's accepted requirements.",
        ),
        RoleSkill(
            "output-verification",
            "QA, Validation & Evaluation Skills",
            "10-qa-validation-evaluation-skills/output-verification/Output verification.md",
            "Verify claims, links, files, code, calculations, and formatting.",
        ),
        RoleSkill(
            "regression-testing",
            "QA, Validation & Evaluation Skills",
            "10-qa-validation-evaluation-skills/regression-testing/Regression testing.md",
            "Look for breakage beyond the directly changed behavior.",
        ),
        RoleSkill(
            "trace-inspection",
            "QA, Validation & Evaluation Skills",
            "10-qa-validation-evaluation-skills/trace-inspection/Trace inspection.md",
            "Inspect run evidence, handoffs, and audit trail quality.",
        ),
        RoleSkill(
            "final-delivery-checklist",
            "QA, Validation & Evaluation Skills",
            "10-qa-validation-evaluation-skills/final-delivery-checklist/Final delivery checklist.md",
            "Confirm the task is ready for Done or human Review.",
        ),
    ),
}


def default_skills_for(role: Role) -> tuple[RoleSkill, ...]:
    """Return the starter skill bundle assigned to a role."""

    return DEFAULT_ROLE_SKILLS.get(role, ())


def default_skill_names_for(role: Role) -> frozenset[str]:
    """Return default skill names for capability checks."""

    return frozenset(skill.name for skill in default_skills_for(role))


def all_default_skill_names() -> frozenset[str]:
    """Return every default Apothicary role skill name."""

    return frozenset(skill.name for skills in DEFAULT_ROLE_SKILLS.values() for skill in skills)
