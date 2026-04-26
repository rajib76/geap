import asyncio
from google.adk.integrations.agent_registry import AgentRegistry

registry = AgentRegistry(project_id='gen-lang-client-0172427287', location='global')
toolset = registry.get_mcp_toolset(
    'projects/gen-lang-client-0172427287/locations/global/mcpServers/agentregistry-00000000-0000-0000-c0e4-1fb1b552eff8'
)


async def main():
    tools = await toolset.get_tools()
    for t in tools:
        print(f'{t.name}: {t.description[:80]}')


asyncio.run(main())