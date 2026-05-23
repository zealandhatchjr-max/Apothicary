# Apothicary Local Codex Harness

The Apothicary Local Codex Harness is a repository-local execution harness for Codex when Codex is assigned to an Apothicary task as an external execution agent.

This version is a local Codex simulation of the future execution harness. It uses durable instructions, structured artifacts, role-separated state, handoffs, review verdicts, and final supervisor reports. LangGraph is not required for this version, and this harness does not implement LangGraph.

Apothicary owns official task status, permissions, audit records, Pause, Review, Done, Failed, and the user-facing workflow. Codex may recommend status changes through artifacts and reports, but Codex must not claim to perform official Apothicary status changes.

## Running A Task With This Harness

Use this prompt shape when assigning Codex a task:

```text
Use the Apothicary Local Codex Harness.

TASK ID: APOTH-TEST-001

ACCEPTED BACKBRIEF:
[Paste accepted backbrief here.]

GOAL:
[Paste task goal here.]

CONSTRAINTS:
- Act as an external assigned agent.
- Use Supervisor, Planner, Researcher, Worker, Reviewer.
- Write artifacts under apothicary-agent-runs/APOTH-TEST-001/.
- Default to one active specialist role at a time.
- Do not spawn parallel subagents unless Supervisor records an explicit parallelization decision.
- Do not let Worker execute from raw Researcher notes if Researcher findings change, invalidate, or sharpen the plan.
- Do not mark Done unless Reviewer accepts.
- Recommend Pause for recoverable blockers.
- Recommend Failed only if impossible.
- Keep diffs minimal.

FINAL OUTPUT:
Produce a Final Supervisor Report.
```

If Node.js is available, create a task workspace with:

```powershell
node scripts/create-apothicary-agent-run-template.js APOTH-TEST-001
```

This creates artifacts under `apothicary-agent-runs/<task-id>/` by copying `apothicary-harness/task-workspace-template/`. Without the script, manually copy the template folder to `apothicary-agent-runs/<task-id>/`.

## Supervisor Routing

The Execution Supervisor is the only routing authority inside this harness. It starts with Planner unless the task explicitly says otherwise, records route decisions in `route-decisions.yaml`, tracks reviewer rejection count, tracks repeated failure signatures, tracks context risk, and confirms file-change scope before Worker modifies files.

Allowed routes are `Planner`, `Researcher`, `Worker`, `Reviewer`, `Pause`, `Review`, `Done`, and `Failed`.

Default execution is sequential and bounded: one active specialist role at a time. Parallel research is allowed only when the Supervisor records branch names, branch goals, and merge criteria.

## Review And Rework

Reviewer validates only. Reviewer checks the accepted backbrief, worker artifacts, evidence, tests, final output, and constraints. Reviewer returns a structured verdict to Supervisor and does not mark Done or Failed directly.

If Reviewer rejects, Supervisor routes to Worker for implementation errors, Planner for plan errors or scope mismatch, Researcher for research gaps or insufficient evidence, Pause for blocked loops or missing permissions, and Failed only if the goal is impossible. Reviewer rejection loops are capped at 20 total rejections, but repeated identical failures without material progress should Pause earlier.

## Pause Versus Failed

Pause means blocked but potentially recoverable. Failed means the Supervisor believes the accepted goal cannot be achieved under the current task contract and available environment. When unsure, recommend Pause.

## Minimal Diff Discipline

Codex should update only the current task-run artifacts needed for the active step and the files required by the accepted task. Do not regenerate unrelated prior runs. Do not rewrite templates unless the task requires template changes. Explain every non-run-file modification in the Final Supervisor Report.

## Future LangGraph Mapping

This local harness maps cleanly to a later LangGraph implementation:
- Supervisor becomes the graph router.
- Planner, Researcher, Worker, and Reviewer become graph nodes.
- Handoff packets become node state transitions.
- Route decisions become graph edges with audit records.
- Reviewer verdicts become validation gates before Review, Done, Pause, or Failed recommendations.

