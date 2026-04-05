from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Optional
from routes.auth import get_current_user
from utils.logger import get_logger
import random

router = APIRouter(prefix="/assistant", tags=["Assistant"])
logger = get_logger(__name__)

DUMMY_RESPONSES = [
    "Tell me about yourself and your experience in this field.",
    "What are your greatest strengths and how have they helped you in past roles?",
    "Describe a challenging situation you faced at work and how you resolved it.",
    "Where do you see yourself in 5 years?",
    "Why are you interested in this position and our company?",
    "Can you walk me through a project you're most proud of?",
    "How do you handle tight deadlines and pressure?",
    "What is your approach to working in a team versus independently?",
    "Describe a time you disagreed with a manager. How did you handle it?",
    "What technical skills are you currently working on improving?",
    "How do you stay updated with the latest trends in your industry?",
    "Give an example of when you showed leadership skills.",
    "What motivates you to perform your best at work?",
    "How do you prioritize tasks when you have multiple deadlines?",
    "Do you have any questions for me about the role or the team?",
]

FEEDBACK_RESPONSES = [
    "Based on your transcript, focus on using more specific examples when answering behavioral questions. The STAR method (Situation, Task, Action, Result) works well.",
    "Your communication score suggests working on reducing filler words like 'um' and 'uh'. Try pausing instead — it sounds more confident.",
    "Consider expanding your technical vocabulary. Reading documentation and tech blogs regularly can help improve your keyword match score.",
    "Your answers could benefit from more quantifiable achievements. Instead of 'I improved performance', try 'I improved performance by 30%'.",
    "Practice mock interviews regularly. Recording yourself and reviewing the playback is one of the most effective ways to improve.",
]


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
    msg = request.message.lower()

    # Try Gemini first, fall back to dummy if quota exceeded or unavailable
    try:
        from utils.gemini_utils import ask_assistant
        import asyncio
        loop = asyncio.get_event_loop()
        reply = await loop.run_in_executor(
            None, lambda: ask_assistant(prompt=request.message, context=request.context)
        )
        return {"reply": reply}
    except Exception as e:
        err = str(e)
        logger.warning(f"Gemini unavailable, using dummy response: {err}")

    # Dummy fallback
    if any(w in msg for w in ["question", "ask", "interview", "practice", "mock"]):
        reply = "Here are some interview questions to practice:\n\n" + "\n".join(
            f"{i+1}. {q}" for i, q in enumerate(random.sample(DUMMY_RESPONSES, 5))
        )
    elif any(w in msg for w in ["feedback", "improve", "score", "weak", "tip", "suggest"]):
        reply = random.choice(FEEDBACK_RESPONSES)
    elif any(w in msg for w in ["hello", "hi", "hey", "help"]):
        reply = "Hello! I'm your AI Interview Assistant. I can help you practice interview questions, review your performance, or suggest areas to improve. What would you like to work on?"
    else:
        reply = random.choice(DUMMY_RESPONSES[:5])
        reply = f"Great question! Here's something to think about:\n\n\"{reply}\"\n\nTry answering this using the STAR method — Situation, Task, Action, Result."

    return {"reply": reply}
