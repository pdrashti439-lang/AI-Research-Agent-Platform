
from redis import Redis
from rq import Queue


# Connect to Redis for background job processing
redis_connection = Redis.from_url(
    "redis://localhost:6379/0"
)


# Create the research queue
research_queue = Queue(
    "research",
    connection=redis_connection
)
