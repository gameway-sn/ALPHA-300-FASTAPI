from fastapi import FastAPI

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
def create_post():
    return {"message": "Post creation endpoint"}
