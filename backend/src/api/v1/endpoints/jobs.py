
"""
API endpoints for managing background jobs.

Provides endpoints to:
- Enqueue new jobs
- Check job status
- Get job results
- Cancel jobs
"""

from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel, Field
from typing import Any, Dict, Optional, List
from enum import Enum

from src.services.redis_service import redis_service
from src.worker.tasks import AVAILABLE_TASKS
from src.api.dependencies.auth import get_current_active_user
from src.models.user import User

router = APIRouter(prefix="/jobs", tags=["background-jobs"])


class JobStatus(str, Enum):
    """Job status enum."""
    QUEUED = "queued"
    STARTED = "started"
    FINISHED = "finished"
    FAILED = "failed"
    CANCELED = "canceled"
    SCHEDULED = "scheduled"


class JobRequest(BaseModel):
    """Request schema for creating a job."""
    task_name: str = Field(..., description="Name of the task to execute")
    args: List[Any] = Field(default=[], description="Positional arguments for the task")
    kwargs: Dict[str, Any] = Field(default={}, description="Keyword arguments for the task")
    timeout: Optional[int] = Field(None, description="Job timeout in seconds")
    result_ttl: Optional[int] = Field(None, description="How long to keep results (seconds)")


class JobResponse(BaseModel):
    """Response schema for job creation."""
    job_id: str
    task_name: str
    status: str
    message: str


class JobStatusResponse(BaseModel):
    """Response schema for job status."""
    job_id: str
    status: JobStatus
    task_name: Optional[str] = None
    created_at: Optional[str] = None
    started_at: Optional[str] = None
    ended_at: Optional[str] = None
    result: Optional[Any] = None
    error: Optional[str] = None
    progress: Optional[Dict[str, Any]] = None


@router.post("/", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
async def create_job(
    job_request: JobRequest,
    current_user: User = Depends(get_current_active_user)
) -> JobResponse:
    """
    Enqueue a new background job.
    
    **Available tasks:**
    - `simple`: Simple message processing task
    - `math`: Mathematical operations (add, subtract, multiply, divide)
    - `long_running`: Long-running task for testing
    - `failing`: Task that fails (for testing error handling)
    - `database`: Database interaction task
    - `batch`: Batch processing task
    
    **Example requests:**
    
    ```json
    {
        "task_name": "simple",
        "args": ["Hello from API!"]
    }
    ```
    
    ```json
    {
        "task_name": "math",
        "kwargs": {
            "x": 10,
            "y": 5,
            "operation": "multiply"
        }
    }
    ```
    """
    # Validate task exists
    if job_request.task_name not in AVAILABLE_TASKS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unknown task: {job_request.task_name}. Available tasks: {list(AVAILABLE_TASKS.keys())}"
        )
    
    # Get task function
    task_func = AVAILABLE_TASKS[job_request.task_name]
    
    # Enqueue job
    try:
        job = redis_service.queue.enqueue(
            task_func,
            *job_request.args,
            **job_request.kwargs,
            timeout=job_request.timeout or redis_service.queue.default_timeout,
            result_ttl=job_request.result_ttl or 86400,  # 24 hours default
            job_id=None,  # Auto-generate
            meta={"user_id": current_user.id, "task_name": job_request.task_name}
        )
        
        return JobResponse(
            job_id=job.id,
            task_name=job_request.task_name,
            status="queued",
            message=f"Job {job.id} enqueued successfully"
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to enqueue job: {str(e)}"
        )


@router.get("/{job_id}", response_model=JobStatusResponse)
async def get_job_status(
    job_id: str,
    current_user: User = Depends(get_current_active_user)
) -> JobStatusResponse:
    """
    Get the status and result of a background job.
    
    **Job statuses:**
    - `queued`: Job is waiting in queue
    - `started`: Job is currently executing
    - `finished`: Job completed successfully
    - `failed`: Job failed with error
    - `canceled`: Job was canceled
    """
    from rq.job import Job
    
    try:
        job = Job.fetch(job_id, connection=redis_service.connection)
        
        # Map RQ status to our enum
        status_map = {
            "queued": JobStatus.QUEUED,
            "started": JobStatus.STARTED,
            "finished": JobStatus.FINISHED,
            "failed": JobStatus.FAILED,
            "canceled": JobStatus.CANCELED,
            "scheduled": JobStatus.SCHEDULED,
        }
        
        return JobStatusResponse(
            job_id=job.id,
            status=status_map.get(job.get_status(), JobStatus.QUEUED),
            task_name=job.meta.get("task_name"),
            created_at=job.created_at.isoformat() if job.created_at else None,
            started_at=job.started_at.isoformat() if job.started_at else None,
            ended_at=job.ended_at.isoformat() if job.ended_at else None,
            result=job.result if job.is_finished else None,
            error=str(job.exc_info) if job.is_failed else None,
            progress=job.meta.get("progress")
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job not found: {str(e)}"
        )


@router.delete("/{job_id}")
async def cancel_job(
    job_id: str,
    current_user: User = Depends(get_current_active_user)
) -> Dict[str, str]:
    """
    Cancel a queued or running job.
    
    Note: Running jobs cannot be forcefully stopped, but will be marked as canceled.
    """
    from rq.job import Job
    
    try:
        job = Job.fetch(job_id, connection=redis_service.connection)
        
        if job.is_finished:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot cancel finished job"
            )
        
        job.cancel()
        
        return {
            "job_id": job_id,
            "status": "canceled",
            "message": f"Job {job_id} canceled successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job not found: {str(e)}"
        )


@router.get("/")
async def list_jobs(
    current_user: User = Depends(get_current_active_user),
    status_filter: Optional[JobStatus] = None
) -> Dict[str, Any]:
    """
    List all jobs in the queue.
    
    Optionally filter by status.
    """
    from rq.registry import (
        StartedJobRegistry,
        FinishedJobRegistry,
        FailedJobRegistry,
        ScheduledJobRegistry
    )
    from rq.job import Job
    
    queue = redis_service.queue
    
    # Get jobs from different registries
    jobs_data = {
        "queued": [],
        "started": [],
        "finished": [],
        "failed": [],
        "scheduled": []
    }
    
    # Queued jobs
    if not status_filter or status_filter == JobStatus.QUEUED:
        jobs_data["queued"] = [
            {"job_id": job_id, "status": "queued"}
            for job_id in queue.job_ids
        ]
    
    # Started jobs
    if not status_filter or status_filter == JobStatus.STARTED:
        started = StartedJobRegistry(queue=queue)
        jobs_data["started"] = [
            {"job_id": job_id, "status": "started"}
            for job_id in started.get_job_ids()
        ]
    
    # Finished jobs
    if not status_filter or status_filter == JobStatus.FINISHED:
        finished = FinishedJobRegistry(queue=queue)
        jobs_data["finished"] = [
            {"job_id": job_id, "status": "finished"}
            for job_id in finished.get_job_ids()
        ]
    
    # Failed jobs
    if not status_filter or status_filter == JobStatus.FAILED:
        failed = FailedJobRegistry(queue=queue)
        jobs_data["failed"] = [
            {"job_id": job_id, "status": "failed"}
            for job_id in failed.get_job_ids()
        ]
    
    # Scheduled jobs
    if not status_filter or status_filter == JobStatus.SCHEDULED:
        scheduled = ScheduledJobRegistry(queue=queue)
        jobs_data["scheduled"] = [
            {"job_id": job_id, "status": "scheduled"}
            for job_id in scheduled.get_job_ids()
        ]
    
    # Count totals
    totals = {k: len(v) for k, v in jobs_data.items()}
    
    return {
        "jobs": jobs_data,
        "totals": totals,
        "total": sum(totals.values())
    }


@router.get("/tasks/available")
async def list_available_tasks(
    current_user: User = Depends(get_current_active_user)
) -> Dict[str, Any]:
    """
    List all available task functions.
    """
    return {
        "tasks": list(AVAILABLE_TASKS.keys()),
        "total": len(AVAILABLE_TASKS),
        "descriptions": {
            "simple": "Simple message processing task",
            "math": "Mathematical operations (add, subtract, multiply, divide)",
            "long_running": "Long-running task for testing (configurable duration)",
            "failing": "Task that fails for testing error handling",
            "database": "Database interaction task",
            "batch": "Batch processing task for multiple items"
        }
    }


@router.get("/queue/stats")
async def get_queue_stats(
    current_user: User = Depends(get_current_active_user)
) -> Dict[str, Any]:
    """
    Get Redis queue statistics.
    """
    return redis_service.get_queue_stats()