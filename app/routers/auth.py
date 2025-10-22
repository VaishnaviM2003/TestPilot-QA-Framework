# app/routers/auth.py
from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException, status, Header
from sqlalchemy.orm import Session
from sqlalchemy import or_

from ..db import get_db
from ..models import User
from ..schemas import LoginRequest, LoginResponse, UserOut
from ..security import verify_password, create_access_token, decode_token

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/login", response_model=LoginResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> LoginResponse:
    """
    Authenticate a user and return a JWT token.
    Accepts username or email + password.
    """
    u = payload.username_or_email.strip()
    user = db.query(User).filter(or_(User.username == u, User.email == u)).first()
    if not user or not verify_password(payload.password, str(user.password_hash)):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    token = create_access_token(sub=str(user.id))
    return LoginResponse(access_token=token)

@router.get("/me", response_model=UserOut)
def me(authorization: str | None = Header(default=None), db: Session = Depends(get_db)) -> UserOut:
    """
    Quick check endpoint:
    - Read Bearer token from Authorization header
    - Decode and return the current user
    """
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Missing Bearer token")
    token = authorization.split(" ", 1)[1]
    sub = decode_token(token)
    if not sub:
        raise HTTPException(status_code=401, detail="Invalid/expired token")

    user = db.query(User).get(int(sub))
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user
