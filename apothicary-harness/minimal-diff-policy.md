# Minimal Diff Policy

For each task run, Codex should update only the current task run artifacts needed for the active step.

Do not regenerate unrelated prior task runs. Do not rewrite templates unless the task explicitly requires template changes. Do not rewrite large artifact sets just to refresh formatting.

Keep diffs minimal.

Explain every non-run-file modification in the Final Supervisor Report.

Before Worker modifies files, Supervisor must confirm file-change scope:
- production app files
- harness docs
- current task-run artifacts
- templates
- scripts
- other

If the scope is artifact-only, Worker must not modify production app files, harness docs, templates, or scripts.

If the scope is docs-only, Worker must not modify production app code.

