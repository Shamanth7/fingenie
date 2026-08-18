from sqlalchemy.orm import Session
from models import User, Badge

XP_PER_LESSON        = 50
XP_PER_QUIZ_CORRECT  = 50
COINS_PER_XP         = 0.2   # 5 XP = 1 coin

# (XP threshold, badge name)
BADGE_THRESHOLDS = [
    (100,  "Bronze Saver"),
    (300,  "Silver Saver"),
    (600,  "Gold Saver"),
    (1000, "Platinum Saver"),
    (2000, "Diamond Saver"),
]


def award_xp_and_coins(db: Session, user: User, xp: int) -> tuple[int, int]:
    """
    Add XP and derived coins to a user, check badge thresholds.
    Returns (xp_earned, coins_earned).
    """
    coins = int(xp * COINS_PER_XP)
    user.xp    += xp
    user.coins += coins

    # Check badge thresholds
    existing_badge_names = {b.name for b in user.badges}
    for threshold, name in BADGE_THRESHOLDS:
        if user.xp >= threshold and name not in existing_badge_names:
            db.add(Badge(user_id=user.id, name=name))

    db.commit()
    db.refresh(user)
    return xp, coins
