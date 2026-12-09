"""Parts C & D: database-backed CRUD with safe transaction boundaries."""
from fastapi import FastAPI, HTTPException, Response, status
from pydantic import BaseModel

from database import get_connection

app = FastAPI(title="Posts API - Raw SQL", version="1.0.0")


class Post(BaseModel):
    title: str
    content: str
    published: bool = True


# Ordinary def is intentional: Psycopg's synchronous calls are blocking.
@app.get("/posts")
def get_posts():
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM posts ORDER BY id")
            posts = cursor.fetchall()
    return posts


@app.post("/posts", status_code=status.HTTP_201_CREATED)
def create_post(post: Post):
    with get_connection() as conn:
        with conn.cursor() as cursor:
            # Keep SQL and user-provided values separate.
            cursor.execute(
                """
                INSERT INTO posts (title, content, published)
                VALUES (%s, %s, %s)
                RETURNING *
                """,
                (post.title, post.content, post.published),
            )
            new_post = cursor.fetchone()
    # Psycopg 3 commits on normal exit and closes the connection.
    # If the commit fails, execution never reaches this return.
    return new_post


@app.get("/posts/{id}")
def get_post(id: int):
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM posts WHERE id = %s", (id,))
            post = cursor.fetchone()
    if post is None:
        raise HTTPException(status_code=404, detail=f"Post with id {id} was not found")
    return post


@app.delete("/posts/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id: int):
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM posts WHERE id = %s RETURNING *", (id,))
            deleted_post = cursor.fetchone()
            if deleted_post is None:
                # An exception leaving the connection block triggers rollback.
                raise HTTPException(status_code=404, detail=f"Post with id {id} was not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.put("/posts/{id}")
def update_post(id: int, post: Post):
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                UPDATE posts
                SET title = %s, content = %s, published = %s
                WHERE id = %s
                RETURNING *
                """,
                (post.title, post.content, post.published, id),
            )
            updated_post = cursor.fetchone()
            if updated_post is None:
                raise HTTPException(status_code=404, detail=f"Post with id {id} was not found")
    return updated_post
