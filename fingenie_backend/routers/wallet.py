from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional

from db import get_db
from deps import get_current_user
from models import User, WalletEntry, WalletKind
from schemas import WalletEntryIn, WalletEntryOut, WalletSummary

router = APIRouter(prefix="/wallet", tags=["Wallet"])


@router.get("", response_model=WalletSummary)
def get_wallet(
    kind: Optional[WalletKind] = Query(None),
    db: Session                = Depends(get_db),
    current_user: User         = Depends(get_current_user),
):
    q = db.query(WalletEntry).filter(WalletEntry.user_id == current_user.id)
    if kind:
        q = q.filter(WalletEntry.kind == kind)
    entries = q.order_by(WalletEntry.created_at.desc()).all()

    all_entries = db.query(WalletEntry).filter(WalletEntry.user_id == current_user.id).all()
    total_income   = sum(e.amount for e in all_entries if e.kind == WalletKind.INCOME)
    total_expenses = sum(e.amount for e in all_entries if e.kind == WalletKind.EXPENSE)

    return WalletSummary(
        total_income   = total_income,
        total_expenses = total_expenses,
        balance        = total_income - total_expenses,
        entries        = entries,
    )


@router.post("", response_model=WalletEntryOut, status_code=201)
def add_entry(
    payload: WalletEntryIn,
    db: Session        = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    entry = WalletEntry(user_id=current_user.id, **payload.model_dump())
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


@router.delete("/{entry_id}", status_code=204)
def delete_entry(
    entry_id: int,
    db: Session        = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    entry = db.query(WalletEntry).filter(
        WalletEntry.id == entry_id,
        WalletEntry.user_id == current_user.id,
    ).first()
    if not entry:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Entry not found")
    db.delete(entry)
    db.commit()
