# scheduler.py
# Enqueues scheduled jobs when time arrives

import time
from datetime import datetime
from database import get_db_connection
from queue import enqueue_job

def run_scheduler():
    print("Scheduler started...")

    while True:
        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute(
            """
            SELECT id, priority
            FROM jobs
            WHERE status = 'PENDING'
            AND scheduled_at IS NOT NULL
            AND scheduled_at <= %s
            """,
            (datetime.utcnow(),)
        )

        jobs = cur.fetchall()

        for job_id, priority in jobs:
            enqueue_job(str(job_id), priority)

            # Remove scheduled_at so it doesn't repeat
            cur.execute(
                "UPDATE jobs SET scheduled_at = NULL WHERE id = %s",
                (job_id,)
            )

        conn.commit()
        cur.close()
        conn.close()

        time.sleep(60)

if __name__ == "__main__":
    run_scheduler()