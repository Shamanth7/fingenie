from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from db import get_db
from deps import get_current_user
from models import User, Media
from schemas import MediaOut

router = APIRouter(prefix="/media", tags=["Media"])


@router.get("", response_model=List[MediaOut])
def list_media(
    category: Optional[str] = Query(None, description="video / animation"),
    db: Session             = Depends(get_db),
    current_user: User      = Depends(get_current_user),
):
    q = db.query(Media).filter(
        Media.age_band == current_user.age_band,
        Media.active   == True,
    )
    if category:
        q = q.filter(Media.category == category)
    return q.all()
