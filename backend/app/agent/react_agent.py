from __future__ import annotations

from langchain.agents import create_tool_calling_agent, AgentExecutor
from langchain_core.language_models import BaseChatModel
from langchain_core.tools import BaseTool
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.messages import HumanMessage, SystemMessage

from app.agent.prompts import SYSTEM_PROMPT
from app.config import app_config


class ReActAgentManager:
    """Manages a LangChain tool-calling agent with per-session message history."""

    def __init__(self, llm: BaseChatModel, tools: list[BaseTool]):
        self.llm = llm
        self.tools = tools

        # Build prompt for tool-calling agent
        prompt = ChatPromptTemplate.from_messages([
            ("system", SYSTEM_PROMPT),
            ("placeholder", "{chat_history}"),
            ("human", "{input}"),
            ("placeholder", "{agent_scratchpad}"),
        ])

        agent = create_tool_calling_agent(llm, tools, prompt)
        self.executor = AgentExecutor(
            agent=agent,
            tools=tools,
            verbose=False,
            max_iterations=app_config.max_tool_iterations,
            handle_parsing_errors=True,
        )

        self._store: dict[str, InMemoryChatMessageHistory] = {}

    def _get_history(self, session_id: str) -> InMemoryChatMessageHistory:
        if session_id not in self._store:
            self._store[session_id] = InMemoryChatMessageHistory()
        history = self._store[session_id]
        max_msgs = app_config.max_conversation_history * 2
        if len(history.messages) > max_msgs:
            history.messages = history.messages[-max_msgs:]
        return history

    def get_agent_with_history(self, session_id: str):
        return RunnableWithMessageHistory(
            self.executor,
            lambda: self._get_history(session_id),
            input_messages_key="input",
            history_messages_key="chat_history",
        )

    async def invoke(self, message: str, session_id: str) -> str:
        agent_with_history = self.get_agent_with_history(session_id)

        result = await agent_with_history.ainvoke(
            {"input": message},
            config={"configurable": {"session_id": session_id}},
        )

        return result.get("output", "我处理了你的请求，但未能生成回复。")

    def clear_history(self, session_id: str) -> None:
        if session_id in self._store:
            self._store[session_id].clear()

    def get_history_length(self, session_id: str) -> int:
        if session_id in self._store:
            return len(self._store[session_id].messages)
        return 0
