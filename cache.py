import json
import os
import redis

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
CACHE_KEY = "expense_summary"

client = redis.Redis(
    host=REDIS_HOST,
    port=REDIS_PORT,
    decode_responses=True,
    socket_timeout=2,
)


def get_summary():
    data = client.get(CACHE_KEY)
    return json.loads(data) if data else None


def save_summary(summary):
    # Cache expires after 60 seconds
    client.setex(CACHE_KEY, 60, json.dumps(summary))


def clear_summary():
    client.delete(CACHE_KEY)
