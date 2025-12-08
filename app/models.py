from typing import Optional
from sqlmodel import SQLModel, Field
import datetime


class Assignment(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    student: str
    content: str
    feedback: Optional[str] = None
    created_at: datetime.datetime = Field(default_factory=datetime.datetime.utcnow)
    # Embedding stored as JSON string (optional, for RAG)
    embedding: Optional[str] = None
