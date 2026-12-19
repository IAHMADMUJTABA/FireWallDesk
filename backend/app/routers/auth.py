#
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session
from app import config
from app.database import get_db
from app.errors import ok
from app.models.user import User
from app.security.auth import create_token, get_current_user, hash_password, verify_password
from app.security.crypto import decrypt, encrypt
from app.services.audit import log_action

router = APIRouter(prefix="/auth", tags=["auth"])


class RegisterIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)
    phone: str = Field(min_length=7, max_length=20)


class LoginIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=72)


class ChangePasswordIn(BaseModel):
    old_password: str = Field(min_length=1, max_length=72)
    new_password: str = Field(min_length=8, max_length=72)


def user_out(user: User) -> dict:
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "role": user.role,
        "phone": decrypt(user.phone_encrypted),
    }


@router.post("/register", status_code=201)
def register(body: RegisterIn, db: Session = Depends(get_db)):
    old_user = db.query(User).filter(User.email == body.email).first()
    if old_user:
        raise HTTPException(status_code=409, detail="Email already registered")

    user = User(
        name=body.name,
        email=body.email,
        password_hash=hash_password(body.password),
        phone_encrypted=encrypt(body.phone),
        role="user",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return ok(user_out(user))


@router.post("/login")
def login(body: LoginIn, request: Request, response: Response, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == body.email).first()
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Wrong email or password")

    token = create_token(user)
    response.set_cookie(
        key=config.COOKIE_NAME,
        value=token,
        httponly=True,
        secure=config.COOKIE_SECURE,
        samesite="strict",
        max_age=config.JWT_EXPIRE_MINUTES * 60,
    )

    ip = request.client.host if request.client else None
    log_action(db=db, actor_id=user.id, actor_email=user.email, action="login", ip_address=ip)
    db.commit()
    return ok(user_out(user))


@router.post("/logout")
def logout(response: Response, user: User = Depends(get_current_user)):
    response.delete_cookie(config.COOKIE_NAME)
    return ok({"message": "Logged out"})


@router.post("/change-password")
def change_password(body: ChangePasswordIn, request: Request, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not verify_password(body.old_password, user.password_hash):
        raise HTTPException(status_code=400, detail="Old password is wrong")

    user.password_hash = hash_password(body.new_password)
    ip = request.client.host if request.client else None
    log_action(db=db, actor_id=user.id, actor_email=user.email, action="change_password", ip_address=ip)
    db.commit()
    return ok({"message": "Password changed"})


@router.get("/me")
def me(user: User = Depends(get_current_user)):
    return ok(user_out(user))