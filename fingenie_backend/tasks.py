from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy.orm import Session
from sqlalchemy import extract, func
from db import SessionLocal
from models import Quest, User, WalletEntry, Badge, WalletKind
from datetime import datetime
import logging

logger    = logging.getLogger("fingenie.tasks")
scheduler = BackgroundScheduler(timezone="UTC")


def _compute_savings_winner(db: Session, year: int, month: int) -> User | None:
    """Return the user with the highest income sum in the given month."""
    result = (
        db.query(User.id, func.sum(WalletEntry.amount).label("total"))
        .join(WalletEntry, WalletEntry.user_id == User.id)
        .filter(
            WalletEntry.kind == WalletKind.INCOME,
            extract("year",  WalletEntry.created_at) == year,
            extract("month", WalletEntry.created_at) == month,
        )
        .group_by(User.id)
        .order_by(func.sum(WalletEntry.amount).desc())
        .first()
    )
    if result:
        return db.get(User, result[0])
    return None


def compute_and_award():
    """Run on the 1st of every month; award quest winners."""
    db: Session = SessionLocal()
    now = datetime.utcnow()
    # Award for the *previous* month
    prev_month = now.month - 1 or 12
    prev_year  = now.year if now.month > 1 else now.year - 1
    month_str  = f"{prev_year}-{prev_month:02d}"

    try:
        quests = db.query(Quest).filter(Quest.month == month_str, Quest.active == True).all()
        for quest in quests:
            if quest.metric == "savings":
                winner = _compute_savings_winner(db, prev_year, prev_month)
            else:
                # fallback: highest XP overall
                winner = db.query(User).order_by(User.xp.desc()).first()

            if winner:
                winner.coins += quest.reward_coins
                badge_name    = f"{quest.reward_badge} {month_str}"
                db.add(Badge(user_id=winner.id, name=badge_name))
                db.commit()
                logger.info(f"Quest '{quest.name}' awarded to {winner.username} ({badge_name})")
    except Exception as e:
        logger.error(f"Quest award job failed: {e}")
        db.rollback()
    finally:
        db.close()


scheduler.add_job(compute_and_award, "cron", day=1, hour=0, minute=5)


def start_scheduler():
    if not scheduler.running:
        scheduler.start()
        logger.info("APScheduler started")
