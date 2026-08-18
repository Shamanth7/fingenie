from sqlalchemy import (
    Column, Integer, String, ForeignKey, DateTime,
    Boolean, Text, Enum, Float, UniqueConstraint, JSON,
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from db import Base
import enum


# ─── Enums ────────────────────────────────────────────────────────────────────

class AgeBand(str, enum.Enum):
    KIDS   = "8-10"
    TWEENS = "11-14"
    TEENS  = "14-18"


class WalletKind(str, enum.Enum):
    INCOME  = "income"
    EXPENSE = "expense"
    VIRTUAL = "virtual"


# ─── Users & Auth ─────────────────────────────────────────────────────────────

class User(Base):
    __tablename__ = "users"

    id              = Column(Integer, primary_key=True, index=True)
    email           = Column(String, unique=True, index=True, nullable=False)
    username        = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    age             = Column(Integer, nullable=False)
    age_band        = Column(Enum(AgeBand), nullable=False)
    created_at      = Column(DateTime(timezone=True), server_default=func.now())
    xp              = Column(Integer, default=0)
    coins           = Column(Integer, default=0)  # GenieCoins
    is_active       = Column(Boolean, default=True)

    badges        = relationship("Badge",        back_populates="user", cascade="all, delete-orphan")
    progress      = relationship("Progress",     back_populates="user", cascade="all, delete-orphan")
    wallet_entries= relationship("WalletEntry",  back_populates="user", cascade="all, delete-orphan")


class Badge(Base):
    __tablename__ = "badges"

    id          = Column(Integer, primary_key=True)
    user_id     = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    name        = Column(String, nullable=False)
    awarded_at  = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="badges")


# ─── Lessons & Quizzes ────────────────────────────────────────────────────────

class Lesson(Base):
    __tablename__ = "lessons"

    id        = Column(Integer, primary_key=True)
    title     = Column(String, nullable=False)
    content   = Column(Text, nullable=False)   # Markdown / HTML
    age_band  = Column(Enum(AgeBand), nullable=False)
    topic     = Column(String, nullable=False)  # savings / budgeting / investment / etc.
    video_url = Column(String, nullable=True)
    points    = Column(Integer, default=50)
    order     = Column(Integer, default=0)      # display order within age band

    quizzes  = relationship("Quiz",     back_populates="lesson", cascade="all, delete-orphan")
    progress = relationship("Progress", back_populates="lesson", cascade="all, delete-orphan")


class Quiz(Base):
    __tablename__ = "quizzes"

    id           = Column(Integer, primary_key=True)
    lesson_id    = Column(Integer, ForeignKey("lessons.id", ondelete="CASCADE"), nullable=False)
    question     = Column(Text, nullable=False)
    options      = Column(JSON, nullable=False)   # list[str]  (stored as JSON array)
    answer_index = Column(Integer, nullable=False)
    explanation  = Column(Text, nullable=True)    # shown after answering
    points       = Column(Integer, default=50)

    lesson = relationship("Lesson", back_populates="quizzes")


# ─── Progress ─────────────────────────────────────────────────────────────────

class Progress(Base):
    __tablename__ = "progress"

    id         = Column(Integer, primary_key=True)
    user_id    = Column(Integer, ForeignKey("users.id",   ondelete="CASCADE"), nullable=False)
    lesson_id  = Column(Integer, ForeignKey("lessons.id", ondelete="CASCADE"), nullable=False)
    completed  = Column(Boolean, default=False)
    score      = Column(Float, default=0.0)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    __table_args__ = (
        UniqueConstraint("user_id", "lesson_id", name="uq_user_lesson"),
    )

    user   = relationship("User",   back_populates="progress")
    lesson = relationship("Lesson", back_populates="progress")


# ─── Tips ─────────────────────────────────────────────────────────────────────

class Tip(Base):
    __tablename__ = "tips"

    id       = Column(Integer, primary_key=True)
    category = Column(String, nullable=False)   # pocket / family / chores
    age_band = Column(Enum(AgeBand), nullable=False)
    text     = Column(Text, nullable=False)
    active   = Column(Boolean, default=True)


# ─── Groups ───────────────────────────────────────────────────────────────────

class Group(Base):
    __tablename__ = "groups"

    id         = Column(Integer, primary_key=True)
    name       = Column(String, unique=True, nullable=False)
    owner_id   = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    members = relationship("GroupMember", back_populates="group", cascade="all, delete-orphan")


class GroupMember(Base):
    __tablename__ = "group_members"

    id       = Column(Integer, primary_key=True)
    group_id = Column(Integer, ForeignKey("groups.id", ondelete="CASCADE"), nullable=False)
    user_id  = Column(Integer, ForeignKey("users.id",  ondelete="CASCADE"), nullable=False)
    role     = Column(String, default="member")   # member / admin

    __table_args__ = (
        UniqueConstraint("group_id", "user_id", name="uq_group_user"),
    )

    group = relationship("Group", back_populates="members")


# ─── Quests ───────────────────────────────────────────────────────────────────

class Quest(Base):
    __tablename__ = "quests"

    id           = Column(Integer, primary_key=True)
    name         = Column(String, nullable=False)
    description  = Column(Text, nullable=True)
    metric       = Column(String, nullable=False)   # savings / quiz_score / xp
    month        = Column(String, nullable=False)   # YYYY-MM
    reward_coins = Column(Integer, default=200)
    reward_badge = Column(String, default="Monthly Winner")
    active       = Column(Boolean, default=True)


# ─── Wallet ───────────────────────────────────────────────────────────────────

class WalletEntry(Base):
    __tablename__ = "wallet_entries"

    id         = Column(Integer, primary_key=True)
    user_id    = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    amount     = Column(Float, nullable=False)
    kind       = Column(Enum(WalletKind), nullable=False)
    note       = Column(String, nullable=True)
    category   = Column(String, nullable=True)   # food / transport / savings / etc.
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="wallet_entries")


# ─── Media ────────────────────────────────────────────────────────────────────

class Media(Base):
    __tablename__ = "media"

    id       = Column(Integer, primary_key=True)
    title    = Column(String, nullable=False)
    url      = Column(String, nullable=False)
    age_band = Column(Enum(AgeBand), nullable=False)
    category = Column(String, nullable=False)   # video / animation
    active   = Column(Boolean, default=True)
