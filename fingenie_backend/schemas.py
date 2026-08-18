from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional, List
from datetime import datetime
from models import AgeBand, WalletKind


# ─── Auth ─────────────────────────────────────────────────────────────────────

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    user_id: int


# ─── Users ────────────────────────────────────────────────────────────────────

class UserCreate(BaseModel):
    email: EmailStr
    username: str
    password: str
    age: int

    @field_validator("age")
    @classmethod
    def age_range(cls, v):
        if not (8 <= v <= 18):
            raise ValueError("Age must be between 8 and 18")
        return v

    @field_validator("username")
    @classmethod
    def username_length(cls, v):
        if len(v) < 3:
            raise ValueError("Username must be at least 3 characters")
        return v


class UserOut(BaseModel):
    id: int
    email: EmailStr
    username: str
    age: int
    age_band: AgeBand
    xp: int
    coins: int
    created_at: datetime

    model_config = {"from_attributes": True}


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    username: Optional[str] = None
    age: Optional[int] = None


class BadgeOut(BaseModel):
    id: int
    name: str
    awarded_at: datetime

    model_config = {"from_attributes": True}


class UserProfile(UserOut):
    badges: List[BadgeOut] = []


# ─── Lessons ──────────────────────────────────────────────────────────────────

class LessonOut(BaseModel):
    id: int
    title: str
    content: str
    age_band: AgeBand
    topic: str
    video_url: Optional[str]
    points: int
    order: int

    model_config = {"from_attributes": True}


class LessonCreate(BaseModel):
    title: str
    content: str
    age_band: AgeBand
    topic: str
    video_url: Optional[str] = None
    points: int = 50
    order: int = 0


# ─── Quizzes ──────────────────────────────────────────────────────────────────

class QuizOut(BaseModel):
    id: int
    lesson_id: int
    question: str
    options: List[str]
    points: int
    # Note: answer_index & explanation are NOT exposed before answering

    model_config = {"from_attributes": True}


class QuizAnswer(BaseModel):
    quiz_id: int
    answer_index: int


class QuizResult(BaseModel):
    correct: bool
    explanation: Optional[str]
    xp_earned: int
    coins_earned: int
    new_xp: int
    new_coins: int


class QuizCreate(BaseModel):
    lesson_id: int
    question: str
    options: List[str]
    answer_index: int
    explanation: Optional[str] = None
    points: int = 50


# ─── Progress ─────────────────────────────────────────────────────────────────

class ProgressOut(BaseModel):
    lesson_id: int
    completed: bool
    score: float
    updated_at: datetime

    model_config = {"from_attributes": True}


# ─── Tips ─────────────────────────────────────────────────────────────────────

class TipOut(BaseModel):
    id: int
    category: str
    age_band: AgeBand
    text: str

    model_config = {"from_attributes": True}


class TipCreate(BaseModel):
    category: str
    age_band: AgeBand
    text: str


# ─── Groups ───────────────────────────────────────────────────────────────────

class GroupCreate(BaseModel):
    name: str


class GroupOut(BaseModel):
    id: int
    name: str
    owner_id: Optional[int]
    created_at: datetime

    model_config = {"from_attributes": True}


# ─── Quests ───────────────────────────────────────────────────────────────────

class QuestOut(BaseModel):
    id: int
    name: str
    description: Optional[str]
    metric: str
    month: str
    reward_coins: int
    reward_badge: str

    model_config = {"from_attributes": True}


# ─── Wallet ───────────────────────────────────────────────────────────────────

class WalletEntryIn(BaseModel):
    amount: float
    kind: WalletKind
    note: Optional[str] = None
    category: Optional[str] = None

    @field_validator("amount")
    @classmethod
    def positive_amount(cls, v):
        if v <= 0:
            raise ValueError("Amount must be positive")
        return v


class WalletEntryOut(BaseModel):
    id: int
    amount: float
    kind: WalletKind
    note: Optional[str]
    category: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


class WalletSummary(BaseModel):
    total_income: float
    total_expenses: float
    balance: float
    entries: List[WalletEntryOut]


# ─── Leaderboard ──────────────────────────────────────────────────────────────

class LeaderboardEntry(BaseModel):
    rank: int
    username: str
    xp: int
    coins: int
    badge_count: int


# ─── Media ────────────────────────────────────────────────────────────────────

class MediaOut(BaseModel):
    id: int
    title: str
    url: str
    age_band: AgeBand
    category: str

    model_config = {"from_attributes": True}
