from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from db import get_db
from deps import get_current_user
from models import User, Lesson, Progress
from schemas import ProgressOut
from gamification import award_xp_and_coins, XP_PER_LESSON

router = APIRouter(prefix="/progress", tags=["Progress"])


@router.get("", response_model=List[ProgressOut])
def my_progress(
    db: Session        = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return db.query(Progress).filter(Progress.user_id == current_user.id).all()


@router.post("/complete/{lesson_id}", response_model=ProgressOut)
def complete_lesson(
    lesson_id: int,
    db: Session        = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    lesson = db.get(Lesson, lesson_id)
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")

    progress = (
        db.query(Progress)
        .filter(Progress.user_id == current_user.id, Progress.lesson_id == lesson_id)
        .first()
    )

    if progress and progress.completed:
        raise HTTPException(status_code=409, detail="Lesson already completed")

    if not progress:
        progress = Progress(user_id=current_user.id, lesson_id=lesson_id)
        db.add(progress)

    progress.completed = True
    db.commit()

    # Award XP for completing the lesson
    award_xp_and_coins(db, current_user, XP_PER_LESSON)
    db.refresh(progress)
    return progress
