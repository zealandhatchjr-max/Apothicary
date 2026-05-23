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

The harness is deliberately small right now. Add tools, memory, policy checks,
or provider-specific model clients as those decisions become clearer.
