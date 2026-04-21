"""Agent 基类定义"""
from abc import ABC, abstractmethod
from typing import Any, Dict
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from graph.state import MeetingState
from config import LLM_API_KEY, LLM_MODEL, LLM_BASE_URL


class BaseAgent(ABC):
    """所有 Agent 的基类"""

    def __init__(self, name: str, model: str = ""):
        self.name = name
        model_name = model or LLM_MODEL
        self.llm = ChatOpenAI(
            model=model_name,
            api_key=LLM_API_KEY,
            base_url=LLM_BASE_URL,
            temperature=0.3,
        )

    def _call_llm(self, system_prompt: str, user_prompt: str) -> str:
        """调用 LLM 并返回文本结果"""
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt),
        ]
        try:
            response = self.llm.invoke(messages)
            return response.content
        except Exception as e:
            self._log(f"LLM 调用失败：{e}")
            return ""

    @abstractmethod
    def process(self, state: MeetingState) -> MeetingState:
        pass

    def _log(self, message: str):
        print(f"[{self.name}] {message}")

    def _add_error(self, state: MeetingState, error: str) -> MeetingState:
        state["errors"].append(f"[{self.name}] {error}")
        return state
