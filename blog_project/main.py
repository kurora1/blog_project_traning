from fastapi import FastAPI
from app.database import engine, Base
from app.models import Post, Comment, User
from app.routers import posts, comments, auth
from sqlalchemy import inspect


app = FastAPI(title="Blog API")

app.include_router(posts.router)
app.include_router(comments.router)
app.include_router(auth.router)

inspector = inspect(engine)
