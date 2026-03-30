from fastapi import APIRouter, HTTPException, Depends
from database import get_db
from routes.auth import require_admin
from services.nlp_service import analyze_transcript
from services.bias_service import scrub_transcript
from bson import ObjectId
from utils.logger import get_logger

router = APIRouter(prefix="/process", tags=["NLP Processing"])
logger = get_logger(__name__)


@router.post("/{interview_id}")
async def process_interview(
    interview_id: str,
    current_user: dict = Depends(require_admin),
):
    """Run NLP analysis on an interview transcript."""
    db = get_db()

    try:
        obj_id = ObjectId(interview_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid interview ID")

    interview = await db.interviews.find_one({"_id": obj_id})
    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found")

    transcript = interview.get("transcript_text", "")
    # Scrub protected attributes before NLP
    scrubbed = scrub_transcript(transcript)
    nlp_features = analyze_transcript(scrubbed)

    await db.interviews.update_one(
        {"_id": obj_id},
        {"$set": {"nlp_features": nlp_features, "processed": True}},
    )
    logger.info(f"Interview {interview_id} processed successfully")
    return {"interview_id": interview_id, "nlp_features": nlp_features}
