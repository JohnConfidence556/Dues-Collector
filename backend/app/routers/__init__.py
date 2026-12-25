from fastapi import APIRouter, HTTPException

from app.schemas import AnnouncementRequest, CollectionDraft
from app.services.ai import ExtractionError, draft_from_announcement

router = APIRouter(prefix="/collections", tags=["collections"])


@router.post("/draft", response_model=list[CollectionDraft])
def create_drafts(request: AnnouncementRequest):
    try:
        return draft_from_announcement(request.text)
    except ExtractionError as error:
        print(f"Extraction failed: {error}")
        raise HTTPException(
            status_code=422,
            detail="We couldn't find a payment in that message. Please fill in the form by hand.",
        )