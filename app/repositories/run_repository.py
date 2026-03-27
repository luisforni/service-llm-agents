import uuid
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.run import AgentRun


class RunRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def create(self, session_id: uuid.UUID, user_message: str) -> AgentRun:
        run = AgentRun(session_id=session_id, user_message=user_message, status="running")
        self._db.add(run)
        await self._db.commit()
        await self._db.refresh(run)
        return run

    async def get_by_id(self, run_id: uuid.UUID) -> AgentRun | None:
        result = await self._db.execute(select(AgentRun).where(AgentRun.id == run_id))
        return result.scalar_one_or_none()

    async def complete(
        self, run_id: uuid.UUID, response: str, state: dict, duration_ms: int
    ) -> AgentRun:
        run = await self.get_by_id(run_id)
        if run is None:
            raise ValueError(f"Run {run_id} not found")
        run.agent_response = response
        run.graph_state_json = state
        run.status = "completed"
        run.duration_ms = duration_ms
        run.completed_at = datetime.now(UTC)
        await self._db.commit()
        await self._db.refresh(run)
        return run

    async def fail(self, run_id: uuid.UUID, error: str) -> AgentRun:
        run = await self.get_by_id(run_id)
        if run is None:
            raise ValueError(f"Run {run_id} not found")
        run.status = "failed"
        run.error_message = error
        run.completed_at = datetime.now(UTC)
        await self._db.commit()
        await self._db.refresh(run)
        return run
