from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from routes.auth import get_current_user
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
    current_user: dict = Depends(get_current_user),
):
    from utils.gemini_utils import ask_assistant
    import asyncio

    loop = asyncio.get_running_loop()
    try:
        reply = await loop.run_in_executor(
            None, lambda: ask_assistant(prompt=request.message, context=request.context)
        )
    except Exception as e:
        err = str(e)
        logger.warning(f"Gemini error: {err[:200]}")
        if "503" in err or "unavailable" in err.lower():
            reply = "The AI service is experiencing high demand right now. Please try again in a few seconds."
        elif "429" in err or "quota" in err.lower():
            reply = "Rate limit reached. Please wait a moment and try again."
        else:
            raise HTTPException(status_code=500, detail=f"AI error: {err[:200]}")
    return {"reply": reply}
