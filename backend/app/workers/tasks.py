
from app.core.database import SessionLocal
from app.db.models import ResearchTask

from app.agent.planner import initialize_research_state
from app.agent.executor import run_research_agent


def process_research_task(task_id: int):
    db = SessionLocal()

    try:
        task = db.get(ResearchTask, task_id)

        if task is None:
            print(
                f"Research task {task_id} was not found.",
                flush=True
            )
            return

        if task.status == "cancelled":
            print(
                f"Research task {task_id} was cancelled.",
                flush=True
            )
            return

        if task.status != "pending":
            print(
                f"Research task {task_id} is not pending.",
                flush=True
            )
            return

        task.status = "running"
        task.progress = 5
        task.error_message = None

        db.commit()

        print(
            f"Starting research task {task_id}",
            flush=True
        )

        state = initialize_research_state(
            task_id=task.id,
            user_id=task.user_id,
            question=task.question,
            mode=task.mode
        )

        state = run_research_agent(state)

        db.refresh(task)

        if task.status == "cancelled":
            print(
                f"Research task {task_id} was cancelled.",
                flush=True
            )
            return

        if (
            state.get("status") == "completed"
            and state.get("final_report")
        ):
            task.status = "completed"
            task.progress = 100
            task.result_markdown = state["final_report"]
            task.error_message = None

        elif state.get("status") == "cancelled":
            task.status = "cancelled"

        else:
            task.status = "failed"
            task.progress = state.get("progress", 0)
            task.error_message = (
                state.get("error_message")
                or "Research agent could not complete the task."
            )

        db.commit()

        print(
            f"Research task {task_id} finished with status: {task.status}",
            flush=True
        )

    except Exception as error:
        db.rollback()

        print(
            f"Research task {task_id} failed: {error}",
            flush=True
        )

        try:
            failed_task = db.get(ResearchTask, task_id)

            if failed_task and failed_task.status != "cancelled":
                failed_task.status = "failed"
                failed_task.error_message = str(error)
                db.commit()

        except Exception:
            db.rollback()

        raise

    finally:
        db.close()
