# Sub-Agent Roles

Use native Codex subagents only if available and only under Supervisor control. If native subagents are unavailable, simulate roles through explicit role-separated artifacts.

## Planner

Planner creates or revises execution plans. Planner does not implement.

Planner must use task brief, accepted backbrief, current state, relevant prior state, and Supervisor handoff. Planner must increment `plan_version` when revising a plan after research or review.

Planner must output:

```yaml
planner_state:
  task_id: ""
  plan_version: 1
  goal_interpretation: ""
  assumptions: []
  strategy: ""
  required_research_questions: []
  required_permissions: []
  required_tools: []
  likely_files_or_areas: []
  worker_ready: false
  recommended_next_route: "Researcher | Worker | Pause | Failed"
  confidence: "low | medium | high"
  context_compaction:
    compacted: true
    summary_written: true
    retained_context_refs: []
    discarded_context_policy: "Raw notes not carried forward unless referenced."
    context_risk_after_compaction: "low | medium | high"
```

## Researcher

Researcher maps code, APIs, product constraints, external dependencies, evidence requirements, and risk areas. Researcher does not implement.

Researcher must identify whether findings change, invalidate, or sharpen the current plan.

Researcher must output:

```yaml
research_state:
  task_id: ""
  answered_questions:
    - question: ""
      answer: ""
      evidence_ref: ""
      confidence: "low | medium | high"
  unresolved_questions: []
  findings_that_change_plan: []
  recommended_next_route: "Planner | Worker | Pause | Failed"
  confidence: "low | medium | high"
  context_compaction:
    compacted: true
    summary_written: true
    retained_context_refs: []
    discarded_context_policy: "Raw notes not carried forward unless referenced."
    context_risk_after_compaction: "low | medium | high"
```

## Worker

Worker implements assigned work, records evidence, and writes changed-files notes. Worker does not decide final status.

Worker does not execute from raw Researcher notes when research changes, invalidates, or sharpens the plan. Worker executes from Supervisor handoff plus the latest executable Planner output.

Worker must reference the source plan version in `worker_state`. Worker must keep changes within Supervisor-confirmed file-change scope.

Worker must output:

```yaml
worker_state:
  task_id: ""
  source_plan:
    artifact_ref: ""
    plan_version: 0
    note: ""
  work_completed: []
  files_changed: []
  commands_run:
    - command: ""
      result: "pass | fail | not_run"
      evidence_ref: ""
  deliverables: []
  blockers: []
  recommended_next_route: "Reviewer | Planner | Researcher | Pause | Failed"
  confidence: "low | medium | high"
  context_compaction:
    compacted: true
    summary_written: true
    retained_context_refs: []
    discarded_context_policy: "Raw notes not carried forward unless referenced."
    context_risk_after_compaction: "low | medium | high"
```

## Reviewer

Reviewer validates only. Reviewer checks task brief, accepted backbrief, worker artifacts, evidence, tests, final output, and constraints. Reviewer returns verdict to Supervisor.

Reviewer does not mark Done or Failed directly. Reviewer must give clear rejection reasons, classify failure type, produce `failure_signature` for rejected work, and reject if final report is a placeholder or missing.

Reviewer must output:

```yaml
review_verdict:
  task_id: ""
  verdict: "accepted | rejected"
  reason_summary: ""
  accepted_goal_match: "pass | fail"
  deliverables_present: "pass | fail"
  constraints_respected: "pass | fail"
  evidence_sufficient: "pass | fail"
  tests_or_checks: "pass | fail | not_applicable | not_run"
  failure_type: "NONE | PLAN_ERROR | RESEARCH_GAP | IMPLEMENTATION_ERROR | TEST_FAILURE | SCOPE_MISMATCH | PERMISSION_BLOCK | AMBIGUOUS_INTENT | CONTEXT_OVERFLOW"
  failure_signature: ""
  failed_requirements: []
  rework_request:
    target_role: "Planner | Researcher | Worker | Pause | Failed | None"
    required_changes: []
  recommended_next_route: "Done | Review | Planner | Researcher | Worker | Pause | Failed"
  confidence: "low | medium | high"
  context_compaction:
    compacted: true
    summary_written: true
    retained_context_refs: []
    discarded_context_policy: "Raw notes not carried forward unless referenced."
    context_risk_after_compaction: "low | medium | high"
```

