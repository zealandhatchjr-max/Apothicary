import json
import tempfile
import unittest
from pathlib import Path

from apothicary import (
    APOTHICARY_AGENT_NAME,
    ApothicarySupervisor,
    CapabilitySnapshot,
    InMemoryTaskForceClient,
    Route,
    Role,
    TaskClaim,
    default_skills_for,
)
from apothicary.supervisor import MAX_REVIEWER_REJECTIONS, run_one_taskforce_claim


def claim(
    tmp: str,
    *,
    task_id: str = "task-1",
    markdown: str = "# Accepted Brief\n\nBuild the thing.",
    status: str = "Ready",
    agent: str = APOTHICARY_AGENT_NAME,
    requires_human_review: bool = False,
    capabilities: CapabilitySnapshot | None = None,
) -> TaskClaim:
    return TaskClaim(
        task_id=task_id,
        assigned_agent=agent,
        status=status,
        markdown=markdown,
        workspace=tmp,
        requires_human_review=requires_human_review,
        capabilities=capabilities or CapabilitySnapshot(),
    )


class SupervisorTests(unittest.TestCase):
    def test_success_routes_roles_and_sets_done(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = ApothicarySupervisor().run_claim(claim(tmp))

            self.assertEqual(result.status, "Done")
            self.assertEqual(
                [packet.from_role.value for packet in result.packets],
                ["Planner", "Researcher", "Worker", "Reviewer"],
            )
            run_dir = Path(tmp) / ".apothicary" / "runs" / "task-1"
            self.assertTrue((run_dir / "accepted-backbrief.md").exists())
            self.assertTrue((run_dir / "current-state.json").exists())
            self.assertTrue((run_dir / "worker" / "worker-state.json").exists())
            self.assertTrue((run_dir / "supervisor" / "assigned-skills.json").exists())

    def test_default_role_skills_are_assigned_to_each_role(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ApothicarySupervisor().run_claim(claim(tmp))

            run_dir = Path(tmp) / ".apothicary" / "runs" / "task-1"
            for role, folder in (
                (Role.SUPERVISOR, "supervisor"),
                (Role.PLANNER, "planner"),
                (Role.RESEARCHER, "researcher"),
                (Role.WORKER, "worker"),
                (Role.REVIEWER, "reviewer"),
            ):
                assigned = json.loads((run_dir / folder / "assigned-skills.json").read_text())
                self.assertEqual(len(assigned["skills"]), 5)
                self.assertEqual(
                    {skill["name"] for skill in assigned["skills"]},
                    {skill.name for skill in default_skills_for(role)},
                )

    def test_default_role_skills_are_available_without_extra_permission(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = ApothicarySupervisor().run_claim(
                claim(tmp, markdown="# Brief\n\nRequired-Skills: planning, deep-research")
            )

            self.assertEqual(result.status, "Done")

    def test_human_review_flag_sets_review(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = ApothicarySupervisor().run_claim(claim(tmp, requires_human_review=True))

            self.assertEqual(result.status, "Review")

    def test_missing_skill_pauses(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = ApothicarySupervisor().run_claim(
                claim(tmp, markdown="# Brief\n\nRequired-Skills: deploy_site")
            )

            self.assertEqual(result.status, "Pause")
            self.assertIn("Missing skill: deploy_site", result.packets[-1].blockers)

    def test_missing_tool_pauses(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = ApothicarySupervisor().run_claim(
                claim(tmp, markdown="# Brief\n\nRequired-Tools: paid_api_client")
            )

            self.assertEqual(result.status, "Pause")
            self.assertIn("Missing tool: paid_api_client", result.packets[-1].blockers)

    def test_missing_permission_pauses(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = ApothicarySupervisor().run_claim(
                claim(tmp, markdown="# Brief\n\nRequired-Permissions: production_deploy")
            )

            self.assertEqual(result.status, "Pause")
            self.assertIn("Missing permission: production_deploy", result.packets[-1].blockers)

    def test_unclear_markdown_pauses_with_question(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = ApothicarySupervisor().run_claim(claim(tmp, markdown="# Brief\n\nClarify: goal"))

            self.assertEqual(result.status, "Pause")
            self.assertTrue(result.packets[-1].open_questions)

    def test_impossible_markdown_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = ApothicarySupervisor().run_claim(
                claim(tmp, markdown="# Brief\n\nImpossible: violate physics")
            )

            self.assertEqual(result.status, "Failed")

    def test_repeated_review_failure_pauses_before_limit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = ApothicarySupervisor().run_claim(
                claim(tmp, markdown="# Brief\n\nForce-Review-Defect: missing acceptance proof")
            )

            self.assertEqual(result.status, "Pause")
            self.assertLess(result.state.reviewer_rejection_count, MAX_REVIEWER_REJECTIONS)

    def test_claim_validation_requires_apothicary_and_ready(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, "assigned to Apothicary"):
                claim(tmp, agent="Codex").validate_for_apothicary()
            with self.assertRaisesRegex(ValueError, "marked Ready"):
                claim(tmp, status="Backlog").validate_for_apothicary()

    def test_taskforce_client_claims_reports_and_completes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            client = InMemoryTaskForceClient(claims=[claim(tmp)])

            result = run_one_taskforce_claim(client)

            self.assertIsNotNone(result)
            self.assertEqual(client.progress[0][1], "Claimed")
            self.assertEqual(client.completions[0][1], "Done")
            self.assertIn("Apothicary completed", client.updates[0][1])

    def test_allowed_capabilities_do_not_pause(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            capabilities = CapabilitySnapshot(
                always_available_tools=frozenset({"paid_api_client"}),
                always_available_skills=frozenset({"deploy_site"}),
                task_permissions=frozenset({"production_deploy"}),
            )
            result = ApothicarySupervisor().run_claim(
                claim(
                    tmp,
                    markdown=(
                        "# Brief\n\n"
                        "Required-Tools: paid_api_client\n"
                        "Required-Skills: deploy_site\n"
                        "Required-Permissions: production_deploy"
                    ),
                    capabilities=capabilities,
                )
            )

            self.assertEqual(result.status, "Done")


if __name__ == "__main__":
    unittest.main()
