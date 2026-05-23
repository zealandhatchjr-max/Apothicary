"""Execution harness for Apothicary agents."""

from __future__ import annotations

from dataclasses import dataclass, field

from apothicary.agents import Agent, AgentStep
from apothicary.models import ModelClient


@dataclass(frozen=True)
class ExecutionTrace:
    """The result of a harness run."""

    task: str
    steps: tuple[AgentStep, ...]

    @property
    def final_output(self) -> str:
        if not self.steps:
            return ""
        return self.steps[-1].output


@dataclass
class Harness:
    """Runs an agent with a model client under simple step bounds."""

    agent: Agent
    model: ModelClient
    max_steps: int = 1
    seed_context: tuple[str, ...] = field(default_factory=tuple)

    def run(self, task: str) -> ExecutionTrace:
        if self.max_steps < 1:
            raise ValueError("max_steps must be at least 1")

        steps: list[AgentStep] = []
        context = self.seed_context
        prompt = task

        for _ in range(self.max_steps):
            step = self.agent.run_step(self.model, prompt, context)
            steps.append(step)
            if step.stop:
                break

            context = (*context, step.output)
            prompt = "Continue."

        return ExecutionTrace(task=task, steps=tuple(steps))

