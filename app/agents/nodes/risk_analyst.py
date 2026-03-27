"""
RiskAnalyst node – fetches risk score and generates technical analysis.
"""
import httpx
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage

from app.agents.state import AgentState
from app.core.config import settings

_SYSTEM_PROMPT = (
    "You are a senior financial risk analyst. "
    "Analyse the transaction data and risk score provided. "
    "Write a clear, technical 2–3 paragraph risk assessment. "
    "Highlight specific signals (velocity, amounts, patterns) and their implications."
)


async def risk_analyst_node(state: AgentState, llm: BaseChatModel) -> AgentState:
    transactions = state.get("transactions", [])
    account_id = state.get("account_id") or "demo-account"
    errors: list[str] = list(state.get("errors", []))
    risk_score: dict | None = None

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            payload = {
                "entity_id": account_id,
                "entity_type": "account",
                "transactions": transactions,
            }
            resp = await client.post(f"{settings.RISK_SERVICE_URL}/scores", json=payload)
            if resp.status_code in (200, 201):
                risk_score = resp.json()
    except Exception as exc:
        errors.append(f"RiskAnalyst: could not reach risk engine — {exc}")

    total_debits = sum(
        float(t.get("amount", 0)) for t in transactions if t.get("transaction_type") == "debit"
    )
    total_credits = sum(
        float(t.get("amount", 0)) for t in transactions if t.get("transaction_type") == "credit"
    )
    tx_summary = (
        f"Transactions: {len(transactions)} total | "
        f"Debits: €{total_debits:,.2f} | Credits: €{total_credits:,.2f}"
    )
    risk_info = (
        f"Risk score: {risk_score.get('score', 'N/A'):.3f}, "
        f"Level: {risk_score.get('level', 'N/A').upper()}"
        if risk_score
        else "Risk score: unavailable (service offline)"
    )

    human_content = (
        f"User query: {state['user_message']}\n\n"
        f"Transaction summary: {tx_summary}\n"
        f"Risk metrics: {risk_info}\n\n"
        "Provide a technical risk analysis."
    )

    try:
        response = await llm.ainvoke(
            [SystemMessage(content=_SYSTEM_PROMPT), HumanMessage(content=human_content)]
        )
        technical_analysis = response.content
    except Exception as exc:
        errors.append(f"RiskAnalyst LLM: {exc}")
        technical_analysis = (
            f"**Automated analysis** (LLM unavailable):\n\n"
            f"{tx_summary}\n{risk_info}"
        )

    return {
        **state,
        "risk_score": risk_score,
        "technical_analysis": technical_analysis,
        "errors": errors,
    }
