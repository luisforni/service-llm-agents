import uuid

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.session import SessionCreate, SessionRead
from app.services.agent_service import AgentService

router = APIRouter(prefix="/sessions", tags=["sessions"])


def _get_agent_service(request: Request) -> AgentService:
    return request.app.state.agent_service


@router.post("/", response_model=SessionRead, status_code=status.HTTP_201_CREATED)
async def create_session(
    data: SessionCreate,
    db: AsyncSession = Depends(get_db),
    svc: AgentService = Depends(_get_agent_service),
) -> SessionRead:
    session = await svc.create_session(data.user_id, db)
    return SessionRead.model_validate(session)


@router.get("/{session_id}", response_model=SessionRead)
async def get_session(
    session_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    svc: AgentService = Depends(_get_agent_service),
) -> SessionRead:
    session = await svc.get_session(session_id, db)
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")
    return SessionRead.model_validate(session)
