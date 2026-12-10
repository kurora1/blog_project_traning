from fastapi import HTTPException, APIRouter, Depends, Query
from sqlalchemy.orm import Session
from datetime import datetime

from app.dependencies import get_db
from app.models import User
from app.schemas import UserCreate, UserOut

router = APIRouter(
    prefix="/users",
    tags=["Users"]
)



