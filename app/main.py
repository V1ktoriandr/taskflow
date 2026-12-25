import os
import time
from contextlib import asynccontextmanager

import psycopg
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from psycopg.rows import dict_row

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL environment variable is missing")


def get_connection():
    return psycopg.connect(
        DATABASE_URL,
        row_factory=dict_row
    )


def initialize_database():
    attempts = 30

    for attempt in range(1, attempts + 1):
        try:
            with get_connection() as connection:
                connection.execute("""
                    CREATE TABLE IF NOT EXISTS tasks (
                        id SERIAL PRIMARY KEY,
                        title VARCHAR(120) NOT NULL,
                        description TEXT,
                        completed BOOLEAN NOT NULL DEFAULT FALSE,
                        created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                    )
                """)

            print("Database initialized successfully.")
            return

        except psycopg.OperationalError:
            print(f"Waiting for PostgreSQL ({attempt}/{attempts})...")
            time.sleep(2)

    raise RuntimeError("Could not connect to PostgreSQL")


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield


app = FastAPI(
    title="TaskFlow API",
    description="REST API for managing personal tasks.",
    version="1.0.0",
    lifespan=lifespan
)


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=1000)


@app.get("/")
def root():
    return {
        "application": "TaskFlow API",
        "version": "1.0.0",
        "documentation": "/docs"
    }


@app.get("/health")
def health():
    try:
        with get_connection() as connection:
            connection.execute("SELECT 1")

        return {
            "status": "healthy",
            "database": "connected"
        }

    except psycopg.Error:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )


@app.get("/tasks")
def get_tasks():
    with get_connection() as connection:
        tasks = connection.execute(
            "SELECT * FROM tasks ORDER BY id"
        ).fetchall()

    return {"tasks": tasks, "count": len(tasks)}


@app.post("/tasks", status_code=status.HTTP_201_CREATED)
def create_task(task: TaskCreate):
    with get_connection() as connection:
        result = connection.execute(
            """
            INSERT INTO tasks (title, description)
            VALUES (%s, %s)
            RETURNING *
            """,
            (task.title, task.description)
        ).fetchone()

    return result


@app.patch("/tasks/{task_id}/complete")
def complete_task(task_id: int):
    with get_connection() as connection:
        result = connection.execute(
            """
            UPDATE tasks
            SET completed = TRUE
            WHERE id = %s
            RETURNING *
            """,
            (task_id,)
        ).fetchone()

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return result


@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    with get_connection() as connection:
        result = connection.execute(
            """
            DELETE FROM tasks
            WHERE id = %s
            RETURNING id
            """,
            (task_id,)
        ).fetchone()

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return {
        "message": "Task deleted successfully",
        "task_id": task_id
    }
