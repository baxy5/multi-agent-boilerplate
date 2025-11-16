import operator
from typing import Annotated, Sequence, TypedDict

from langchain_core.messages import AnyMessage
from pydantic import BaseModel


class MultiAgentRequest(BaseModel):
  input: str
  # file_content: str
  session_id: str


class AgentState(TypedDict):
  messages: Annotated[Sequence[AnyMessage], operator.add]
