from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ResearchTaskCreate(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    mode: str = Field(default="quick", max_length=20)


class ResearchTaskResponse(BaseModel):
    id: int
    user_id: int
    question: str
    mode: str
    status: str
    progress: int
    result_markdown: str | None = None
    error_message: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
