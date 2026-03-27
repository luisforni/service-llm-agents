import uuid
from datetime import datetime

from pydantic import BaseModel


class RunCreate(BaseModel):
    session_id: uuid.UUID
    user_message: str
    account_id: str | None = None


class RunRead(BaseModel):
    id: uuid.UUID
    session_id: uuid.UUID
    user_message: str
    agent_response: str | None
    status: str
    duration_ms: int | None
    created_at: datetime
    completed_at: datetime | None

    model_config = {"from_attributes": True}
