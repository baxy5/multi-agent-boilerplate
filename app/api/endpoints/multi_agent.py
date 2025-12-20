import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse

from app.graph import Orchestrator
from app.models.state import MultiAgentRequest

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/")
async def multi_agent_generate(
  req: MultiAgentRequest,
  service: Annotated[
    Orchestrator,
    Depends(),
  ],
):
  """content_type = req.headers.get("content-type", "")

  if "application/json" in content_type:
    data = await req.json()
    files = []
  elif "application/x-www-form-urlencoded" in content_type or "multipart/form-data" in content_type:
    form = await req.form()
    data = {key: value for key, value in form.items() if not hasattr(value, "filename")}
    files = [file for key, file in form.multi_items() if hasattr(file, "filename")]
  else:
    logger.error("Failed to generate response, unsupported content type.")
    return JSONResponse({"error": "Unsupported content type"}, status_code=400)"""

  try:
    # TODO: parse files and assign the file_content to data

    # user_request = MultiAgentRequest(**data)
    user_request = MultiAgentRequest(input=req.input, session_id=req.session_id)

    return StreamingResponse(service.generate(user_request), media_type="text/event-stream")
  except Exception as e:
    logger.error(f"ENDPOINT: multi-agent -> Generating response failed: {e}")
    raise HTTPException(status_code=500, detail=f"Multi agent generation have failed, {e}")
