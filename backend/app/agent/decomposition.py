from __future__ import annotations
from datetime import datetime
from typing import Optional

from langchain_core.language_models import BaseChatModel
from langchain_core.prompts import ChatPromptTemplate, SystemMessagePromptTemplate, HumanMessagePromptTemplate
from langchain_core.output_parsers import PydanticToolsParser
from pydantic import BaseModel, Field

from app.agent.prompts import DECOMPOSITION_PROMPT

SUBTASK_MIN_DURATION = 30
SUBTASK_MAX_DURATION = 120


class SubTaskItem(BaseModel):
    """A single subtask within a larger task."""
    name: str = Field(description="Short, actionable subtask name")
    description: str = Field(default="", description="What needs to be done")
    estimated_duration: int = Field(description=f"Duration in minutes, {SUBTASK_MIN_DURATION}-{SUBTASK_MAX_DURATION}")
    depends_on_index: Optional[int] = Field(default=None, description="Index (0-based) of the subtask this depends on, or null if none")


class SubTaskList(BaseModel):
    """A list of subtasks decomposed from a parent task."""
    subtasks: list[SubTaskItem] = Field(default_factory=list, description="Ordered list of subtasks")


class TaskDecomposer:
    """Break complex tasks into independently executable subtasks."""

    def __init__(self, llm: BaseChatModel):
        self.llm = llm
        self.prompt = ChatPromptTemplate.from_messages([
            SystemMessagePromptTemplate.from_template(DECOMPOSITION_PROMPT),
            HumanMessagePromptTemplate.from_template("Decompose the task described above."),
        ])
        self.llm_with_tools = llm.bind_tools([SubTaskList], tool_choice="SubTaskList")
        self.parser = PydanticToolsParser(tools=[SubTaskList])

    async def decompose(
        self,
        name: str,
        description: str,
        estimated_duration: int,
    ) -> list[dict]:
        chain = self.prompt | self.llm_with_tools | self.parser
        result = await chain.ainvoke({
            "task_name": name,
            "task_description": description,
            "estimated_duration": estimated_duration,
            "current_time": datetime.now().isoformat(),
        })

        if isinstance(result, list):
            result = result[0]
        if isinstance(result, SubTaskList):
            return [
                {
                    "name": s.name,
                    "description": s.description,
                    "estimated_duration": s.estimated_duration,
                    "dependency_id": None,  # resolved after all subtasks are created
                }
                for s in result.subtasks
            ]
        if isinstance(result, dict) and "subtasks" in result:
            return result["subtasks"]
        return []
