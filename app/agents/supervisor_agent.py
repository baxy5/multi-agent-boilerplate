from fastapi import HTTPException
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from app.models.state import AgentState
from app.services.config import ConfigService


class SupervisorAgent:
  def __init__(self, config: ConfigService):
    self.config = config
    self.llm = ChatOpenAI(model="gpt-4o-mini", api_key=self.config.OPENAI_API_KEY)

  async def generate(self, state: AgentState):
    messages = state["messages"]
    last_message = messages[-1]

    supervisor_prompt = """
        You are a helpul assistant, whose task is to answer the user's questions.
        """

    system_message = SystemMessage(content=supervisor_prompt)
    human_message = HumanMessage(content=f"User query: {last_message}")

    messages = [system_message] + [human_message]

    try:
      response = await self.llm.ainvoke(messages)

      return state
    except Exception as e:
      raise HTTPException(status_code=500, detail=f"Failed to generate response: {e}")
