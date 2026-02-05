import redis
from rq import Queue
from rq.registry import FailedJobRegistry
from src.config import settings
from typing import Optional
import logging

logger = logging.getLogger(__name__)

class RedisService:
    def __init__(self):
        self._redis_conn: Optional[redis.Redis] = None
        self._queue: Optional[Queue] = None

    @property
    def connection(self) -> redis.Redis:
        if self._redis_conn is None:
            try:
                self._redis_conn = redis.from_url(
                    str(settings.REDIS_URL),
                    socket_connect_timeout=5,
                    socket_keepalive=True,
                    retry_on_timeout=True,
                    health_check_interval=30,
                    decode_responses=False  # Keep as bytes for RQ compatibility
                )
                # Test connection
                self._redis_conn.ping()
                logger.info("Redis connection established successfully")
            except redis.ConnectionError as e:
                logger.error(f"Redis connection failed: {e}")
                raise
        return self._redis_conn

    @property
    def queue(self) -> Queue:
        if self._queue is None:
            self._queue = Queue(
                name=settings.REDIS_QUEUE_NAME,
                connection=self.connection,
                default_timeout=settings.REDIS_JOB_TIMEOUT
            )
        return self._queue

    def health_check(self) -> bool:
        """Check if Redis is healthy"""
        try:
            return self.connection.ping()
        except redis.ConnectionError:
            return False

    def get_queue_stats(self):
        """Get queue statistics"""
        try:
            return {
                "queue_name": settings.REDIS_QUEUE_NAME,
                "queued_jobs": len(self.queue),
                "failed_jobs": len(FailedJobRegistry(queue=self.queue)),
                "connection_status": "connected" if self.health_check() else "disconnected"
            }
        except Exception as e:
            logger.error(f"Error getting queue stats: {e}")
            return {}

    def cleanup_failed_jobs(self):
        """Clean up failed jobs (useful for maintenance)"""
        try:
            registry = FailedJobRegistry(queue=self.queue)
            failed_jobs = registry.get_job_ids()
            for job_id in failed_jobs:
                registry.remove(job_id, delete_job=True)
            logger.info(f"Cleaned up {len(failed_jobs)} failed jobs")
        except Exception as e:
            logger.error(f"Error cleaning up failed jobs: {e}")

# Global instance
redis_service = RedisService()