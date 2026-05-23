# Repo Inventory Evidence

Commands summarized:

- `Get-ChildItem -Force`
- `rg --files`
- `git status --short --branch`
- `Test-Path package.json`

Findings:

- The repo began as a small Python scaffold with `README.md`, `pyproject.toml`, `examples/`, `src/apothicary/`, and `tests/`.
- No `package.json` is present, so npm lint/build checks are not applicable for this docs-and-harness-only task.
- Git is initialized on `master` with no commits yet.

