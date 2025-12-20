import json
import logging
from typing import Annotated

from fastapi import Depends, Request
from langchain_core.messages import AIMessageChunk, HumanMessage
from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph import StateGraph

from app.agents.supervisor_agent import SupervisorAgent
from app.models.state import AgentState, MultiAgentRequest
from app.services.config import ConfigService, get_config

logger = logging.getLogger(__name__)


def get_checkpointer(req: Request) -> BaseCheckpointSaver:
  return req.app.state.checkpointer


class Orchestrator:
  """Main orchestrator that manages the multi-agent workflow using Langgraph."""

  def __init__(
    self,
    checkpointer: Annotated[BaseCheckpointSaver, Depends(get_checkpointer)],
    config: Annotated[ConfigService, Depends(get_config)],
  ):
    self.checkpointer = checkpointer
    self.config = config

    self.supervisor_agent = SupervisorAgent(config=config)
    self.graph = self._build_multi_agent_graph()

  def _build_multi_agent_graph(self):
    """Build the multi-agent workflow graph."""
    graph = StateGraph(AgentState)

    graph.add_node("supervisor_agent", self.supervisor_agent.generate)

    graph.set_entry_point("supervisor_agent")

    return graph.compile(checkpointer=self.checkpointer)

  @staticmethod
  def serialise_ai_message_chunk(chunk):
    if isinstance(chunk, AIMessageChunk):
      return chunk.content
    else:
      logger.error(
        f"Object of type {type(chunk).__name__} is not correctly formatted for serialisation"
      )
      raise TypeError(
        f"Object of type {type(chunk).__name__} is not correctly formatted for serialisation"
      )

  async def generate(self, req: MultiAgentRequest):
    config = RunnableConfig(configurable={"thread_id": req.session_id})

    initial_state = {
      "messages": [HumanMessage(content=req.input)],
    }

    events = self.graph.astream_events(initial_state, version="v2", config=config)

    final_response: str | dict = ""
    async for event in events:
      event_type = event["event"]
      event_name = event["name"]
      event_metadata_node = event.get("metadata", {}).get("langgraph_node")

      # Handle progress events when agents start
      if event_type == "on_chain_start":
        pass

      # Handle agent completion events
      if event_type == "on_chain_end":
        # Chart final response
        if event_name == "chart_agent":
          event_data = event.get("data", {})
          output = event_data.get("output", {})
          if output and "messages" in output and output["messages"]:
            chart_data = json.loads(output["messages"][0].content)
            final_response = chart_data
            payload = {"type": "content", "option": chart_data}
            yield f"data: {json.dumps(payload)}\n\n"
          yield 'data: {"type": "progress", "content": "Chart generation completed", "icon": "check"}\n\n'

      # Handle tool start events
      if event_type == "on_tool_start":
        pass

      # Handle tool end events
      if event_type == "on_tool_end":
        pass

      # Handle streaming content
      if event_type == "on_chat_model_stream":
        if event_metadata_node == "supervisor_agent":
          chunk = event["data"].get("chunk")
          if chunk:
            chunk_content = self.serialise_ai_message_chunk(chunk)
            final_response += chunk_content  # type: ignore
            payload = {"type": "content", "content": chunk_content}
            yield f"data: {json.dumps(payload)}\n\n"
        else:
          chunk = event["data"].get("chunk")
          if chunk:
            chunk_content = self.serialise_ai_message_chunk(chunk)
            final_response += chunk_content  # type: ignore
            payload = {"type": "content", "content": chunk_content}
            yield f"data: {json.dumps(payload)}\n\n"

    yield 'data: {"type": "end"}\n\n'
