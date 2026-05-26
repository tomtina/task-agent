from __future__ import annotations
from datetime import datetime
from typing import Optional

from langchain_core.language_models import BaseChatModel
from langchain_core.prompts import ChatPromptTemplate, SystemMessagePromptTemplate, HumanMessagePromptTemplate
from langchain_core.output_parsers import PydanticToolsParser
from pydantic import BaseModel, Field

from app.agent.prompts import TASK_EXTRACTION_SYSTEM


class ExtractedTaskFields(BaseModel):
    """Structured task fields extracted from natural language."""
    name: str = Field(description="Concise, actionable task name")
    description: str = Field(default="", description="Detailed description of what needs to be done")
    deadline: Optional[str] = Field(default=None, description="Deadline in ISO 8601 format, e.g. 2026-05-29T18:00:00")
    estimated_duration: int = Field(default=60, description="Estimated time to complete in minutes, 5-480")
    priority: int = Field(default=3, description="Priority level 1 (lowest) to 5 (highest)")
    labels: list[str] = Field(default_factory=list, description="Category labels like work, personal, study")


class TaskExtractor:
    """Extract structured task fields from natural language using LangChain function calling."""

    def __init__(self, llm: BaseChatModel):
        self.llm = llm
        self.prompt = ChatPromptTemplate.from_messages([
            SystemMessagePromptTemplate.from_template(TASK_EXTRACTION_SYSTEM),
            HumanMessagePromptTemplate.from_template("Extract task details from: {user_message}"),
        ])
        self.llm_with_tools = llm.bind_tools([ExtractedTaskFields], tool_choice="ExtractedTaskFields")
        self.parser = PydanticToolsParser(tools=[ExtractedTaskFields])

    async def extract(self, user_message: str) -> ExtractedTaskFields:
        chain = self.prompt | self.llm_with_tools | self.parser
        result = await chain.ainvoke({
            "user_message": user_message,
            "current_time": datetime.now().isoformat(),
        })
        # PydanticToolsParser returns a list, we want the first element
        if isinstance(result, list):
            result = result[0]
        if isinstance(result, dict):
            return ExtractedTaskFields(**result)
        return result
