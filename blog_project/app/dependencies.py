from app.database import SessionLocal
from fastapi import HTTPException, Depends, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from jose import JWTError
from app.models import User
from app.security import decode_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_current_user(
        token: str = Depends(oauth2_scheme),
        db: Session = Depends(get_db)
    ) -> User:
    try:
        username = decode_token(token)
    except JWTError:
        raise HTTPException(401, f"Токен не распознан")
    user = db.query(User).filter(User.username == username["sub"]).first()
    if user is None:
        raise HTTPException(401, f"пользователь не найден")
    return user