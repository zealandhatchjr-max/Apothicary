# Accepted Backbrief

## Task ID

APOTH-HARNESS-LOCAL-CODEX-001

## Task Brief Ref

User request in current Codex thread, 2026-05-23.

## Accepted Goal

Implement a local Codex-compatible execution harness for Apothicary using durable docs, schemas, templates, helper script, and task-run artifacts that simulate Supervisor, Planner, Researcher, Worker, and Reviewer roles.

## User Intent

Enable future Codex tasks to act as external assigned Apothicary execution agents with structured handoffs, compacted state, route decisions, reviewer verdicts, Pause vs Failed distinction, minimal-diff discipline, and final supervisor reports.

## Constraints

- Use Apothicary naming only.
- Do not create `taskforce-harness/` or `taskforce-agent-runs/`.
- Do not implement LangGraph.
- Do not make real external API calls.
- Codex recommends status changes but does not own official Apothicary status.
- Default execution is sequential and bounded.
- Do not claim Done unless Reviewer accepts.

## Acceptance Criteria

- `AGENTS.md` exists and is concise operational guidance.
- `apothicary-harness/` contains required docs, schemas, and task workspace template files.
- `scripts/create-apothicary-agent-run-template.js` creates `apothicary-agent-runs/<task-id>/` safely.
- Current implementation run includes Supervisor, Planner, Researcher, Worker, and Reviewer artifacts.
- Validation records required-file inventory, helper script behavior, and appropriate test/check results.
