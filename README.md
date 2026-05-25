# Apothicary

Apothicary is a starting point for building and testing AI-agent harnesses.
It keeps the agent loop separate from the model client so local tests can run
without network calls, while production code can plug in a real provider.

## What is here

- `Agent`: owns the system prompt and turns observations into model requests.
- `Harness`: runs an agent against a model for a bounded number of steps.
- `ModelClient`: a protocol that real or fake model clients can implement.
- `EchoModel`: a deterministic local model for smoke tests and examples.

## Quick Start

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .[dev]
python examples/run_harness.py
python -m unittest discover -s tests
```

## Shape of the Harness

```text
task -> Harness -> Agent -> ModelClient -> AgentStep
                 -> ExecutionTrace
```

The original single-agent harness remains available for small smoke tests. The
integrated TaskForceAI worker path adds the Apothicary supervisor contract:

```text
TaskForceAI Ready task assigned to Apothicary
  -> Winston accepted markdown brief
  -> Supervisor
  -> Planner -> Researcher -> Worker -> Reviewer
  -> Done | Review | Pause | Failed
```

The Supervisor reads compact handoff packets only. Raw role logs, evidence, and
deliverables are written under `.apothicary/runs/<task-id>/` for audit and
debugging, but they are not carried into Supervisor context by default.

TaskForceAI remains the owner of task status, permissions, audit records, and
Mission Control UI. Apothicary claims only tasks assigned to `Apothicary` and
marked `Ready`, then reports progress and final status through the TaskForceAI
worker contract.

## Default Role Skills

Apothicary starts each role with five assigned skills from the TaskForceAI V1
skills library. These starter bundles are part of the built-in harness contract:
they are available without extra commander approval, while any additional
library, external, or task-specific skill must be requested through Mission
Control and should Pause the task until approved.

- Supervisor: `routing`, `handoffs`, `context-compaction`,
  `failure-classification`, `progress-tracking`
- Planner: `task-decomposition`, `planning`, `constraint-reasoning`,
  `capability-matching`, `tool-permission-assignment`
- Researcher: `deep-research`, `web-research`, `source-quality-assessment`,
  `technical-documentation-research`, `repo-scan`
- Worker: `feature-implementation`, `bug-fixing`, `test-writing`,
  `build-validation`, `refactoring`
- Reviewer: `acceptance-criteria-validation`, `output-verification`,
  `regression-testing`, `trace-inspection`, `final-delivery-checklist`
