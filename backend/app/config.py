from pydantic_settings import BaseSettings
from typing import Literal


class LLMConfig(BaseSettings):
    model_config = {"env_prefix": "LLM_", "extra": "ignore"}

    provider: Literal["deepseek", "anthropic", "openai", "local"] = "deepseek"

    # DeepSeek
    deepseek_api_key: str = ""
    deepseek_model: str = "deepseek-chat"
    deepseek_base_url: str = "https://api.deepseek.com/v1"

    # Anthropic
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-sonnet-4-20250514"

    # OpenAI-compatible local (Ollama / vLLM)
    local_base_url: str = "http://localhost:11434/v1"
    local_model: str = "qwen2.5:7b"

    # Common
    temperature: float = 0.1
    max_tokens: int = 4096


class AppConfig(BaseSettings):
    model_config = {"env_prefix": "APP_", "extra": "ignore"}

    database_url: str = "sqlite+aiosqlite:///./task_agent.db"
    max_conversation_history: int = 20
    max_tool_iterations: int = 5
    decomposition_threshold_minutes: int = 120  # >2hr tasks get decomposed
    min_subtask_duration: int = 30
    max_subtask_duration: int = 120
    elastic_time_ratio: float = 0.15  # 15% buffer in daily schedule


llm_config = LLMConfig()
app_config = AppConfig()
