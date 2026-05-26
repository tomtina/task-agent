from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.chat import ChatRequest, AgentResponse
from app.schemas.task import TaskConfirmRequest, TaskResponse
from app.services.task_service import TaskService
from app.services.priority_service import PriorityService
from app.services.schedule_service import ScheduleService
from app.services.reminder_service import ReminderService
from app.agent.task_agent import TaskAgent
from app.agent.decomposition import TaskDecomposer

router = APIRouter(prefix="/api/chat", tags=["chat"])


def get_agent(request_id: str = "") -> TaskAgent:
    """Dependency to get or create the TaskAgent singleton."""
    from app.main import _task_agent
    return _task_agent


@router.post("", response_model=AgentResponse)
async def chat(request: ChatRequest, db: AsyncSession = Depends(get_db)):
    """Main chat endpoint. Processes natural language and returns text or task confirmation."""
    # Inject DB session into tool modules
    import app.tools.task_tools as task_tools
    import app.tools.schedule_tools as sched_tools
    import app.tools.review_tools as review_tools
    import app.tools.reminder_tools as rem_tools

    task_tools.set_db_session(db)
    sched_tools.set_db_session(db)
    review_tools.set_db_session(db)
    rem_tools.set_db_session(db)

    agent = get_agent()
    response = await agent.invoke(request.message, request.session_id)
    return response


@router.post("/confirm")
async def confirm_task(request: TaskConfirmRequest, db: AsyncSession = Depends(get_db)):
    """Confirm an AI-parsed task and persist it with decomposition, priority, scheduling, and reminders."""
    task_svc = TaskService(db)
    priority_svc = PriorityService()
    schedule_svc = ScheduleService(db)
    reminder_svc = ReminderService(db)

    # 1. Create the confirmed task
    task = await task_svc.confirm_task(request.model_dump())

    # 2. Decompose if needed
    if await task_svc.needs_decomposition(task):
        from app.main import _task_agent
        decomposer = _task_agent.decomposer if _task_agent else TaskDecomposer(None)
        if decomposer.llm is not None:
            subtasks_data = await decomposer.decompose(
                name=task.name,
                description=task.description,
                estimated_duration=task.estimated_duration,
            )
            if subtasks_data:
                await task_svc.add_subtasks(task.id, subtasks_data)

    # 3. Calculate priority score
    task.priority_score = priority_svc.calculate_priority(task)
    await db.commit()
    await db.refresh(task)

    # 4. Schedule the task
    try:
        pending_tasks = await task_svc.get_pending_tasks_ordered()
        schedules = await schedule_svc.greedy_schedule(pending_tasks)
        await schedule_svc.save_schedules(schedules)

        # 5. Create reminders
        task_schedules = [s for s in schedules if s.task_id == task.id]
        await reminder_svc.create_reminders_for_task(task, task_schedules)
    except Exception:
        # Scheduling failure is non-fatal; task is already saved
        pass

    return {
        "status": "ok",
        "task": task.to_dict(),
        "message": f"任务「{task.name}」已创建并排期",
    }
