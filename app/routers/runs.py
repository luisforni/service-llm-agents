import uuid

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.repositories.run_repository import RunRepository
from app.schemas.run import RunCreate, RunRead
from app.services.agent_service import AgentService

router = APIRouter(prefix="/runs", tags=["runs"])


def _get_agent_service(request: Request) -> AgentService:
    return request.app.state.agent_service


@router.post("/", response_model=RunRead, status_code=status.HTTP_201_CREATED)
async def create_run(
    data: RunCreate,
    db: AsyncSession = Depends(get_db),
    svc: AgentService = Depends(_get_agent_service),
) -> RunRead:
    run = await svc.run_agent(
        session_id=data.session_id,
        user_message=data.user_message,
        account_id=data.account_id,
        db=db,
    )
    return RunRead.model_validate(run)


@router.get("/{run_id}", response_model=RunRead)
async def get_run(
    run_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> RunRead:
    repo = RunRepository(db)
    run = await repo.get_by_id(run_id)
    if not run:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Run not found")
    return RunRead.model_validate(run)
