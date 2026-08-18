from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from db import get_db
from deps import get_current_user
from models import User, AgeBand
from schemas import UserCreate, UserOut, UserProfile, UserUpdate, Token
from auth import get_password_hash, verify_password, create_access_token

router = APIRouter(prefix="/auth", tags=["Auth & Users"])


def _assign_age_band(age: int) -> AgeBand:
    if age <= 10:
        return AgeBand.KIDS
    elif age <= 14:
        return AgeBand.TWEENS
    return AgeBand.TEENS


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(payload: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == payload.email).first():
        raise HTTPException(status_code=409, detail="Email already registered")
    if db.query(User).filter(User.username == payload.username).first():
        raise HTTPException(status_code=409, detail="Username already taken")

    user = User(
        email           = payload.email,
        username        = payload.username,
        hashed_password = get_password_hash(payload.password),
        age             = payload.age,
        age_band        = _assign_age_band(payload.age),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/login", response_model=Token)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == form.username).first()
    if not user or not verify_password(form.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_access_token({"sub": str(user.id)})
    return {"access_token": token, "token_type": "bearer"}


@router.get("/me", response_model=UserProfile)
def me(current_user: User = Depends(get_current_user)):
    return current_user


@router.patch("/me", response_model=UserOut)
def update_me(
    payload: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if payload.email:
        if db.query(User).filter(User.email == payload.email, User.id != current_user.id).first():
            raise HTTPException(status_code=409, detail="Email already taken")
        current_user.email = payload.email
    if payload.username:
        if db.query(User).filter(User.username == payload.username, User.id != current_user.id).first():
            raise HTTPException(status_code=409, detail="Username already taken")
        current_user.username = payload.username
    if payload.age is not None:
        current_user.age      = payload.age
        current_user.age_band = _assign_age_band(payload.age)
    db.commit()
    db.refresh(current_user)
    return current_user
