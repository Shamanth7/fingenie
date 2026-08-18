from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from db import get_db
from deps import get_current_user
from models import User, Quiz, Lesson, Progress
from schemas import QuizOut, QuizAnswer, QuizResult, QuizCreate
from gamification import award_xp_and_coins, XP_PER_QUIZ_CORRECT

router = APIRouter(prefix="/quizzes", tags=["Quizzes"])


@router.get("/lesson/{lesson_id}", response_model=List[QuizOut])
def get_quiz_for_lesson(
    lesson_id: int,
    db: Session        = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    lesson = db.get(Lesson, lesson_id)
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")
    quizzes = db.query(Quiz).filter(Quiz.lesson_id == lesson_id).all()
    return quizzes


@router.post("/answer", response_model=QuizResult)
def submit_answer(
    payload: QuizAnswer,
    db: Session        = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    quiz = db.get(Quiz, payload.quiz_id)
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")

    correct = payload.answer_index == quiz.answer_index
    xp_earned = coins_earned = 0

    if correct:
        xp_earned, coins_earned = award_xp_and_coins(db, current_user, XP_PER_QUIZ_CORRECT)

        # Update progress for the parent lesson
        progress = (
            db.query(Progress)
            .filter(Progress.user_id == current_user.id, Progress.lesson_id == quiz.lesson_id)
            .first()
        )
        if progress:
            # Average score across quiz attempts (simplified)
            progress.score = min(100.0, progress.score + quiz.points)
        else:
            db.add(Progress(user_id=current_user.id, lesson_id=quiz.lesson_id, score=float(quiz.points)))
        db.commit()

    return QuizResult(
        correct      = correct,
        explanation  = quiz.explanation,
        xp_earned    = xp_earned,
        coins_earned = coins_earned,
        new_xp       = current_user.xp,
        new_coins    = current_user.coins,
    )


@router.post("", response_model=QuizOut, status_code=201)
def create_quiz(payload: QuizCreate, db: Session = Depends(get_db)):
    quiz = Quiz(**payload.model_dump())
    db.add(quiz)
    db.commit()
    db.refresh(quiz)
    return quiz
