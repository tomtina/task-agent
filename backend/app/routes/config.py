import json

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models.user_config import UserConfig
from app.schemas.user_config import UserConfigResponse, UserConfigUpdate
from app.config import llm_config

router = APIRouter(prefix="/api/config", tags=["config"])


@router.get("", response_model=list[UserConfigResponse])
async def get_config(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(UserConfig))
    configs = result.scalars().all()
    return [UserConfigResponse.model_validate(c) for c in configs]


@router.get("/{key}")
async def get_config_value(key: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(UserConfig).where(UserConfig.key == key))
    config = result.scalar_one_or_none()
    if not config:
        raise HTTPException(status_code=404, detail=f"Config key '{key}' not found")
    return UserConfigResponse.model_validate(config)


@router.put("/{key}")
async def update_config_value(key: str, data: UserConfigUpdate, db: AsyncSession = Depends(get_db)):
    if data.key != key:
        raise HTTPException(status_code=400, detail="Key mismatch")
    result = await db.execute(select(UserConfig).where(UserConfig.key == key))
    config = result.scalar_one_or_none()
    if config:
        config.value = data.value
    else:
        config = UserConfig(key=key, value=data.value)
        db.add(config)
    await db.commit()
    await db.refresh(config)
    return UserConfigResponse.model_validate(config)


# ── LLM Configuration ────────────────────────────────────────────

class LLMConfigUpdate(BaseModel):
    provider: str = Field(default="deepseek", description="deepseek | anthropic | openai | local")
    api_key: str = Field(default="")
    model: str = Field(default="")
    base_url: str = Field(default="")
    temperature: float = Field(default=0.1, ge=0, le=2)


@router.get("/llm/profile")
async def get_llm_config(db: AsyncSession = Depends(get_db)):
    """Get LLM configuration from DB, falling back to env defaults."""
    result = await db.execute(select(UserConfig).where(
        UserConfig.key.like("llm_%")
    ))
    rows = {c.key: json.loads(c.value) for c in result.scalars().all()}

    return {
        "provider": rows.get("llm_provider", llm_config.provider),
        "api_key": rows.get("llm_api_key", ""),
        "model": rows.get("llm_model", ""),
        "base_url": rows.get("llm_base_url", ""),
        "temperature": rows.get("llm_temperature", llm_config.temperature),
    }


@router.put("/llm/profile")
async def save_llm_config(data: LLMConfigUpdate, db: AsyncSession = Depends(get_db)):
    """Save LLM configuration and reload the agent."""
    updates = {
        "llm_provider": data.provider,
        "llm_api_key": data.api_key,
        "llm_model": data.model,
        "llm_base_url": data.base_url,
        "llm_temperature": data.temperature,
    }

    for key, value in updates.items():
        result = await db.execute(select(UserConfig).where(UserConfig.key == key))
        row = result.scalar_one_or_none()
        if row:
            row.value = json.dumps(value)
        else:
            db.add(UserConfig(key=key, value=json.dumps(value)))

    await db.commit()

    # Reload the agent with new config
    from app.main import reload_agent
    ok, msg = await reload_agent(db)

    return {"status": "ok", "agent_reloaded": ok, "message": msg}


@router.post("/llm/test")
async def test_llm_connection(data: LLMConfigUpdate):
    """Test LLM connectivity with the given settings."""
    from app.main import _create_llm_from_config

    try:
        llm = _create_llm_from_config(
            provider=data.provider,
            api_key=data.api_key,
            model=data.model,
            base_url=data.base_url,
            temperature=data.temperature,
        )
        response = await llm.ainvoke("Reply with exactly: OK")
        if "OK" in str(response.content):
            return {"status": "ok", "message": "连接成功"}
        return {"status": "ok", "message": f"已连接，响应: {str(response.content)[:100]}"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"连接失败: {str(e)}")
