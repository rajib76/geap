import os
from google.adk.integrations.agent_registry import AgentRegistry
from google.auth import default
from google.adk.agents import Agent
from google.adk.models import Gemini
from google.genai import types

_, project_id = default()
LOCATION = os.environ.setdefault("GOOGLE_CLOUD_LOCATION", "global")
# MCP_SERVER_NAME = os.environ.get("MCP_SERVER_NAME", "agentregistry-00000000-0000-0000-c0e4-1fb1b552eff8")
os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "True"
registry = AgentRegistry(project_id=project_id, location=LOCATION)

mcp_toolset = registry.get_mcp_toolset(
    f"projects/gen-lang-client-0172427287/locations/global/mcpServers/agentregistry-00000000-0000-0000-c0e4-1fb1b552eff8"
)
print("tools: ", mcp_toolset.get_tools())
root_agent = Agent(
        name="google_drive_agent",
        description=(
            "You are a helpful AI Assistant who can answer questions."
        ),
        model=Gemini(
            model="gemini-flash-latest",
            retry_options=types.HttpRetryOptions(attempts=3),
        ),
        tools=[mcp_toolset],
)