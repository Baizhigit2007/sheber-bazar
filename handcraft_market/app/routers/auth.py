"""Тіркелу, кіру (OAuth2 + JWT) және ағымдағы пайдаланушы."""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.schemas.user import Token, UserCreate, UserRead
from app.security import create_access_token, get_current_user, hash_password, verify_password

router = APIRouter(prefix="/api/auth", tags=["Аутентификация"])


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED,
             summary="Жаңа сатып алушыны тіркеу")
def register(data: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == data.email.lower()).first():
        raise HTTPException(status.HTTP_409_CONFLICT, "Бұл email бұрын тіркелген")
    user = User(email=data.email.lower(), full_name=data.full_name,
                hashed_password=hash_password(data.password), role="buyer")
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/token", response_model=Token, summary="Кіру және JWT-токен алу")
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == form.username.lower()).first()
    if not user or not verify_password(form.password, user.hashed_password):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Email немесе құпиясөз қате",
                            headers={"WWW-Authenticate": "Bearer"})
    return Token(access_token=create_access_token(user.email, user.role))


@router.get("/me", response_model=UserRead, summary="Ағымдағы пайдаланушы")
def me(user: User = Depends(get_current_user)):
    return user
