from datetime import date

from pydantic import BaseModel, ConfigDict, Field

class CollectionDraft(BaseModel):
    title: str
    amount: int = Field(gt=0)
    deadline: date | None = None
    description: str | None = None

class AnnouncementDrafts(BaseModel):
    collections: list[CollectionDraft]

class AnnouncementRequest(BaseModel):
    text: str = Field(min_length=1)

class CollectionPublic(CollectionDraft):
    slug: str
    model_config = ConfigDict(from_attributes=True)


class CollectionOut(CollectionPublic):
    id: int
    paid_count: int