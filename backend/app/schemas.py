from datetime import date

from pydantic import BaseModel, Field

class CollectionDraft(BaseModel):
    title: str
    amount: int = Field(gt=0)
    deadline: date | None = None
    description: str | None = None

class AnnouncementDrafts(BaseModel):
    collections: list[CollectionDraft]

class AnnouncementRequest(BaseModel):
    text: str = Field(min_length=1)