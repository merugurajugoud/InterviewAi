from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from routes.auth import get_current_user
from utils.gemini_utils import ask_assistant
from utils.logger import get_logger

router = APIRouter(prefix="/assistant", tags=["Assistant"])
logger = get_logger(__name__)

class ChatRequest(BaseModel):
    message: str
    context: Optional[str] = ""

class ChatResponse(BaseModel):
    reply: str

@router.post("/chat", response_model=ChatResponse)
async def chat_with_assistant(
    request: ChatRequest,
    current_user: dict = Depends(get_current_user)
):
    """Chat with the Gemini AI assistant. Pass candidate context if necessary."""
    try:
        reply = ask_assistant(prompt=request.message, context=request.context)
        return {"reply": reply}
    except Exception as e:
        logger.error(f"Error in AI assistant: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to communicate with AI Assistant")
