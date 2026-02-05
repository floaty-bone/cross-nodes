"""
Worker tasks for asynchronous job processing.

These tasks are executed by the RQ worker and can be enqueued
from the FastAPI application.
"""

import logging
import time
from datetime import datetime
from typing import Dict, Any
import asyncio

logger = logging.getLogger(__name__)


def example_simple_task(message: str) -> Dict[str, Any]:
    """
    Simple synchronous task example.
    
    Args:
        message: A message to process
        
    Returns:
        Dict with task results
    """
    logger.info(f"Starting simple task with message: {message}")
    
    # Simulate some work
    time.sleep(2)
    
    result = {
        "status": "completed",
        "message": f"Processed: {message}",
        "processed_at": datetime.now().isoformat(),
        "task_type": "simple"
    }
    
    logger.info(f"Simple task completed: {result}")
    return result


def example_math_task(x: int, y: int, operation: str = "add") -> Dict[str, Any]:
    """
    Mathematical operation task.
    
    Args:
        x: First number
        y: Second number
        operation: Operation to perform (add, subtract, multiply, divide)
        
    Returns:
        Dict with calculation results
    """
    logger.info(f"Starting math task: {x} {operation} {y}")
    
    operations = {
        "add": lambda a, b: a + b,
        "subtract": lambda a, b: a - b,
        "multiply": lambda a, b: a * b,
        "divide": lambda a, b: a / b if b != 0 else None
    }
    
    if operation not in operations:
        raise ValueError(f"Unknown operation: {operation}")
    
    result_value = operations[operation](x, y)
    
    result = {
        "status": "completed",
        "operation": operation,
        "x": x,
        "y": y,
        "result": result_value,
        "processed_at": datetime.now().isoformat()
    }
    
    logger.info(f"Math task completed: {result}")
    return result


def example_long_running_task(duration: int = 10) -> Dict[str, Any]:
    """
    Long-running task for testing timeouts and progress.
    
    Args:
        duration: How long the task should run (seconds)
        
    Returns:
        Dict with task results
    """
    logger.info(f"Starting long-running task ({duration}s)")
    
    start_time = time.time()
    
    # Simulate long-running work with progress updates
    for i in range(duration):
        time.sleep(1)
        progress = ((i + 1) / duration) * 100
        logger.info(f"Progress: {progress:.1f}%")
    
    elapsed = time.time() - start_time
    
    result = {
        "status": "completed",
        "duration": duration,
        "actual_elapsed": round(elapsed, 2),
        "processed_at": datetime.now().isoformat()
    }
    
    logger.info(f"Long-running task completed: {result}")
    return result


def example_failing_task(should_fail: bool = True) -> Dict[str, Any]:
    """
    Task that intentionally fails for testing error handling.
    
    Args:
        should_fail: Whether the task should fail
        
    Returns:
        Dict with task results
        
    Raises:
        RuntimeError: If should_fail is True
    """
    logger.info(f"Starting task that {'will' if should_fail else 'will not'} fail")
    
    if should_fail:
        logger.error("Task is failing as requested")
        raise RuntimeError("This task was designed to fail!")
    
    return {
        "status": "completed",
        "message": "Task succeeded!",
        "processed_at": datetime.now().isoformat()
    }


def example_database_task(user_id: str) -> Dict[str, Any]:
    """
    Task that would interact with database (async).
    
    Note: RQ tasks must be synchronous, but you can run async code
    using asyncio.run() or create_task().
    
    Args:
        user_id: User ID to process
        
    Returns:
        Dict with task results
    """
    logger.info(f"Starting database task for user: {user_id}")
    
    # For async database operations, wrap them like this:
    async def do_database_work():
        # Simulate async database operation
        await asyncio.sleep(1)
        return {"user_id": user_id, "data": "fetched"}
    
    # Run async code in sync context
    db_result = asyncio.run(do_database_work())
    
    result = {
        "status": "completed",
        "user_id": user_id,
        "db_result": db_result,
        "processed_at": datetime.now().isoformat()
    }
    
    logger.info(f"Database task completed: {result}")
    return result


def example_batch_task(items: list[str]) -> Dict[str, Any]:
    """
    Task that processes multiple items.
    
    Args:
        items: List of items to process
        
    Returns:
        Dict with batch processing results
    """
    logger.info(f"Starting batch task with {len(items)} items")
    
    processed_items = []
    failed_items = []
    
    for item in items:
        try:
            # Simulate processing each item
            time.sleep(0.5)
            processed_items.append({
                "item": item,
                "result": f"processed_{item}",
                "timestamp": datetime.now().isoformat()
            })
            logger.info(f"Processed item: {item}")
        except Exception as e:
            failed_items.append({
                "item": item,
                "error": str(e)
            })
            logger.error(f"Failed to process item {item}: {e}")
    
    result = {
        "status": "completed",
        "total_items": len(items),
        "processed_count": len(processed_items),
        "failed_count": len(failed_items),
        "processed_items": processed_items,
        "failed_items": failed_items,
        "processed_at": datetime.now().isoformat()
    }
    
    logger.info(f"Batch task completed: {result}")
    return result


# Task registry for easy discovery
AVAILABLE_TASKS = {
    "simple": example_simple_task,
    "math": example_math_task,
    "long_running": example_long_running_task,
    "failing": example_failing_task,
    "database": example_database_task,
    "batch": example_batch_task,
}