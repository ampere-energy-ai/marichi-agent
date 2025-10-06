from abc import ABC, abstractmethod
from typing import Any, Dict
from langchain.agents import AgentExecutor
from langchain.tools import BaseTool

class BaseAgent(ABC):
    def __init__(self, name: str):
        self.name = name
        self.tools = self._setup_tools()
        self.agent = self._create_agent()

    @abstractmethod
    def _setup_tools(self) -> list[BaseTool]:
        pass

    @abstractmethod
    def _create_agent(self) -> AgentExecutor:
        pass

    @abstractmethod
    async def process_request(self, request: str, context: Dict[str, Any] = None) -> str:
        pass