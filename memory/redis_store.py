import json
import os

import redis

class RedisStore:

    def __init__(self):
        redis_host = os.getenv("REDIS_HOST", "localhost")
        redis_port = int(os.getenv("REDIS_PORT", "6379"))
        self.r = redis.Redis(host=redis_host, port=redis_port, decode_responses=True)

    def get_state(self):
        data = self.r.get("career:state")
        return json.loads(data) if data else {}

    def save_week(self, plan, feedback):
        self.r.set("career:last_plan", json.dumps(plan))
        self.r.set("career:last_feedback", json.dumps(feedback))
