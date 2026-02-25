# main.py
# FastAPI server using raw SQL

from fastapi import FastAPI
from database import get_db_connection
from queue import enqueue_job
from uuid import uuid4
from datetime import datetime

app = FastAPI()

@app.post("/jobs")
def create_job(
    name: str,
    payload: dict = {},
    priority: int = 5,
    scheduled_at: str | None = None
):
    job_id = str(uuid4())

    conn = get_db_connection()
    cur = conn.cursor()

    # INSERT job into DB
    cur.execute(
        """
        INSERT INTO jobs (id, name, payload, priority, scheduled_at)
        VALUES (%s, %s, %s, %s, %s)
        """,
        (
            job_id,
            name,
            payload,
            priority,
            datetime.fromisoformat(scheduled_at) if scheduled_at else None
        )
    )

    conn.commit()
    cur.close()
    conn.close()

    # If not scheduled, enqueue immediately
    if not scheduled_at:
        enqueue_job(job_id, priority)

    return {"job_id": job_id}

@app.get("/jobs/{job_id}")
def get_job(job_id: str):
    conn = get_db_connection()
    cur = conn.cursor()

    # SELECT job status
    cur.execute(
        "SELECT status, retries FROM jobs WHERE id = %s",
        (job_id,)
    )

    row = cur.fetchone()

    cur.close()
    conn.close()

    if not row:
        return {"error": "Job not found"}

    return {
        "job_id": job_id,
        "status": row[0],
        "retries": row[1]
    }