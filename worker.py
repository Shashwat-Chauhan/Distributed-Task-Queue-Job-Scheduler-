# worker.py
# Worker picks jobs from Redis and executes them

import time
from database import get_db_connection
from queue import redis_client, enqueue_job

def run_worker():
    print("Worker started...")

    while True:
        job_data = redis_client.zpopmin("job_queue")

        if not job_data:
            time.sleep(1)
            continue

        job_id = job_data[0][0]

        conn = get_db_connection()
        cur = conn.cursor()

        # Fetch job
        cur.execute(
            "SELECT retries, max_retries, priority FROM jobs WHERE id = %s",
            (job_id,)
        )

        job = cur.fetchone()

        if not job:
            cur.close()
            conn.close()
            continue

        retries, max_retries, priority = job

        try:
            # Mark RUNNING
            cur.execute(
                "UPDATE jobs SET status = 'RUNNING' WHERE id = %s",
                (job_id,)
            )
            conn.commit()

            print(f"Executing job {job_id}")
            time.sleep(5)  # simulate work

            # Mark SUCCESS
            cur.execute(
                "UPDATE jobs SET status = 'SUCCESS' WHERE id = %s",
                (job_id,)
            )

        except Exception:
            retries += 1

            if retries >= max_retries:
                cur.execute(
                    "UPDATE jobs SET status = 'FAILED', retries = %s WHERE id = %s",
                    (retries, job_id)
                )
            else:
                cur.execute(
                    "UPDATE jobs SET retries = %s WHERE id = %s",
                    (retries, job_id)
                )
                enqueue_job(job_id, priority)

        conn.commit()
        cur.close()
        conn.close()

if __name__ == "__main__":
    run_worker()