"""Rate limiting utilities"""
import asyncio
import time
from collections import deque
from typing import Optional


class RateLimiter:
    """Token bucket rate limiter"""
    
    def __init__(self, rate: float, per: float = 1.0):
        """
        Args:
            rate: Number of requests allowed per time window
            per: Time window in seconds
        """
        self.rate = rate
        self.per = per
        self.tokens = rate
        self.last_update = time.monotonic()
        self._lock = asyncio.Lock()
    
    async def acquire(self, tokens: int = 1) -> None:
        """Acquire tokens, blocking until available"""
        async with self._lock:
            while self.tokens < tokens:
                await self._refill()
                if self.tokens < tokens:
                    await asyncio.sleep(0.01)
            self.tokens -= tokens
    
    async def _refill(self) -> None:
        now = time.monotonic()
        elapsed = now - self.last_update
        new_tokens = elapsed * (self.rate / self.per)
        self.tokens = min(self.rate, self.tokens + new_tokens)
        self.last_update = now


class SlidingWindowLimiter:
    """Sliding window rate limiter for stricter limits"""
    
    def __init__(self, max_requests: int, window_seconds: float):
        self.max_requests = max_requests
        self.window = window_seconds
        self.requests = deque()
        self._lock = asyncio.Lock()
    
    async def acquire(self) -> None:
        async with self._lock:
            now = time.monotonic()
            # Remove old requests outside window
            while self.requests and self.requests[0] <= now - self.window:
                self.requests.popleft()
            
            if len(self.requests) >= self.max_requests:
                # Wait until oldest request expires
                wait_time = self.requests[0] + self.window - now
                if wait_time > 0:
                    await asyncio.sleep(wait_time)
                return await self.acquire()
            
            self.requests.append(now)
