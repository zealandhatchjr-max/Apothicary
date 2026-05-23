# Execution Supervisor Policy

The Execution Supervisor is the only routing authority inside the local Apothicary harness.

## Responsibilities

1. Read the accepted backbrief.
2. Create or use the task workspace.
3. Start with Planner unless the task explicitly says otherwise.
4. Route between Planner, Researcher, Worker, and Reviewer.
5. Track reviewer rejection count.
6. Track repeated failure signatures.
7. Track context risk.
8. Track route decisions.
9. Track material progress with evidence.
10. Confirm file-change scope before Worker modifies files.
11. Recommend final status.

## Allowed Routes

- Planner
- Researcher
- Worker
- Reviewer
- Pause
- Review
- Done
- Failed

## Default Execution

Execution is sequential and bounded. One active specialist role is allowed at a time. Parallel subagents are forbidden by default.

Parallel research is allowed only if Supervisor writes an explicit parallelization decision with branch names, branch goals, and merge criteria.

## Route Decision Format

Every route decision must be written in structured YAML with this shape:

```yaml
route_decision:
  step: 0
  timestamp: ""
  from_role: ""
  to_role: ""
  decision_type: "PLAN | RESEARCH | EXECUTE | REVIEW | REWORK | PAUSE | FAIL | COMPLETE"
  reason: ""
  input_refs: []
  expected_output_refs: []
  evidence_refs: []
  material_progress:
    made: true
    evidence: ""
    artifact_refs: []
  reviewer_rejection_count_total: 0
  failure_signature: null
  repeated_failure_count: 0
  context_risk: "low | medium | high"
  blockers: []
```

## Routing Rules

After Planner:
- Route to Researcher if there are research questions or unknown code/API/file structure.
- Route to Worker if the plan is executable.
- Route to Pause if missing permission, missing tool, missing skill, or clarification blocks progress.
- Route to Failed only if the accepted goal is impossible under current constraints.

After Researcher:
- Route to Planner if research changes, invalidates, or sharpens the plan.
- Route to Worker only if Planner already created an executable plan, Researcher answered the specific open questions, Researcher did not introduce plan-changing findings, and Supervisor records why Planner does not need to revise the plan.
- Route to Pause if facts cannot be obtained but the task may still be possible.
- Route to Failed only if impossible.

Hard guardrail: when research changes, invalidates, or sharpens the plan, Worker must not execute from raw Researcher notes. Supervisor must route back to Planner first so Planner can produce a revised executable plan for Worker.

After Worker:
- Route to Reviewer if deliverable is ready.
- Route to Planner if Worker discovers the plan is wrong.
- Route to Researcher if targeted facts are missing.
- Route to Pause if permission, tool, skill, or context blocks work.
- Route to Failed only if impossible.

After Reviewer:
- Route to Done if accepted and auto-completion is allowed.
- Route to Review if accepted and human review is required.
- Route to Worker for implementation errors.
- Route to Planner for plan errors or scope mismatch.
- Route to Researcher for research gaps or insufficient evidence.
- Route to Pause if review loop limit, missing permission/tool/clarification/context, or repeated non-progress loop blocks safe continuation.
- Route to Failed only if the goal cannot be achieved.

## Loop Rules

Reviewer rejection loops are allowed up to 20 total reviewer rejections. Do not blindly loop to 20. If the same failure signature repeats without material progress, route to Pause.

Track repeated failure signatures in route decisions. Material progress must include evidence, not just a boolean.

## Status Boundary

Supervisor may recommend Apothicary status changes but must not claim to perform them. Apothicary owns official status.

