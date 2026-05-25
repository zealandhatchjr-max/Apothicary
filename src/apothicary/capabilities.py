"""Tool, skill, and permission checks for Apothicary tasks."""

from __future__ import annotations

from dataclasses import dataclass, field

from apothicary.skills import all_default_skill_names


BUILT_IN_CAPABILITIES = frozenset(
    {
        "artifact_ops",
        "terminal",
        "file_edits",
        "repo_search",
        "web_search",
        "tests",
    }
)


@dataclass(frozen=True)
class CapabilitySnapshot:
    """Capabilities visible to Apothicary for one claimed task."""

    always_available_tools: frozenset[str] = field(default_factory=frozenset)
    always_available_skills: frozenset[str] = field(default_factory=frozenset)
    task_permissions: frozenset[str] = field(default_factory=frozenset)
    harness_capabilities: frozenset[str] = BUILT_IN_CAPABILITIES
    harness_skills: frozenset[str] = field(default_factory=all_default_skill_names)

    def missing(
        self,
        *,
        required_tools: set[str] | frozenset[str] | None = None,
        required_skills: set[str] | frozenset[str] | None = None,
        required_permissions: set[str] | frozenset[str] | None = None,
    ) -> dict[str, tuple[str, ...]]:
        """Return missing capabilities grouped by type."""

        required_tools = set(required_tools or ())
        required_skills = set(required_skills or ())
        required_permissions = set(required_permissions or ())

        allowed_tools = set(self.harness_capabilities) | set(self.always_available_tools)
        allowed_skills = set(self.harness_skills) | set(self.always_available_skills)
        return {
            "tools": tuple(sorted(required_tools - allowed_tools)),
            "skills": tuple(sorted(required_skills - allowed_skills)),
            "permissions": tuple(sorted(required_permissions - set(self.task_permissions))),
        }

    def has_all(
        self,
        *,
        required_tools: set[str] | frozenset[str] | None = None,
        required_skills: set[str] | frozenset[str] | None = None,
        required_permissions: set[str] | frozenset[str] | None = None,
    ) -> bool:
        """Whether all required capabilities are available."""

        missing = self.missing(
            required_tools=required_tools,
            required_skills=required_skills,
            required_permissions=required_permissions,
        )
        return not any(missing.values())
