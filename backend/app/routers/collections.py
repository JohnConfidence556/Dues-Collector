from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models
from app.database import get_db
from app.schemas import (
    AnnouncementRequest,
    CollectionDraft,
    CollectionOut,
    CollectionPublic,
)
from app.services.ai import ExtractionError, draft_from_announcement

router = APIRouter(prefix="/collections", tags=["collections"])


def get_test_rep(db: Session) -> models.User:
    # Temporary: replaced by the logged-in rep once login exists.
    rep = db.scalar(select(models.User).where(models.User.email == "rep@example.com"))
    if rep is None:
        rep = models.User(
            name="Test Rep", email="rep@example.com", password_hash="not-a-real-hash"
        )
        db.add(rep)
        db.commit()
        db.refresh(rep)
    return rep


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


@router.post("", response_model=CollectionOut, status_code=201)
def create_collection(data: CollectionDraft, db: Session = Depends(get_db)):
    rep = get_test_rep(db)
    collection = models.Collection(rep_id=rep.id, **data.model_dump())
    db.add(collection)
    db.commit()
    db.refresh(collection)
    return collection


@router.get("", response_model=list[CollectionOut])
def list_collections(db: Session = Depends(get_db)):
    rep = get_test_rep(db)
    query = (
        select(models.Collection)
        .where(models.Collection.rep_id == rep.id)
        .order_by(models.Collection.created_at.desc())
    )
    return db.scalars(query).all()


@router.get("/{slug}", response_model=CollectionPublic)
def get_collection(slug: str, db: Session = Depends(get_db)):
    collection = db.scalar(
        select(models.Collection).where(models.Collection.slug == slug)
    )
    if collection is None:
        raise HTTPException(status_code=404, detail="Collection not found.")
    return collection