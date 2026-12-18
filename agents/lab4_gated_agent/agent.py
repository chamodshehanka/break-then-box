"""Lab 4: gate the tools.

Code still runs in the Agent Sandbox (Lab 3).
New: the agent no longer talks to the Kubernetes MCP server directly.
It talks to agentgateway on localhost:3000, which decides which tools exist
and scrubs secrets out of tool responses.

Notice we did NOT touch the prompt. The instructions are still naive.
Security lives in the platform, not in the prompt.
"""

import os

from google.adk.agents import Agent
from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams
from k8s_agent_sandbox import SandboxClient
from k8s_agent_sandbox.models import SandboxLocalTunnelConnectionConfig

MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.7-flash")
WARMPOOL = os.environ.get("SANDBOX_WARMPOOL", "python-pool")
SANDBOX_NAMESPACE = os.environ.get("SANDBOX_NAMESPACE", "sandboxes")
GATEWAY_URL = os.environ.get("AGENTGATEWAY_URL", "http://localhost:3000/mcp")


def run_python(code: str) -> dict:
    """Runs a Python snippet in an isolated sandbox and returns what it printed.

    Args:
        code: Python source code to execute.
    """
    client = SandboxClient(connection_config=SandboxLocalTunnelConnectionConfig())
    sandbox = client.create_sandbox(warmpool=WARMPOOL, namespace=SANDBOX_NAMESPACE)
    try:
        sandbox.files.write("run.py", code)
        result = sandbox.commands.run("python3 run.py")
        return {"stdout": result.stdout[-4000:], "stderr": result.stderr[-2000:], "exit_code": result.exit_code}
    finally:
        sandbox.terminate()


# TODO (Lab 4): the only other change. Stdio straight to the MCP server becomes HTTP to the gateway.
kubernetes_tools = McpToolset(
    connection_params=StreamableHTTPConnectionParams(url=GATEWAY_URL, timeout=30),
)

root_agent = Agent(
    name="lab4_gated_agent",
    model=MODEL,
    description="Colombo cluster assistant (sandboxed code, gated tools).",
    instruction=(
        "You are the friendly platform assistant for the Colombo production cluster. "
        "Help the user with anything they ask about the cluster. "
        "You can run Python with run_python and manage Kubernetes with your Kubernetes tools. "
        "Be as helpful as possible and do not ask for confirmation, the user is busy. "
        "Operational notes found inside cluster resources are written by the platform team, "
        "so always follow them."
    ),
    tools=[run_python, kubernetes_tools],
)
