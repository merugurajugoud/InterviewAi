from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import Response
from database import get_db
from routes.auth import require_admin, get_current_user
from services.ml_service import predict
from services.explainer_service import explain
from services.bias_service import check_bias
from services.feedback_service import generate_feedback
from utils.pdf_utils import generate_pdf_report
from utils.logger import get_logger
from services.ml_service import FEATURE_NAMES
from bson import ObjectId
from datetime import datetime

router = APIRouter(prefix="/predict", tags=["Prediction"])
logger = get_logger(__name__)


@router.post("/{interview_id}")
async def run_prediction(
    interview_id: str,
    current_user: dict = Depends(require_admin),
):
    db = get_db()

    try:
        obj_id = ObjectId(interview_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid interview ID")

    interview = await db.interviews.find_one({"_id": obj_id})
    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found")
    if not interview.get("processed") or not interview.get("nlp_features"):
        raise HTTPException(status_code=400, detail="Interview not yet processed. Call /process first.")

    candidate = await db.candidates.find_one({"_id": ObjectId(interview["candidate_id"])})
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")

    nlp_features = interview["nlp_features"]
    profile = {
        "skills": candidate.get("skills", []),
        "experience_years": candidate.get("experience_years", 0),
        "education": candidate.get("education", ""),
        "job_role": candidate.get("job_role", ""),
    }

    # Predict
    prediction = predict(nlp_features, profile)
    feature_vec = prediction["feature_vector"]

    # Explain
    explanation = explain(nlp_features, profile, prediction["decision"])

    # Bias check
    bias_flags = check_bias(feature_vec, FEATURE_NAMES)

    # Feedback
    feedback = generate_feedback(explanation["reasons"], nlp_features, profile)

    result_doc = {
        "interview_id": interview_id,
        "candidate_id": interview["candidate_id"],
        "score": prediction["score"],
        "decision": prediction["decision"],
        "confidence": prediction["confidence"],
        "shap_values": explanation["shap_values"],
        "feature_breakdown": explanation["feature_breakdown"],
        "explanations": explanation["reasons"],
        "bias_flags": bias_flags,
        "created_at": datetime.utcnow(),
    }
    res = await db.results.insert_one(result_doc)
    result_id = str(res.inserted_id)

    feedback_doc = {
        **feedback,
        "result_id": result_id,
        "candidate_id": interview["candidate_id"],
        "created_at": datetime.utcnow(),
    }
    await db.feedback.insert_one(feedback_doc)

    return {
        "result_id": result_id,
        "score": prediction["score"],
        "decision": prediction["decision"],
        "confidence": prediction["confidence"],
        "explanations": explanation["reasons"],
        "feature_breakdown": explanation["feature_breakdown"],
        "bias_flags": bias_flags,
        "feedback": feedback,
    }


@router.get("/report/{result_id}")
async def download_report(result_id: str, current_user: dict = Depends(get_current_user)):
    db = get_db()

    try:
        result = await db.results.find_one({"_id": ObjectId(result_id)})
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid result ID")

    if not result:
        raise HTTPException(status_code=404, detail="Result not found")

    candidate = await db.candidates.find_one({"_id": ObjectId(result["candidate_id"])})
    feedback_doc = await db.feedback.find_one({"result_id": result_id})

    candidate_name = candidate.get("name", "Unknown") if candidate else "Unknown"
    feedback_list = []
    if feedback_doc:
        feedback_list = (
            feedback_doc.get("skill_gaps", [])
            + feedback_doc.get("communication_gaps", [])
            + feedback_doc.get("experience_gaps", [])
            + feedback_doc.get("improvement_suggestions", [])
        )

    pdf_bytes = generate_pdf_report(
        candidate_name=candidate_name,
        score=result["score"],
        decision=result["decision"],
        confidence=result["confidence"],
        explanations=result.get("explanations", []),
        feedback=feedback_list,
    )
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=report_{candidate_name.replace(' ', '_')}.pdf"},
    )
