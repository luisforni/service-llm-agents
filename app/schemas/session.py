import uuid
from datetime import datetime

from pydantic import BaseModel


class SessionCreate(BaseModel):
    user_id: uuid.UUID


class SessionRead(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}
