from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List

from db import get_db
from deps import get_current_user
from models import User
from schemas import LeaderboardEntry

router = APIRouter(prefix="/leaderboard", tags=["Leaderboard"])


@router.get("", response_model=List[LeaderboardEntry])
def leaderboard(
    limit: int         = Query(10, ge=1, le=100),
    db: Session        = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Top users by XP within the same age band."""
    users = (
        db.query(User)
        .filter(User.age_band == current_user.age_band, User.is_active == True)
        .order_by(User.xp.desc())
        .limit(limit)
        .all()
    )
    return [
        LeaderboardEntry(
            rank        = idx + 1,
            username    = u.username,
            xp          = u.xp,
            coins       = u.coins,
            badge_count = len(u.badges),
        )
        for idx, u in enumerate(users)
    ]
