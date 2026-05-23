"""Agent building blocks."""

from __future__ import annotations

from dataclasses import dataclass

from apothicary.models import ModelClient, ModelRequest


@dataclass(frozen=True)
class AgentStep:
    """One completed turn of agent execution."""

    prompt: str
    output: str
    stop: bool


@dataclass
class Agent:
    """A minimal agent that delegates generation to a model client."""

    name: str
    system_prompt: str

    def run_step(
        self,
        model: ModelClient,
        prompt: str,
        context: tuple[str, ...] = (),
    ) -> AgentStep:
        request = ModelRequest(
            system_prompt=self.system_prompt,
            user_prompt=prompt,
            context=context,
        )
        response = model.complete(request)
        return AgentStep(prompt=prompt, output=response.text, stop=response.stop)

