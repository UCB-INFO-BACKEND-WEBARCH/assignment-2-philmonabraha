from redis import Redis
from rq import Queue


def get_queue(redis_url):
    connection = Redis.from_url(redis_url)
    return Queue("task_notifications", connection=connection)
