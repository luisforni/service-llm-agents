from typing import TypedDict


class AgentState(TypedDict):
    """
    Shared state flowing through the LangGraph financial analyst graph.

    Each node reads what it needs and writes its outputs back.
    The state is serialised to JSON and stored in the AgentRun record.
    """
    user_message: str
    account_id: str | None
    transactions: list[dict]
    risk_score: dict | None
    technical_analysis: str
    executive_summary: str
    final_response: str
    errors: list[str]
