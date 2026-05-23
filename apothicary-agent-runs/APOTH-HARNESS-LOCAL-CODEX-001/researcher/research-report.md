# Research Report

## Questions Answered

- Existing repo shape: Python scaffold with no package.json.
- Required harness names: Apothicary naming only.
- Appropriate validation: inventory, script behavior, Python tests, npm non-applicability.

## Findings

- `apothicary-harness/`, `apothicary-agent-runs/`, and `AGENTS.md` are new harness surfaces.
- Existing Python tests can run via bundled Python with `PYTHONPATH=src`.
- Helper script can run via bundled Node.

## Findings That Change The Plan

Research sharpened the validation plan. Supervisor routed back to Planner before Worker so Worker executed from plan version 2 rather than raw research notes.

## Evidence

- `evidence/terminal-output/repo-inventory.md`
- `evidence/test-results/validation-results.md`

## Unresolved Questions

None.
