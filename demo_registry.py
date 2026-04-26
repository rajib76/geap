"""
Demonstrates each AgentRegistry method.
Run: .venv/bin/python demo_registry.py
"""

import asyncio
import json
import logging
import os
import sys
import warnings

logging.disable(logging.WARNING)

from dotenv import load_dotenv

# authlib forcibly sets warnings.simplefilter("always") at module import time,
# so the only reliable way to suppress it is to redirect stderr around the import.
_stderr = sys.stderr
sys.stderr = open(os.devnull, "w")
from google.adk.integrations.agent_registry import AgentRegistry
sys.stderr = _stderr

warnings.filterwarnings("ignore", category=UserWarning)

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), ".env"))

PROJECT_ID = os.environ.get("GOOGLE_CLOUD_PROJECT", "gen-lang-client-0172427287")
LOCATION = os.environ.get("GOOGLE_CLOUD_LOCATION", "global")
MCP_SERVER = f"projects/{PROJECT_ID}/locations/{LOCATION}/mcpServers/agentregistry-00000000-0000-0000-46e6-4bd3910f8a1c"

registry = AgentRegistry(project_id=PROJECT_ID, location=LOCATION)


def section(title):
    print(f"\n{'=' * 60}")
    print(f"  {title}")
    print('=' * 60)


# ── 1. list_mcp_servers ──────────────────────────────────────────
section("1. list_mcp_servers() — all servers")
result = registry.list_mcp_servers()
for s in result.get("mcpServers", []):
    print(f"  name        : {s['name']}")
    print(f"  displayName : {s.get('displayName')}")
    print(f"  description : {s.get('description')}")
    tools = s.get("tools", [])
    print(f"  tools       : {[t['name'] for t in tools]}")
    print()

section("1b. list_mcp_servers(filter_str) — filter by displayName")
result = registry.list_mcp_servers(filter_str='displayName="GDRIVE_MCP_SERVER"')
servers = result.get("mcpServers", [])
print(f"  matched {len(servers)} server(s)")
for s in servers:
    print(f"  → {s['name']}")


# ── 2. get_mcp_server ────────────────────────────────────────────
section("2. get_mcp_server(name) — full metadata for one server")
server = registry.get_mcp_server(MCP_SERVER)
print(f"  displayName   : {server.get('displayName')}")
print(f"  description   : {server.get('description')}")
interfaces = server.get("interfaces", [])
for i in interfaces:
    print(f"  endpoint url  : {i.get('url')}")
    print(f"  binding       : {i.get('protocolBinding')}")
tools = server.get("tools", [])
print(f"  tools declared: {[t['name'] for t in tools]}")


# ── 3. get_mcp_toolset ───────────────────────────────────────────
section("3. get_mcp_toolset(name) — build toolset + list live tools")
toolset = registry.get_mcp_toolset(MCP_SERVER)
print(f"  type          : {type(toolset).__name__}")
print(f"  prefix        : {toolset.tool_name_prefix}")
print(f"  endpoint      : {toolset._connection_params.url}")
print(f"  resource id   : {toolset.destination_resource_id}")
print()

async def list_live_tools():
    try:
        tools = await toolset.get_tools()
        print(f"  tools/list returned {len(tools)} tool(s):")
        for t in tools:
            print(f"    • {t.name}")
            print(f"      {t.description[:80].strip()}...")
    finally:
        await toolset.close()

asyncio.run(list_live_tools())


# ── 4. list_agents ───────────────────────────────────────────────
section("4. list_agents() — all registered A2A agents")
result = registry.list_agents()
for a in result.get("agents", []):
    print(f"  name        : {a['name']}")
    print(f"  displayName : {a.get('displayName')}")
    print(f"  description : {a.get('description', '')[:80]}")
    skills = a.get("skills", [])
    print(f"  skills      : {[s['name'] for s in skills]}")
    print()

section("4b. list_agents(filter_str) — filter by displayName")
result = registry.list_agents(filter_str='displayName="Workspace Agent"')
agents = result.get("agents", [])
print(f"  matched {len(agents)} agent(s)")
for a in agents:
    print(f"  → {a['name']}")


# ── 5. get_remote_a2a_agent ──────────────────────────────────────
section("5. get_remote_a2a_agent(name) — build a callable A2A agent")
all_agents = registry.list_agents().get("agents", [])
if all_agents:
    agent_resource = all_agents[0]["name"]
    remote_agent = registry.get_remote_a2a_agent(agent_resource)
    print(f"  type        : {type(remote_agent).__name__}")
    print(f"  name        : {remote_agent.name}")
    print(f"  description : {remote_agent.description[:80]}")
    card = remote_agent._agent_card
    print(f"  url         : {card.url}")
    print(f"  skills      : {[s.name for s in card.skills]}")
else:
    print("  no agents registered")


# ── 6. list_endpoints / get_endpoint ────────────────────────────
section("6. list_endpoints() — model endpoints")
result = registry.list_endpoints()
endpoints = result.get("endpoints", [])
if endpoints:
    for e in endpoints:
        print(f"  name        : {e['name']}")
        print(f"  displayName : {e.get('displayName')}")
    print()
    section("6b. get_endpoint(name) — one endpoint detail")
    ep = registry.get_endpoint(endpoints[0]["name"])
    print(json.dumps(ep, indent=2))
else:
    print("  no endpoints registered")
