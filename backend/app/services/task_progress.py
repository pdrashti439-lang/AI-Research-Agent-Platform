
from app.core.database import SessionLocal
from app.db.models import ResearchTask


def update_task_progress(
    task_id: int,
    status: str,
    progress: int,
    error_message: str | None = None
):
    """
    Update a research task's status and progress in the database.
    Does not overwrite a task that has already been cancelled.
    """

    db = SessionLocal()

    try:
        task = db.get(ResearchTask, task_id)

        if task is None:
            return

        if task.status == "cancelled":
            return

        task.status = status
        task.progress = max(0, min(100, progress))
        task.error_message = error_message

        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def is_task_cancelled(task_id: int) -> bool:
    """Check whether the user has cancelled this research task."""

    db = SessionLocal()

    try:
        task = db.get(ResearchTask, task_id)

        if task is None:
            return True

        return task.status == "cancelled"

    finally:
        db.close()
