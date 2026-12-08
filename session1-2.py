
from typing import Annotated
from fastapi import FastAPI, Body

app = FastAPI()


@app.get("/")
def root():
    return {"message": "Welcome to our social media API"}


@app.get("/posts")
def get_posts():
    return {
        "posts": [
            {
                "id": 1,
                "title": "Learning Python",
                "published": True
            },
            {
                "id": 2,
                "title": "Learning FastAPI",
                "published": False
            }
        ]
    }


@app.get("/users")
def get_users():
    return {
        "users": [
            {"id": 1, "name": "Arun"},
            {"id": 2, "name": "Priya"}
        ]
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/posts")
def create_post(payload: Annotated[dict, Body()]):
    return {
        "message": "Post received successfully",
        "post": {
            "title": payload["title"],
            "content": payload["content"]
        }
    }
