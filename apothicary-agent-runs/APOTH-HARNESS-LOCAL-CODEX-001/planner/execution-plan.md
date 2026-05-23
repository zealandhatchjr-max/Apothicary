# Execution Plan

## Plan Version

2

## Goal Interpretation

Build the requested Apothicary Local Codex Harness as durable repo artifacts plus a current execution run showing the Supervisor and sub-agent process.

## Strategy

1. Add concise `AGENTS.md` with operational harness rules.
2. Add `apothicary-harness/` docs, policies, schemas, and task workspace template.
3. Add `scripts/create-apothicary-agent-run-template.js` to create safe run folders under `apothicary-agent-runs/`.
4. Create current run artifacts for `APOTH-HARNESS-LOCAL-CODEX-001`.
5. Validate required files, script creation/no-overwrite behavior, package command applicability, and existing Python tests.
6. Write Reviewer verdict and Final Supervisor Report.

## Research Required

Completed. Research found no `package.json`; npm lint/build are not applicable. Existing Python unit tests are available and should still pass. Bundled Node.js can run the helper script.

## Worker Instructions

Modify only harness docs, schemas, templates, helper script, and current/validation run artifacts. Do not modify production app code. Do not create TaskForce-named directories. Keep diffs minimal and document every non-run-file modification.

## Risks

- Missing required template file: mitigate with inventory check.
- Script overwrite bug: mitigate by running script twice and confirming second run refuses without `--force`.
- Claiming official status: mitigate by stating only a Codex recommendation.
