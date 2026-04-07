"""Minimal Strands agent entry point for AgentCore Runtime."""

import os

from bedrock_agentcore.runtime import BedrockAgentCoreApp
from strands import Agent

app = BedrockAgentCoreApp()

MODEL_ID = os.environ.get("MODEL_ID", "CHANGE_ME")
SYSTEM_PROMPT = "You are a helpful assistant."


def create_agent() -> Agent:
    """Create a Strands agent. Customize system prompt and tools here."""
    return Agent(
        system_prompt=SYSTEM_PROMPT,
        name="MyAgent",
    )


@app.entrypoint
async def invoke(payload=None):
    """Main entrypoint — called by AgentCore Runtime on each invocation."""
    query = payload.get("prompt", "Hello!") if payload else "Hello!"
    agent = create_agent()
    result = agent(query)
    return {
        "status": "success",
        "response": result.message["content"][0]["text"],
    }


if __name__ == "__main__":
    app.run()
