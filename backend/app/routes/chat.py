
import logging

from fastapi import APIRouter, HTTPException
from app.schemas.chat import ChatRequest, ChatResponse
from app.agents.calendar_agent import run_agent

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    try:
        return run_agent(
            message=request.message,
            timezone=request.timezone
        )

    except Exception:
        logger.exception("Calendar agent execution failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to process calendar request"
        )