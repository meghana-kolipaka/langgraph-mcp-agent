import re
from typing import Any, Literal, TypedDict
from langgraph.graph import END, StateGraph
from src.mcp_server import get_ticket_details


class AgentState(TypedDict):
    query: str
    ticket_id: str
    tool_response: dict[str, Any]
    final_answer: str
    route_taken: str


def extract_ticket_node(state: AgentState) -> dict[str, str]:
    """Node 1: Extracts structured ticket ID (e.g., TCK-101) from user input."""
    match = re.search(r"\bTCK-\d+\b", state["query"], re.IGNORECASE)
    extracted = match.group(0).upper() if match else "UNKNOWN"
    return {"ticket_id": extracted}


def invoke_mcp_tool_node(state: AgentState) -> dict[str, Any]:
    """Node 2: Calls the MCP tool wrapper to retrieve enterprise ticket state."""
    response = get_ticket_details(state["ticket_id"])
    return {"tool_response": response}


def route_tool_outcome(state: AgentState) -> Literal["synthesize_response", "escalate_failure"]:
    """Conditional edge routing based on MCP tool execution status."""
    if state["tool_response"].get("ok") is True:
        return "synthesize_response"
    return "escalate_failure"


def synthesize_response_node(state: AgentState) -> dict[str, str]:
    """Node 3a: Formats verified tool output into an actionable summary."""
    tid = state["ticket_id"]
    data = state["tool_response"]["data"]
    summary = (
        f"[{tid}] Status: {data['status']} | Priority: {data['priority']} | "
        f"Owner: {data['owner']} — Issue: {data['issue']}"
    )
    return {"final_answer": summary, "route_taken": "synthesize_response"}


def escalate_failure_node(state: AgentState) -> dict[str, str]:
    """Node 3b: Handles missing records or tool errors gracefully."""
    error_msg = state["tool_response"].get("error", "Unknown tool error")
    fallback = f"Escalation Required: {error_msg} Please verify the ticket ID or contact Support."
    return {"final_answer": fallback, "route_taken": "escalate_failure"}


def build_agent() -> Any:
    workflow = StateGraph(AgentState)

    workflow.add_node("extract_ticket", extract_ticket_node)
    workflow.add_node("invoke_mcp_tool", invoke_mcp_tool_node)
    workflow.add_node("synthesize_response", synthesize_response_node)
    workflow.add_node("escalate_failure", escalate_failure_node)

    workflow.set_entry_point("extract_ticket")
    workflow.add_edge("extract_ticket", "invoke_mcp_tool")
    workflow.add_conditional_edges("invoke_mcp_tool", route_tool_outcome)
    workflow.add_edge("synthesize_response", END)
    workflow.add_edge("escalate_failure", END)

    return workflow.compile()


agent_app = build_agent()
