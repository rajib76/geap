from google.adk.integrations.agent_registry import AgentRegistry

registry = AgentRegistry(project_id="gen-lang-client-0172427287", location="global")
servers = (registry.list_mcp_servers())
for s in servers["mcpServers"]:
    print(s["name"], "→", s["displayName"])