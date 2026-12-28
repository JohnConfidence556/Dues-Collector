import secrets

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models
from app.database import get_db
from app.routers.collections import get_test_rep
from app.schemas import PaymentOut, PaymentStart, PaymentStartOut

router = APIRouter(prefix="/collections", tags=["payments"])
dev_router = APIRouter(prefix="/dev", tags=["dev only"])


def get_collection_or_404(db: Session, slug: str) -> models.Collection:
    collection = db.scalar(
        select(models.Collection).where(models.Collection.slug == slug)
    )
    if collection is None:
        raise HTTPException(status_code=404, detail="Collection not found.")
    return collection


@router.post("/{slug}/pay", response_model=PaymentStartOut, status_code=201)
def start_payment(slug: str, data: PaymentStart, db: Session = Depends(get_db)):
    collection = get_collection_or_404(db, slug)
    matric = data.matric_number.upper()

    already_paid = db.scalar(
        select(models.Payment).where(
            models.Payment.collection_id == collection.id,
            models.Payment.matric_number == matric,
            models.Payment.status == "paid",
        )
    )
    if already_paid:
        raise HTTPException(
            status_code=409,
            detail="This matric number has already paid for this collection.",
        )

    payment = models.Payment(
        collection_id=collection.id,
        student_name=data.student_name,
        matric_number=matric,
        student_email=data.student_email,
        reference=f"DUES-{secrets.token_hex(6).upper()}",
    )
    db.add(payment)
    db.commit()
    db.refresh(payment)

    return {
        "reference": payment.reference,
        "amount": collection.amount,
        "title": collection.title,
    }


@router.get("/{slug}/payments", response_model=list[PaymentOut])
def list_payments(slug: str, db: Session = Depends(get_db)):
    collection = get_collection_or_404(db, slug)

    # Only the owning rep may see this list. The test rep stands in until login exists.
    rep = get_test_rep(db)
    if collection.rep_id != rep.id:
        raise HTTPException(status_code=404, detail="Collection not found.")

    query = (
        select(models.Payment)
        .where(models.Payment.collection_id == collection.id)
        .order_by(models.Payment.created_at.desc())
    )
    return db.scalars(query).all()


@dev_router.post("/mark-paid/{reference}")
def dev_mark_paid(reference: str, db: Session = Depends(get_db)):
    payment = db.scalar(
        select(models.Payment).where(models.Payment.reference == reference)
    )
    if payment is None:
        raise HTTPException(status_code=404, detail="Payment not found.")
    payment.status = "paid"
    payment.paid_at = models.utcnow()
    db.commit()
    return {"reference": reference, "status": "paid"}