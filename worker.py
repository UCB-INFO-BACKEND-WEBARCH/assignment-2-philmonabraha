import os

from redis import Redis
from rq import Connection, Worker


listen = ["task_notifications"]
redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
connection = Redis.from_url(redis_url)


if __name__ == "__main__":
    with Connection(connection):
        worker = Worker(listen)
        worker.work()
