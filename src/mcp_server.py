from typing import Any
from mcp.server.mcpserver import MCPServer
from tenacity import retry, stop_after_attempt, wait_exponential

mcp = MCPServer("EnterpriseWorkflowMCP")

MOCK_TICKET_DB: dict[str, dict[str, str]] = {
    "TCK-101": {
        "status": "Open",
        "priority": "High",
        "issue": "VPN authentication timeout on Ubuntu 24.04 clients",
        "owner": "Network-Ops",
    },
    "TCK-102": {
        "status": "Resolved",
        "priority": "Medium",
        "issue": "DNS cache stale records causing internal API latency",
        "owner": "Core-Infra",
    },
    "TCK-103": {
        "status": "In Progress",
        "priority": "Critical",
        "issue": "CI/CD runner memory spike during container builds",
        "owner": "DevOps-Platform",
    },
}


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=0.5, min=0.5, max=2),reraise=True,)
def _query_enterprise_api(ticket_id: str) -> dict[str, str]:
    """Simulates an external REST/OAuth call protected by exponential backoff retries."""
    normalized_id = ticket_id.strip().upper()
    if normalized_id not in MOCK_TICKET_DB:
        raise KeyError(f"Ticket '{normalized_id}' not found in enterprise tracker.")
    return MOCK_TICKET_DB[normalized_id]


@mcp.tool()
def get_ticket_details(ticket_id: str) -> dict[str, Any]:
    """MCP tool wrapper that fetches ticket metadata with structured error handling."""
    if not ticket_id or ticket_id == "UNKNOWN":
        return {"ok": False, "error": "Missing or invalid ticket ID in request."}

    try:
        record = _query_enterprise_api(ticket_id)
        return {"ok": True, "ticket_id": ticket_id.upper(), "data": record}
    except Exception as exc:
        return {"ok": False, "ticket_id": ticket_id.upper(), "error": str(exc)}


if __name__ == "__main__":
    mcp.run()
