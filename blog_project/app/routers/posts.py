from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from datetime import datetime

from app.dependencies import get_db, get_current_user
from app.models import Post, User
from app.schemas import BlogCreate, BlogOut, BlogUpdate

router = APIRouter(
    prefix="/posts",
    tags=["Posts"]
    )

@router.post("/", response_model=BlogOut, status_code=201)
def create_post(post: BlogCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_post = Post(
        title = post.title,
        content = post.content,
        author = current_user.username,
        created_at = datetime.now().isoformat(),
        updated_at = datetime.now().isoformat()
    )
    db.add(db_post)
    db.commit()
    db.refresh(db_post)
    return db_post

@router.get("/", response_model=List[BlogOut])
def get_posts(
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
    ):
    posts = db.query(Post).order_by(Post.id.asc()).limit(limit).offset(offset).all()
    return posts

@router.get("/{post_id}", response_model=BlogOut)
def get_post_id(post_id: int, db: Session = Depends(get_db)):
    post = db.query(Post).filter(Post.id == post_id).first()
    if post is None:
        raise HTTPException(404, f"пост с id {post_id}, не найден")
    return post

@router.patch("/{post_id}", response_model=BlogOut, status_code=201)
def update_post(post_id: int, post: BlogUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_post = db.query(Post).filter(Post.id == post_id, Post.author == current_user.username).first()
    if db_post is None:
        raise HTTPException(404, f"пост с id {post_id}, не найден")
    data = post.model_dump(exclude_unset=True)
    if len(data) == 0:
        raise HTTPException(400, f"Нечего не поменял")
    
    data["updated_at"] = datetime.now().isoformat()

    for key, values in data.items():
        setattr(db_post, key, values)

    db.commit()
    db.refresh(db_post)
    return db_post

@router.delete("/{post_id}", status_code=200)
def delete_post(post_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> Dict[str, Any]:
    post = db.query(Post).filter(Post.id == post_id, Post.author == current_user.username).first()
    if post is None:
        raise HTTPException(404, f"пост с id {post_id}, не найден")
    db.delete(post)
    db.commit()
    return {
        "post id": post_id,
        "status": "deleted"
        }