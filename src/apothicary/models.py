"""Model client interfaces for the Apothicary harness."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class ModelRequest:
    """A normalized request sent from an agent to a model."""

    system_prompt: str
    user_prompt: str
    context: tuple[str, ...] = ()


@dataclass(frozen=True)
class ModelResponse:
    """A normalized model response."""

    text: str
    stop: bool = True


class ModelClient(Protocol):
    """Protocol implemented by local fakes and real provider clients."""

    def complete(self, request: ModelRequest) -> ModelResponse:
        """Return the next model response for a request."""


class EchoModel:
    """A deterministic model client useful for smoke tests."""

    def complete(self, request: ModelRequest) -> ModelResponse:
        context_note = f" Context items: {len(request.context)}." if request.context else ""
        return ModelResponse(text=f"{request.user_prompt}{context_note}")

