"""
Shared Redis utilities for caching and message queue.
"""

import os
import json
from typing import Any, Optional
import redis.asyncio as redis


class RedisClient:
    """Async Redis client wrapper for caching and pub/sub."""
    
    def __init__(self):
        self.redis_url = os.getenv("REDIS_URL", "redis://localhost:6379")
        self.client: Optional[redis.Redis] = None
    
    async def connect(self):
        """Initialize Redis connection."""
        self.client = await redis.from_url(
            self.redis_url,
            encoding="utf-8",
            decode_responses=True
        )
        return self.client
    
    async def disconnect(self):
        """Close Redis connection."""
        if self.client:
            await self.client.close()
    
    async def get(self, key: str) -> Optional[str]:
        """Get value from Redis."""
        if not self.client:
            await self.connect()
        return await self.client.get(key)
    
    async def set(self, key: str, value: str, ex: Optional[int] = None):
        """Set value in Redis with optional expiration (seconds)."""
        if not self.client:
            await self.connect()
        await self.client.set(key, value, ex=ex)
    
    async def delete(self, key: str):
        """Delete key from Redis."""
        if not self.client:
            await self.connect()
        await self.client.delete(key)
    
    async def exists(self, key: str) -> bool:
        """Check if key exists in Redis."""
        if not self.client:
            await self.connect()
        return await self.client.exists(key) > 0
    
    async def publish(self, channel: str, message: dict):
        """Publish message to Redis channel (pub/sub)."""
        if not self.client:
            await self.connect()
        await self.client.publish(channel, json.dumps(message))
    
    async def subscribe(self, channel: str):
        """Subscribe to Redis channel (returns async iterator)."""
        if not self.client:
            await self.connect()
        pubsub = self.client.pubsub()
        await pubsub.subscribe(channel)
        return pubsub
    
    async def lpush(self, key: str, value: str):
        """Push to list (queue) from left."""
        if not self.client:
            await self.connect()
        await self.client.lpush(key, value)
    
    async def rpop(self, key: str) -> Optional[str]:
        """Pop from list (queue) from right."""
        if not self.client:
            await self.connect()
        return await self.client.rpop(key)
    
    async def brpop(self, key: str, timeout: int = 0) -> Optional[tuple]:
        """Blocking pop from list (queue)."""
        if not self.client:
            await self.connect()
        result = await self.client.brpop(key, timeout=timeout)
        if result:
            return result[1]  # Returns (key, value), we just want value
        return None


# Global Redis client instance
redis_client = RedisClient()


async def get_redis() -> RedisClient:
    """Dependency for getting Redis client in FastAPI endpoints."""
    if not redis_client.client:
        await redis_client.connect()
    return redis_client
