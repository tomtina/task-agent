from __future__ import annotations
import json
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import init_db, async_session
from app.config import llm_config
from app.models.user_config import UserConfig

# Global TaskAgent instance - initialized during lifespan
_task_agent = None


def _load_llm_config_from_db(db_values: dict) -> dict:
    """Merge DB-stored LLM config with environment defaults."""
    return {
        "provider": db_values.get("llm_provider", llm_config.provider),
        "api_key": db_values.get("llm_api_key", ""),
        "model": db_values.get("llm_model", ""),
        "base_url": db_values.get("llm_base_url", ""),
        "temperature": db_values.get("llm_temperature", llm_config.temperature),
    }


async def _read_llm_db_config(db: AsyncSession) -> dict:
    result = await db.execute(select(UserConfig).where(UserConfig.key.like("llm_%")))
    rows = {c.key: json.loads(c.value) for c in result.scalars().all()}
    return _load_llm_config_from_db(rows)


def _create_llm_from_config(provider: str, api_key: str = "", model: str = "",
                             base_url: str = "", temperature: float = 0.1):
    """Create LangChain chat model from explicit config values."""
    if provider == "deepseek":
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            base_url=base_url or "https://api.deepseek.com/v1",
            api_key=api_key or llm_config.deepseek_api_key,
            model=model or llm_config.deepseek_model,
            temperature=temperature,
            max_tokens=llm_config.max_tokens,
        )
    elif provider == "anthropic":
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic(
            api_key=api_key or llm_config.anthropic_api_key,
            model=model or llm_config.anthropic_model,
            temperature=temperature,
            max_tokens=llm_config.max_tokens,
        )
    elif provider == "openai":
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            api_key=api_key,
            model=model or "gpt-4o",
            temperature=temperature,
            max_tokens=llm_config.max_tokens,
        )
    elif provider == "local":
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            base_url=base_url or llm_config.local_base_url,
            api_key=api_key or "not-needed",
            model=model or llm_config.local_model,
            temperature=temperature,
            max_tokens=llm_config.max_tokens,
        )
    else:
        raise ValueError(f"Unknown LLM provider: {provider}")


def _create_llm(provider: str):
    """Create LangChain chat model from current config (env + DB)."""
    return _create_llm_from_config(provider=provider)


def _create_tools():
    """Create the list of LangChain tools for the agent."""
    from app.tools.task_tools import query_tasks, get_task, update_task_progress, complete_task, delete_task
    from app.tools.schedule_tools import find_free_time, get_today_schedule, get_week_schedule
    from app.tools.review_tools import get_daily_stats, get_weekly_stats
    from app.tools.reminder_tools import list_upcoming_reminders

    return [
        query_tasks,
        get_task,
        update_task_progress,
        complete_task,
        delete_task,
        find_free_time,
        get_today_schedule,
        get_week_schedule,
        get_daily_stats,
        get_weekly_stats,
        list_upcoming_reminders,
    ]


async def reload_agent(db: AsyncSession | None = None) -> tuple[bool, str]:
    """Reload the TaskAgent with updated LLM config from DB. Returns (success, message)."""
    global _task_agent

    close_db = False
    if db is None:
        db = async_session()
        close_db = True

    try:
        db_config = await _read_llm_db_config(db)
        provider = db_config["provider"]
        api_key = db_config["api_key"]
        model = db_config["model"]
        base_url = db_config["base_url"]
        temperature = db_config["temperature"]

        if provider != "local" and not api_key:
            return False, f"未设置 {provider} 的 API Key"

        main_llm = _create_llm_from_config(provider, api_key, model, base_url, temperature)
        tools = _create_tools()

        from app.agent.task_agent import TaskAgent
        _task_agent = TaskAgent(main_llm=main_llm, fast_llm=main_llm, tools=tools)
        return True, f"{provider} 模型已就绪"
    except Exception as e:
        _task_agent = None
        return False, str(e)
    finally:
        if close_db:
            await db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    global _task_agent
    await init_db()

    try:
        db = async_session()
        db_config = await _read_llm_db_config(db)
        await db.close()

        main_llm = _create_llm_from_config(**db_config)
        fast_llm = _create_llm_from_config(**db_config)
        tools = _create_tools()

        from app.agent.task_agent import TaskAgent
        _task_agent = TaskAgent(main_llm=main_llm, fast_llm=fast_llm, tools=tools)
    except Exception:
        _task_agent = None

    yield


app = FastAPI(title="Task Agent API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
from app.routes.chat import router as chat_router
from app.routes.tasks import router as tasks_router
from app.routes.schedules import router as schedules_router
from app.routes.reviews import router as reviews_router
from app.routes.config import router as config_router

app.include_router(chat_router)
app.include_router(tasks_router)
app.include_router(schedules_router)
app.include_router(reviews_router)
app.include_router(config_router)


@app.get("/api/health")
async def health():
    return {
        "status": "ok",
        "version": "1.0.0",
        "agent_ready": _task_agent is not None,
        "provider": llm_config.provider,
    }
