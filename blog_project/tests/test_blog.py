import pytest
from fastapi.testclient import TestClient
from app.database import SessionLocal, engine, Base
from main import app

@pytest.fixture
def client():
    Base.metadata.create_all(bind=engine)
    with TestClient(app) as c:
        yield c

    Base.metadata.drop_all(bind=engine)

def test_create_post(client):
    response = client.post("/posts/", json={"title": "Тест", "content": "Тело", "author": "Автор"})
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Тест"
    assert "id" in data

def test_get_post(client):
    response = client.get("/posts/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_get_post_id(client):
    response = client.get("/posts/999")
    assert response.status_code == 404

def test_patch_post(client):
    post_id = client.post("/posts/", json={"title": "Тест", "content": "Тело", "author": "Автор"}).json()
    responce = client.patch(f"/posts/{post_id["id"]}", json={"content": "Обновленое тело"})
    assert responce.status_code == 201
    data = responce.json()
    assert data["content"] == "Обновленое тело"
    assert data["updated_at"] != data["created_at"]

def test_create_comment(client):
    post_id = client.post("/posts/", json={"title": "Тест", "content": "Тело", "author": "Автор"}).json()
    response = client.post(f"/posts/{post_id["id"]}/comments", json={"text": "Тест", "author": "Автор"})
    assert response.status_code == 201
    data = response.json()
    assert data["text"] == "Тест"
    assert "id" in data

def test_patch_comment(client):
    post_id = client.post("/posts/", json={"title": "Тест", "content": "Тело", "author": "Автор"}).json()
    comment_id = client.post(f"/posts/{post_id["id"]}/comments/", json={"text": "Тест", "author": "Автор"}).json()
    response = client.patch(f"/comments/{comment_id["id"]}", json={"text": "Обновление"})
    assert response.status_code == 201
    data = response.json()
    assert data["text"] == "Обновление"
    assert data["updated_at"] != data["created_at"]


def test_delete_post(client):
    post_id = client.post("/posts/", json={"title": "Тест", "content": "Тело", "author": "Автор"}).json()
    response = client.delete(f"/posts/{post_id["id"]}")
    assert response.status_code == 200

def test_patch_post_not_found(client):
    post_id = client.post("/posts/", json={"title": "Тест", "content": "Тело", "author": "Автор"}).json()
    response = client.patch(f"/posts/{post_id["id"]}", json={})
    assert response.status_code == 400
    response = client.patch("/posts/999", json={"content": "Обновленное тело"})
    assert response.status_code == 404