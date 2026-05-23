# Validation Results

## Required File Inventory

`rg --files apothicary-harness AGENTS.md scripts` listed the required durable harness files, schemas, template files, and helper script.

An explicit `Test-Path` inventory over all required files returned:

```text
All required files exist.
```

Forbidden TaskForce directory check:

```text
taskforce-harness: False
taskforce-agent-runs: False
```

## Helper Script

Command:

```text
node scripts/create-apothicary-agent-run-template.js APOTH-TEST-001
```

Result: pass. The script created `apothicary-agent-runs/APOTH-TEST-001/` from `apothicary-harness/task-workspace-template/`.

Command:

```text
node scripts/create-apothicary-agent-run-template.js APOTH-TEST-001
```

Result: failed as expected. The script refused to overwrite the existing run folder without `--force`.

## Package Commands

`package.json` is absent.

- `npm run lint`: not run; not applicable.
- `npm run build`: not run; not applicable.

## Python Tests

Command:

```text
python -m unittest discover -s tests
```

Result: pass.

Summary:

```text
Ran 3 tests in 0.000s
OK
```

## Notes

The current run artifacts are stored in `apothicary-agent-runs/APOTH-HARNESS-LOCAL-CODEX-001/`.
