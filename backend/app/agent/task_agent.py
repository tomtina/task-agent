from __future__ import annotations
import uuid
from datetime import datetime
from typing import Literal

from langchain_core.language_models import BaseChatModel
from langchain_core.prompts import ChatPromptTemplate, HumanMessagePromptTemplate, SystemMessagePromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field

from app.agent.prompts import INTENT_CLASSIFICATION_PROMPT
from app.agent.extraction import TaskExtractor, ExtractedTaskFields
from app.agent.decomposition import TaskDecomposer
from app.agent.react_agent import ReActAgentManager
from app.schemas.chat import AgentResponse, ConfirmationPayload


class IntentResult(BaseModel):
    intent: Literal["new_task", "query_progress", "update_progress", "general_chat"] = Field(
        description="Classified intent category"
    )


class TaskAgent:
    """Main AI Agent that orchestrates LangChain components for task management."""

    def __init__(
        self,
        main_llm: BaseChatModel,
        fast_llm: BaseChatModel | None,
        tools: list,
    ):
        self.main_llm = main_llm
        self.fast_llm = fast_llm or main_llm

        # Intent classification chain
        self.intent_parser = PydanticOutputParser(pydantic_object=IntentResult)
        self.intent_prompt = ChatPromptTemplate.from_messages([
            HumanMessagePromptTemplate.from_template(INTENT_CLASSIFICATION_PROMPT),
        ])

        # Task extraction
        self.extractor = TaskExtractor(main_llm)

        # Task decomposition
        self.decomposer = TaskDecomposer(main_llm)

        # ReAct agent for query/update/chat
        self.react_manager = ReActAgentManager(main_llm, tools)
        self.tools = tools

    async def classify_intent(self, message: str) -> str:
        """Classify user message intent. Uses fast_llm for cost efficiency."""
        chain = self.intent_prompt | self.fast_llm | self.intent_parser
        try:
            result = await chain.ainvoke({"user_message": message})
            return result.intent
        except Exception:
            # Fallback: assume general_chat if classification fails
            return "general_chat"

    def _build_confirmation_payload(self, fields: ExtractedTaskFields) -> ConfirmationPayload:
        """Convert extracted fields to a frontend-ready confirmation payload."""
        confidence_notes: list[str] = []

        # Flag fields the AI is unsure about
        if not fields.description:
            confidence_notes.append("未提供任务描述，可在确认前补充")
        if fields.deadline is None:
            confidence_notes.append("未指定截止时间")
        if fields.priority == 3:
            confidence_notes.append("优先级默认为中等(3)，可按需调整")
        if fields.estimated_duration == 60:
            confidence_notes.append("预估耗时默认为1小时，可按需调整")

        # Format deadline for display
        deadline_display = None
        if fields.deadline:
            try:
                dt = datetime.fromisoformat(fields.deadline)
                deadline_display = dt.strftime("%Y年%m月%d日 %H:%M")
            except (ValueError, TypeError):
                deadline_display = fields.deadline

        return ConfirmationPayload(
            name=fields.name,
            description=fields.description,
            deadline=fields.deadline,
            deadline_display=deadline_display,
            estimated_duration=fields.estimated_duration,
            priority=fields.priority,
            labels=fields.labels,
            confidence_notes=confidence_notes,
        )

    async def invoke(self, message: str, session_id: str | None = None) -> AgentResponse:
        """Main entry point. Routes the message to the correct processing pipeline."""
        if session_id is None:
            session_id = uuid.uuid4().hex[:12]

        intent = await self.classify_intent(message)

        if intent == "new_task":
            try:
                fields = await self.extractor.extract(message)
                payload = self._build_confirmation_payload(fields)
                return AgentResponse(
                    type="task_confirmation",
                    data=payload,
                    session_id=session_id,
                    content=f"已解析任务：{fields.name}",
                )
            except Exception as e:
                return AgentResponse(
                    type="error",
                    content=f"任务解析失败: {str(e)}",
                    session_id=session_id,
                )
        else:
            try:
                reply = await self.react_manager.invoke(message, session_id)
                return AgentResponse(
                    type="text",
                    content=reply,
                    session_id=session_id,
                )
            except Exception as e:
                return AgentResponse(
                    type="error",
                    content=f"处理请求时出错: {str(e)}",
                    session_id=session_id,
                )

    def get_tools(self) -> list:
        return self.tools

    def clear_session(self, session_id: str) -> None:
        self.react_manager.clear_history(session_id)
