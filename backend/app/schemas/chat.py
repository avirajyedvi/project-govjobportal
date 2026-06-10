from typing import Optional
from pydantic import BaseModel


class ChatRequest(BaseModel):
    message: str


class JobSource(BaseModel):
    id: str
    title: str
    department: str
    source_name: Optional[str] = None
    deadline: Optional[str] = None
    vacancies: Optional[int] = None


class ChatResponse(BaseModel):
    answer: str
    mode: str                      # "demo" or "live"
    model: Optional[str] = None    # e.g. "openai/gpt-4o-mini" when live
    sources: list[JobSource] = []
    suggestions: list[str] = []
