from apothicary import Agent, EchoModel, Harness


def main() -> None:
    agent = Agent(
        name="apothicary",
        system_prompt="You are a careful AI agent running inside a test harness.",
    )
    harness = Harness(agent=agent, model=EchoModel())
    trace = harness.run("Prepare the first Apothicary harness smoke test.")
    print(trace.final_output)


if __name__ == "__main__":
    main()

