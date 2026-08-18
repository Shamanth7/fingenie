from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional
import random

from db import get_db
from deps import get_current_user
from models import User, Tip
from schemas import TipOut, TipCreate

router = APIRouter(prefix="/tips", tags=["Tips"])


@router.get("", response_model=List[TipOut])
def list_tips(
    category: Optional[str] = Query(None),
    db: Session             = Depends(get_db),
    current_user: User      = Depends(get_current_user),
):
    q = db.query(Tip).filter(Tip.age_band == current_user.age_band, Tip.active == True)
    if category:
        q = q.filter(Tip.category == category)
    return q.all()


@router.get("/random", response_model=TipOut)
def random_tip(
    db: Session        = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    tips = db.query(Tip).filter(Tip.age_band == current_user.age_band, Tip.active == True).all()
    if not tips:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="No tips available for your age group")
    return random.choice(tips)


@router.post("", response_model=TipOut, status_code=201)
def create_tip(payload: TipCreate, db: Session = Depends(get_db)):
    tip = Tip(**payload.model_dump())
    db.add(tip)
    db.commit()
    db.refresh(tip)
    return tip
