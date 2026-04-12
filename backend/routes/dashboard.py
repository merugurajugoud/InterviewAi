from fastapi import APIRouter, HTTPException, Depends
from database import get_db
from routes.auth import require_admin, get_current_user
from bson import ObjectId
from utils.logger import get_logger

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])
logger = get_logger(__name__)


def _serialize(doc: dict) -> dict:
    if doc is None:
        return {}
    doc["id"] = str(doc.get("_id", ""))
    doc.pop("_id", None)
    return doc


@router.get("/recruiter")
async def recruiter_dashboard(current_user: dict = Depends(require_admin)):
    db = get_db()
    recruiter_id = str(current_user.get("_id") or current_user.get("id", ""))

    # Only show candidates uploaded by this recruiter
    candidates = await db.candidates.find({"uploaded_by": recruiter_id}).to_list(length=200)
    candidates = [_serialize(c) for c in candidates]

    # Enrich with result data
    enriched = []
    total_scores = []
    decision_counts = {"Strong": 0, "Moderate": 0, "Developing": 0, "Needs Improvement": 0, "Pending": 0}

    for c in candidates:
        # Get latest interview for this candidate
        interviews = await db.interviews.find({"candidate_id": c["id"]}).sort("created_at", -1).limit(1).to_list(1)
        interview = interviews[0] if interviews else None
        result = None
        if interview:
            # Get latest result for this interview
            results = await db.results.find({"candidate_id": c["id"]}).sort("created_at", -1).limit(1).to_list(1)
            result = results[0] if results else None

        if result:
            result = _serialize(result)
            strength = result.get("decision", "Pending")
            decision_counts[strength] = decision_counts.get(strength, 0) + 1
            total_scores.append(result.get("score", 0))
            c["score"] = result.get("score")
            c["decision"] = result.get("decision")
            c["confidence"] = result.get("confidence")
            c["result_id"] = result.get("id")
            c["interview_id"] = str(interview["_id"]) if interview else None
        else:
            c["score"] = None
            c["decision"] = "Pending"
            c["confidence"] = None
            c["result_id"] = None
            c["interview_id"] = str(interview["_id"]) if interview else None
            decision_counts["Pending"] += 1

        enriched.append(c)

    avg_score = round(sum(total_scores) / len(total_scores), 2) if total_scores else 0

    # Score distribution buckets (0-20, 20-40, 40-60, 60-80, 80-100)
    buckets = [0, 0, 0, 0, 0]
    for s in total_scores:
        idx = min(int(s // 20), 4)
        buckets[idx] += 1

    return {
        "candidates": enriched,
        "analytics": {
            "total_candidates": len(enriched),
            "avg_score": avg_score,
            "decision_counts": decision_counts,
            "score_distribution": {
                "labels": ["0-20", "21-40", "41-60", "61-80", "81-100"],
                "values": buckets,
            },
        },
    }


@router.get("/candidate/{user_email}")
async def candidate_dashboard(user_email: str, current_user: dict = Depends(get_current_user)):
    db = get_db()
    candidate = await db.candidates.find_one({"email": user_email})
    if not candidate:
        return {"message": "No evaluation data found yet.", "result": None, "feedback": None}

    candidate = _serialize(candidate)

    # Get the LATEST result for this candidate directly (not via interview)
    result_cursor = db.results.find({"candidate_id": candidate["id"]}).sort("created_at", -1).limit(1)
    results = await result_cursor.to_list(length=1)
    result = _serialize(results[0]) if results else None

    feedback = None
    if result:
        feedback = await db.feedback.find_one({"result_id": result["id"]})
        feedback = _serialize(feedback) if feedback else None

    return {"candidate": candidate, "result": result, "feedback": feedback}


@router.get("/result/{result_id}")
async def get_result(result_id: str, current_user: dict = Depends(get_current_user)):
    db = get_db()
    try:
        result = await db.results.find_one({"_id": ObjectId(result_id)})
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid result ID")
    if not result:
        raise HTTPException(status_code=404, detail="Result not found")

    result = _serialize(result)
    feedback = await db.feedback.find_one({"result_id": result_id})
    feedback = _serialize(feedback) if feedback else None
    candidate = await db.candidates.find_one({"_id": ObjectId(result.get("candidate_id", ""))})
    candidate = _serialize(candidate) if candidate else None

    return {"result": result, "feedback": feedback, "candidate": candidate}
