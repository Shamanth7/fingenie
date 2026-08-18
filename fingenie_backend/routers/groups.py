from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from db import get_db
from deps import get_current_user
from models import User, Group, GroupMember
from schemas import GroupCreate, GroupOut

router = APIRouter(prefix="/groups", tags=["Groups"])


@router.get("", response_model=List[GroupOut])
def list_groups(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(Group).all()


@router.post("", response_model=GroupOut, status_code=201)
def create_group(
    payload: GroupCreate,
    db: Session        = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if db.query(Group).filter(Group.name == payload.name).first():
        raise HTTPException(status_code=409, detail="Group name already taken")
    group = Group(name=payload.name, owner_id=current_user.id)
    db.add(group)
    db.flush()
    # auto-add creator as admin
    db.add(GroupMember(group_id=group.id, user_id=current_user.id, role="admin"))
    db.commit()
    db.refresh(group)
    return group


@router.post("/{group_id}/join", status_code=204)
def join_group(
    group_id: int,
    db: Session        = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    group = db.get(Group, group_id)
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")
    existing = db.query(GroupMember).filter(
        GroupMember.group_id == group_id,
        GroupMember.user_id  == current_user.id,
    ).first()
    if existing:
        raise HTTPException(status_code=409, detail="Already a member")
    db.add(GroupMember(group_id=group_id, user_id=current_user.id))
    db.commit()


@router.delete("/{group_id}/leave", status_code=204)
def leave_group(
    group_id: int,
    db: Session        = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    member = db.query(GroupMember).filter(
        GroupMember.group_id == group_id,
        GroupMember.user_id  == current_user.id,
    ).first()
    if not member:
        raise HTTPException(status_code=404, detail="Not a member of this group")
    db.delete(member)
    db.commit()
