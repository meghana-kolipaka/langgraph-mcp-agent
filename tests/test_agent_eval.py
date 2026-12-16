import pytest
from src.agent_graph import agent_app
from src.mcp_server import get_ticket_details

GOLDEN_DATASET = [
    (
        "What is the current status of TCK-101?",
        "synthesize_response",
        ["TCK-101", "Open", "Network-Ops", "VPN authentication timeout"],
    ),
    (
        "Check tck-102 resolution details",
        "synthesize_response",
        ["TCK-102", "Resolved", "Core-Infra", "DNS cache"],
    ),
    (
        "Look up ticket TCK-999",
        "escalate_failure",
        ["Escalation Required", "not found"],
    ),
    (
        "Check my server status please",
        "escalate_failure",
        ["Escalation Required", "Missing or invalid ticket ID"],
    ),
]


@pytest.mark.parametrize("query,expected_route,expected_substrings", GOLDEN_DATASET)
def test_agent_golden_evaluation(
    query: str, expected_route: str, expected_substrings: list[str]
) -> None:
    result = agent_app.invoke(
        {
            "query": query,
            "ticket_id": "",
            "tool_response": {},
            "final_answer": "",
            "route_taken": "",
        }
    )
    assert result["route_taken"] == expected_route
    for phrase in expected_substrings:
        assert phrase in result["final_answer"]


def test_mcp_tool_direct_contract() -> None:
    valid = get_ticket_details("TCK-103")
    assert valid["ok"] is True
    assert valid["data"]["owner"] == "DevOps-Platform"

    invalid = get_ticket_details("TCK-000")
    assert invalid["ok"] is False
    assert "error" in invalid
