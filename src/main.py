from src.agent_graph import agent_app


def run_query(user_query: str) -> str:
    initial_state = {
        "query": user_query,
        "ticket_id": "",
        "tool_response": {},
        "final_answer": "",
        "route_taken": "",
    }
    result = agent_app.invoke(initial_state)
    return result["final_answer"]


if __name__ == "__main__":
    sample_queries = [
        "Can you check the status of TCK-101?",
        "Give me an update on tck-103.",
        "What happened to TCK-999?",
    ]
    for q in sample_queries:
        print(f"Query : {q}")
        print(f"Output: {run_query(q)}\n")
