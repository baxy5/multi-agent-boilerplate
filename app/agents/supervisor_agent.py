import logging

from fastapi import HTTPException
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from app.agents.tools.line_chart_tool import create_line_chart
from app.models.state import AgentState
from app.services.config import ConfigService

logger = logging.getLogger(__name__)


class SupervisorAgent:
  def __init__(self, config: ConfigService):
    self.config = config
    self.llm = ChatOpenAI(model="gpt-4o-mini", api_key=self.config.OPENAI_API_KEY)
    self.tools = [create_line_chart]
    self.llm_with_tools = self.llm.bind_tools(self.tools)
    self.tool_map = {tool.name: tool for tool in self.tools}

  async def generate(self, state: AgentState):
    messages = state["messages"]
    last_message = messages[-1]

    supervisor_prompt = """
        You are a helpful assistant with access to visualization tools.
        When users ask to create charts or visualize data, use the create_line_chart tool.
        For general questions, respond directly.
        """

    system_message = SystemMessage(content=supervisor_prompt)
    human_message = HumanMessage(content=f"User query: {last_message}")

    messages = [system_message] + [human_message]

    try:
      response = await self.llm_with_tools.ainvoke(messages)

      if response.tool_calls:  # type: ignore
        tool_results = []
        for tool_call in response.tool_calls:  # type: ignore
          tool_to_execute = self.tool_map[tool_call["name"]]
          result = await tool_to_execute.ainvoke(tool_call["args"])
          tool_results.append(result)
          logger.info(f"Tool {tool_call['name']} executed")

      return {"messages": [response]}
    except Exception as e:
      raise HTTPException(status_code=500, detail=f"Failed to generate response: {e}")
