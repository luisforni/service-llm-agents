import time
import uuid

from langchain_core.language_models import BaseChatModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.financial_analyst import build_financial_analyst_graph
from app.agents.state import AgentState
from app.models.run import AgentRun
from app.models.session import AgentSession
from app.repositories.run_repository import RunRepository
from app.repositories.session_repository import SessionRepository


class AgentService:
    """
    Orchestrates the LangGraph pipeline for a given user session.

    The LLM is injected at construction time via LLMProviderFactory (DIP).
    The compiled graph is cached so it is not rebuilt on every request.
    """

    def __init__(self, llm: BaseChatModel) -> None:
        self._graph = build_financial_analyst_graph(llm)

    async def create_session(self, user_id: uuid.UUID, db: AsyncSession) -> AgentSession:
        repo = SessionRepository(db)
        return await repo.create(user_id)

    async def get_session(self, session_id: uuid.UUID, db: AsyncSession) -> AgentSession | None:
        repo = SessionRepository(db)
        return await repo.get_by_id(session_id)

    async def run_agent(
        self,
        session_id: uuid.UUID,
        user_message: str,
        account_id: str | None,
        db: AsyncSession,
    ) -> AgentRun:
        run_repo = RunRepository(db)
        run = await run_repo.create(session_id, user_message)

        start = time.monotonic()
        try:
            initial_state: AgentState = {
                "user_message": user_message,
                "account_id": account_id,
                "transactions": [],
                "risk_score": None,
                "technical_analysis": "",
                "executive_summary": "",
                "final_response": "",
                "errors": [],
            }
            final_state = await self._graph.ainvoke(initial_state)
            duration_ms = int((time.monotonic() - start) * 1000)

            storable_state = {
                k: v
                for k, v in final_state.items()
                if k not in ("transactions",)
            }

            return await run_repo.complete(
                run_id=run.id,
                response=final_state.get("final_response", ""),
                state=storable_state,
                duration_ms=duration_ms,
            )
        except Exception as exc:
            duration_ms = int((time.monotonic() - start) * 1000)
            return await run_repo.fail(run.id, str(exc))
