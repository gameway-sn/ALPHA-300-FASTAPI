
from fastapi import FastAPI, HTTPException, Response, status
from pydantic import BaseModel

app = FastAPI(
    title="Task Manager API",
    version="1.0.0"
)


# REQUEST SCHEMA

class Task(BaseModel):
    title: str
    description: str
    completed: bool = False


# IN-MEMORY STORAGE

tasks = []
next_id = 1


# HELPER FUNCTION

def find_task_index(id: int):
    for index, task in enumerate(tasks):
        if task["id"] == id:
            return index

    raise HTTPException(
        status_code=404,
        detail=f"Task with id {id} was not found"
    )


# READ ALL TASKS

@app.get("/tasks")
def get_tasks():
    return tasks


# CREATE TASK

@app.post(
    "/tasks",
    status_code=status.HTTP_201_CREATED
)
def create_task(task: Task):
    global next_id

    new_task = task.model_dump()
    new_task["id"] = next_id

    tasks.append(new_task)

    next_id += 1

    return new_task


# READ INDIVIDUAL TASK

@app.get("/tasks/{id}")
def get_task(id: int):
    return tasks[find_task_index(id)]


# UPDATE TASK

@app.put("/tasks/{id}")
def update_task(id: int, task: Task):
    index = find_task_index(id)

    updated_task = task.model_dump()
    updated_task["id"] = id

    tasks[index] = updated_task

    return updated_task


# DELETE TASK

@app.delete(
    "/tasks/{id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_task(id: int):
    tasks.pop(find_task_index(id))

    return Response(
        status_code=status.HTTP_204_NO_CONTENT
    )
