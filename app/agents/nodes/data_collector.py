"""
DataCollector node – fetches transaction data from service-transactions.

If service-transactions is unavailable or no account_id is provided,
falls back to demo data so the graph can still run end-to-end.
"""
from datetime import UTC, datetime, timedelta

import httpx

from app.agents.state import AgentState
from app.core.config import settings


async def data_collector_node(state: AgentState) -> AgentState:
    account_id = state.get("account_id")
    errors: list[str] = list(state.get("errors", []))
    transactions: list[dict] = []

    if account_id:
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(
                    f"{settings.TRANSACTIONS_SERVICE_URL}/transactions",
                    params={"account_id": account_id, "size": 100},
                )
                if resp.status_code == 200:
                    data = resp.json()
                    transactions = data.get("items", [])
        except Exception as exc:
            errors.append(f"DataCollector: could not fetch transactions — {exc}")

    if not transactions:
        transactions = _demo_transactions()

    return {**state, "transactions": transactions, "errors": errors}


def _demo_transactions() -> list[dict]:
    now = datetime.now(UTC)
    return [
        {
            "id": "demo-1",
            "amount": 2500.0,
            "transaction_type": "credit",
            "category": "salary",
            "description": "Monthly salary",
            "transaction_date": (now - timedelta(days=30)).isoformat(),
        },
        {
            "id": "demo-2",
            "amount": 950.0,
            "transaction_type": "debit",
            "category": "rent",
            "description": "Apartment rent",
            "transaction_date": (now - timedelta(days=28)).isoformat(),
        },
        {
            "id": "demo-3",
            "amount": 67.50,
            "transaction_type": "debit",
            "category": "food",
            "description": "Supermarket",
            "transaction_date": (now - timedelta(days=5)).isoformat(),
        },
        {
            "id": "demo-4",
            "amount": 300.0,
            "transaction_type": "debit",
            "category": "transfer",
            "description": "Bank transfer",
            "transaction_date": (now - timedelta(days=3)).isoformat(),
        },
        {
            "id": "demo-5",
            "amount": 18000.0,
            "transaction_type": "credit",
            "category": "investment",
            "description": "Large unusual deposit",
            "transaction_date": (now - timedelta(hours=6)).isoformat(),
        },
    ]
