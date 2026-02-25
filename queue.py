# queue.py
# Redis priority queue

import redis

redis_client = redis.Redis(
    host="redis",
    port=6379,
    decode_responses=True
)

def enqueue_job(job_id: str, priority: int):
    """
    Add job to Redis sorted set
    Lower number = higher priority
    """
    redis_client.zadd("job_queue", {job_id: priority})