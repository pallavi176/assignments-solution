from sqlmodel import create_engine, Session, select
from typing import List, Optional
import json

from .models import Assignment

DATABASE_URL = "sqlite:///./assignments.db"
engine = create_engine(DATABASE_URL, echo=False)


def init_db():
    from sqlmodel import SQLModel

    SQLModel.metadata.create_all(engine)


def create_assignment(title: str, student: str, content: str, embedding: Optional[str] = None) -> Assignment:
    a = Assignment(title=title, student=student, content=content, embedding=embedding)
    with Session(engine) as s:
        s.add(a)
        s.commit()
        s.refresh(a)
    return a


def get_assignment(aid: int) -> Optional[Assignment]:
    with Session(engine) as s:
        return s.get(Assignment, aid)


def list_assignments() -> List[Assignment]:
    with Session(engine) as s:
        q = select(Assignment).order_by(Assignment.created_at.desc())
        return list(s.exec(q))


def update_assignment_with_feedback(aid: int, feedback: str, embedding: Optional[str] = None) -> Optional[Assignment]:
    with Session(engine) as s:
        a = s.get(Assignment, aid)
        if not a:
            return None
        a.feedback = feedback
        if embedding is not None:
            a.embedding = embedding
        s.add(a)
        s.commit()
        s.refresh(a)
        return a


def search_by_substring(term: str, limit: int = 10):
    # naive fallback search
    term_lower = term.lower()
    with Session(engine) as s:
        q = select(Assignment)
        items = list(s.exec(q))
    matches = [i for i in items if term_lower in (i.title + " " + i.content + " " + i.student).lower()]
    return matches[:limit]
