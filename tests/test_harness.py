import unittest

from apothicary import Agent, EchoModel, Harness, ModelRequest, ModelResponse


class HarnessTests(unittest.TestCase):
    def test_harness_returns_final_output(self) -> None:
        agent = Agent(name="test-agent", system_prompt="Test system prompt.")
        trace = Harness(agent=agent, model=EchoModel()).run("hello")

        self.assertEqual(trace.final_output, "hello")
        self.assertEqual(len(trace.steps), 1)

    def test_harness_rejects_invalid_step_bound(self) -> None:
        agent = Agent(name="test-agent", system_prompt="Test system prompt.")
        harness = Harness(agent=agent, model=EchoModel(), max_steps=0)

        with self.assertRaisesRegex(ValueError, "max_steps"):
            harness.run("hello")

    def test_harness_continues_until_model_stops(self) -> None:
        class TwoStepModel:
            calls = 0

            def complete(self, request: ModelRequest) -> ModelResponse:
                self.calls += 1
                return ModelResponse(text=f"step {self.calls}", stop=self.calls >= 2)

        agent = Agent(name="test-agent", system_prompt="Test system prompt.")
        trace = Harness(agent=agent, model=TwoStepModel(), max_steps=3).run("start")

        self.assertEqual([step.output for step in trace.steps], ["step 1", "step 2"])
        self.assertEqual(trace.final_output, "step 2")


if __name__ == "__main__":
    unittest.main()
