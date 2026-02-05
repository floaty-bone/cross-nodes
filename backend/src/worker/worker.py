"""
RQ Worker runner for processing background jobs.

This script starts an RQ worker that listens to Redis queues
and executes tasks asynchronously.
"""

import logging
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).resolve().parents[2]
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from rq import Worker, Queue, Connection
from rq.worker import HerokuWorker
import redis

from src.config import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


def main():
    """Start the RQ worker."""
    logger.info("=" * 60)
    logger.info("  🚀 SYNTRA RQ WORKER STARTING")
    logger.info("=" * 60)
    
    # Connect to Redis
    try:
        redis_conn = redis.from_url(
            str(settings.REDIS_URL),
            decode_responses=False  # RQ requires bytes
        )
        redis_conn.ping()
        logger.info(f"✅ Connected to Redis: {settings.REDIS_URL}")
    except Exception as e:
        logger.error(f"❌ Failed to connect to Redis: {e}")
        sys.exit(1)
    
    # Create queue
    queue = Queue(
        name=settings.REDIS_QUEUE_NAME,
        connection=redis_conn,
        default_timeout=settings.REDIS_JOB_TIMEOUT
    )
    
    logger.info(f"📋 Listening to queue: {settings.REDIS_QUEUE_NAME}")
    logger.info(f"⚙️  Worker configuration:")
    logger.info(f"   - Job timeout: {settings.REDIS_JOB_TIMEOUT}s")
    logger.info(f"   - Result TTL: {settings.REDIS_RESULT_TTL}s")
    logger.info(f"   - Max concurrency: {settings.WORKER_CONCURRENCY}")
    
    # Start worker
    with Connection(redis_conn):
        worker = Worker(
            queues=[queue],
            connection=redis_conn,
            name=f"syntra-worker",
        )
        
        logger.info("=" * 60)
        logger.info("  🎯 WORKER READY - Waiting for jobs...")
        logger.info("=" * 60)
        
        try:
            worker.work(
                with_scheduler=True,  # Enable scheduled jobs
                logging_level=logging.INFO
            )
        except KeyboardInterrupt:
            logger.info("\n⚠️  Worker shutdown requested")
        except Exception as e:
            logger.error(f"❌ Worker error: {e}")
            sys.exit(1)
        finally:
            logger.info("👋 Worker stopped")


if __name__ == "__main__":
    main()