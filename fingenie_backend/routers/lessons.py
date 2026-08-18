from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from db import get_db
from deps import get_current_user
from models import User, Lesson, AgeBand
from schemas import LessonOut, LessonCreate

router = APIRouter(prefix="/lessons", tags=["Lessons"])


@router.get("", response_model=List[LessonOut])
def list_lessons(
    topic: Optional[str]     = Query(None, description="Filter by topic"),
    db: Session              = Depends(get_db),
    current_user: User       = Depends(get_current_user),
):
    """Return lessons matching the current user's age band, optionally filtered by topic."""
    q = db.query(Lesson).filter(Lesson.age_band == current_user.age_band)
    if topic:
        q = q.filter(Lesson.topic == topic)
    return q.order_by(Lesson.order).all()


@router.get("/{lesson_id}", response_model=LessonOut)
def get_lesson(
    lesson_id: int,
    db: Session        = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    lesson = db.get(Lesson, lesson_id)
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")
    if lesson.age_band != current_user.age_band:
        raise HTTPException(status_code=403, detail="This lesson is not for your age group")
    return lesson


@router.post("", response_model=LessonOut, status_code=201)
def create_lesson(payload: LessonCreate, db: Session = Depends(get_db)):
    """Admin endpoint to add a new lesson (no auth guard for now — add role check as needed)."""
    lesson = Lesson(**payload.model_dump())
    db.add(lesson)
    db.commit()
    db.refresh(lesson)
    return lesson
