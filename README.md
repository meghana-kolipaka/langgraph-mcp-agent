# Multi-Step Enterprise Workflow Agent (LangGraph + MCP + Pytest)

A typed, stateful agentic workflow built with **LangGraph** and **Model Context Protocol (MCP)** tool wrappers, featuring exponential-backoff retry handling and automated golden-dataset regression testing via **pytest** and **GitHub Actions**.

## Architecture

```text
User Query
   │
   ▼
[ extract_ticket_node ] ──► Parses structured Ticket ID
   │
   ▼
[ invoke_mcp_tool_node ] ──► FastMCP Tool Wrapper (@retry + error handling)
   │
   ├── (ok == True)  ──► [ synthesize_response_node ] ──► Verified Summary
   └── (ok == False) ──► [ escalate_failure_node ]    ──► Graceful Escalation
```

## Quick Start

```bash
# 1. Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the agent CLI
python -m src.main

# 4. Run the golden dataset evaluation suite
pytest -v
```

## Evaluation Results

| Test Case | Input Query | Expected Route | Status |
| :--- | :--- | :--- | :--- |
| Valid High-Priority Ticket | `What is the current status of TCK-101?` | `synthesize_response` | PASS |
| Case-Insensitive Ticket ID | `Check tck-102 resolution details` | `synthesize_response` | PASS |
| Non-Existent Ticket ID | `Look up ticket TCK-999` | `escalate_failure` | PASS |
| Missing Ticket ID | `Check my server status please` | `escalate_failure` | PASS |
