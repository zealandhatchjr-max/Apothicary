# Context Policy

Sub-agents are ephemeral by default.

Every sub-agent step must write:
1. structured output
2. compacted state
3. handoff packet

When a role is called again, simulate a fresh instance using only:
- `accepted-backbrief.md`
- `current-state.md`
- latest relevant role state
- latest relevant handoff
- selected artifact refs
- role instructions

Do not reload all previous raw notes by default.

If context reaches roughly 80%, compact immediately.

If still unable to continue after compaction:
1. Supervisor narrows input.
2. Supervisor may restart the role.
3. Supervisor may route to Planner for decomposition.
4. Supervisor may recommend Pause.
5. Supervisor recommends Failed only if the task cannot be completed with available models, tools, permissions, or decomposition strategy.

