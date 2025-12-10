from typing import Optional
from datetime import datetime
from sqlmodel import SQLModel, Field
import uuid as uuid_pkg

class Message(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    conversation_id: str = Field(index=True)
    role: str
    content: str
    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)

def new_conversation_id() -> str:
    return str(uuid_pkg.uuid4())