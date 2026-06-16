import redis
import json
import logging

logger = logging.getLogger(__name__)

class CacheManager:
    def __init__(self, host='localhost', port=6379):
        try:
            self.client = redis.Redis(
                host=host,
                port=port,
                decode_responses=True
            )
            self.client.ping()
            self.available = True
            logger.info("✅ Redis connected!")
        except Exception as e:
            self.available = False
            logger.warning(f"⚠️ Redis unavailable!")
            logger.warning("Running without cache!")

    def get(self, key):
        if not self.available:
            return None
        try:
            value = self.client.get(key)
            return json.loads(value) if value else None
        except:
            return None

    def set(self, key, value, expire=3600):
        if not self.available:
            return False
        try:
            self.client.setex(
                key, expire, json.dumps(value)
            )
            return True
        except:
            return False

    def delete(self, key):
        if not self.available:
            return False
        try:
            self.client.delete(key)
            return True
        except:
            return False

    def get_stats(self):
        if not self.available:
            return {"status": "unavailable"}
        try:
            info = self.client.info()
            return {
                "status": "connected",
                "used_memory": info['used_memory_human'],
                "total_commands": 
                    info['total_commands_processed']
            }
        except:
            return {"status": "error"}