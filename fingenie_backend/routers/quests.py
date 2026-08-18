from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from db import get_db
from deps import get_current_user
from models import User, Quest
from schemas import QuestOut

router = APIRouter(prefix="/quests", tags=["Quests"])


@router.get("", response_model=List[QuestOut])
def list_quests(
    month: Optional[str] = Query(None, description="YYYY-MM format; defaults to current month"),
    db: Session          = Depends(get_db),
    current_user: User   = Depends(get_current_user),
):
    target_month = month or datetime.utcnow().strftime("%Y-%m")
    return (
        db.query(Quest)
        .filter(Quest.month == target_month, Quest.active == True)
        .all()
    )
