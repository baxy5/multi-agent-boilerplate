import logging
from typing import Annotated

from fastapi import HTTPException
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool

from app.agents.line_chart_agent import LineChartAgent
from app.models.state import AgentState
from app.services.config import get_config

logger = logging.getLogger(__name__)


@tool
async def create_line_chart(
  user_request: Annotated[str, "The user's request for creating a line chart"],
):
  """Create a line chart based on the user's request.

  This tool generates line chart visualizations from user requests.
  It processes the request and returns chart configuration data.

  Args:
    user_request: The user's request for creating a line chart

  Returns:
    A dictionary containing the chart configuration or an error message
  """
  config = get_config()
  agent = LineChartAgent(config)

  state: AgentState = {"messages": [HumanMessage(content=user_request)]}

  #TODO: if tool fail, try again, max 3 times
  try:
    await agent.chart(state)
    logger.info("create_line_chart tool called")
  except Exception:
    raise HTTPException(status_code=500, detail="Failed to call line_chart tool")
