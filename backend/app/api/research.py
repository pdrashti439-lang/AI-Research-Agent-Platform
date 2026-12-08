
import asyncio
import json

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user

from app.workers.queue import research_queue
from app.workers.tasks import process_research_task

from app.db.models import User, ResearchTask

from app.schemas.research import (
    ResearchTaskCreate,
    ResearchTaskResponse
)


router = APIRouter(
    prefix="/api/research",
    tags=["Research Tasks"]
)


# 1. Create a research task
@router.post(
    "",
    response_model=ResearchTaskResponse,
    status_code=status.HTTP_201_CREATED
)
def create_research_task(
    task_data: ResearchTaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    new_task = ResearchTask(
        user_id=current_user.id,
        question=task_data.question.strip(),
        mode=task_data.mode,
        status="pending",
        progress=0
    )

    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    try:
        research_queue.enqueue(
            process_research_task,
            new_task.id,
            job_timeout=600
        )

    except Exception:
        new_task.status = "failed"
        new_task.error_message = (
            "Could not add research task to background queue."
        )
        db.commit()

        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Background research queue is unavailable"
        )

    return new_task


# 2. Get all research tasks of the logged-in user
@router.get(
    "",
    response_model=list[ResearchTaskResponse]
)
def get_research_tasks(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    tasks = db.scalars(
        select(ResearchTask)
        .where(ResearchTask.user_id == current_user.id)
        .order_by(ResearchTask.created_at.desc())
    ).all()

    return tasks


# 3. Get one research task and its report
@router.get(
    "/{task_id}",
    response_model=ResearchTaskResponse
)
def get_research_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task = db.scalar(
        select(ResearchTask).where(
            ResearchTask.id == task_id,
            ResearchTask.user_id == current_user.id
        )
    )

    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Research task not found"
        )

    return task


# 4. Live research progress using Server-Sent Events
@router.get("/{task_id}/events")
async def research_task_events(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task = db.scalar(
        select(ResearchTask).where(
            ResearchTask.id == task_id,
            ResearchTask.user_id == current_user.id
        )
    )

    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Research task not found"
        )

    async def event_stream():
        while True:
            task_data = db.scalar(
                select(ResearchTask).where(
                    ResearchTask.id == task_id,
                    ResearchTask.user_id == current_user.id
                )
            )

            if task_data is None:
                break

            payload = {
                "id": task_data.id,
                "status": task_data.status,
                "progress": task_data.progress,
                "error_message": task_data.error_message
            }

            yield (
                "event: progress\n"
                f"data: {json.dumps(payload)}\n\n"
            )

            if task_data.status in [
                "completed",
                "failed",
                "cancelled"
            ]:
                break

            await asyncio.sleep(1)

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )


# 5. Cancel a research task
@router.post(
    "/{task_id}/cancel",
    response_model=ResearchTaskResponse
)
def cancel_research_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task = db.scalar(
        select(ResearchTask).where(
            ResearchTask.id == task_id,
            ResearchTask.user_id == current_user.id
        )
    )

    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Research task not found"
        )

    if task.status in ["completed", "failed", "cancelled"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot cancel a task with status: {task.status}"
        )

    task.status = "cancelled"

    db.commit()
    db.refresh(task)

    return task
