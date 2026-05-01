from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from routes.auth import get_current_user
from database import get_db
from bson import ObjectId
from datetime import datetime
import os
import tempfile
from utils.logger import get_logger
from utils.gemini_utils import transcribe_audio
from utils.pdf_utils import extract_text_from_pdf
from services.nlp_service import analyze_transcript
from services.bias_service import scrub_transcript, check_bias
from services.ml_service import predict, FEATURE_NAMES
from services.explainer_service import explain
from services.feedback_service import generate_feedback

router = APIRouter(prefix="/candidate", tags=["Candidate Operations"])
logger = get_logger(__name__)

@router.post("/self_evaluate")
async def self_evaluate(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user)
):
    if current_user.get("role") != "candidate":
        raise HTTPException(status_code=403, detail="Only candidates can perform self-evaluations here.")
        
    db = get_db()
    
    # Get or Create Candidate profile
    candidate = await db.candidates.find_one({"email": current_user["email"]})
    if not candidate:
        new_cand = {
            "name": current_user.get("username", "Candidate"),
            "email": current_user["email"],
            "skills": ["Communication"],
            "experience_years": 0.0,
            "education": "Not Specified",
            "job_role": "Self-Evaluated Mock",
            "uploaded_by": str(current_user["_id"]),
            "created_at": datetime.utcnow()
        }
        res = await db.candidates.insert_one(new_cand)
        candidate_id = str(res.inserted_id)
        candidate = await db.candidates.find_one({"_id": res.inserted_id})
    else:
        candidate_id = str(candidate["_id"])
        
    # Extract Transcript Text
    file_bytes = await file.read()
    filename = file.filename or ""
    logger.info(f"Self-evaluate: file={filename}, size={len(file_bytes)} bytes")

    if filename.lower().endswith((".mp3", ".wav", ".m4a")):
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(filename)[1]) as tmp:
            tmp.write(file_bytes)
            tmp_path = tmp.name
        try:
            import asyncio
            logger.info(f"Starting audio transcription for {filename}")
            loop = asyncio.get_running_loop()
            transcript_text = await loop.run_in_executor(None, lambda: transcribe_audio(tmp_path))
            logger.info(f"Transcription done, length={len(transcript_text)}")
        except Exception as e:
            logger.error(f"Audio transcription failed: {e}")
            raise HTTPException(status_code=422, detail=f"Audio transcription failed: {str(e)[:300]}")
        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
    elif filename.lower().endswith(".pdf"):
        transcript_text = extract_text_from_pdf(file_bytes)
        logger.info(f"PDF extracted, length={len(transcript_text)}")
    else:
        try:
            transcript_text = file_bytes.decode("utf-8")
        except UnicodeDecodeError:
            transcript_text = file_bytes.decode("latin-1")
        logger.info(f"Text decoded, length={len(transcript_text)}")

    if not transcript_text or len(transcript_text.strip()) < 20:
        raise HTTPException(status_code=400, detail=f"Transcript too short or empty (got {len(transcript_text.strip())} chars). Please upload a longer recording.")
        
    # Process NLP
    try:
        scrubbed = scrub_transcript(transcript_text)
        nlp_features = analyze_transcript(scrubbed)
        logger.info(f"NLP done: keyword_match={nlp_features.get('keyword_match_score')}")
    except Exception as e:
        logger.error(f"NLP failed: {e}")
        raise HTTPException(status_code=500, detail=f"NLP analysis failed: {str(e)[:200]}")
    
    interview_doc = {
        "candidate_id": candidate_id,
        "transcript_text": transcript_text,
        "file_name": filename,
        "uploaded_by": str(current_user["_id"]),
        "created_at": datetime.utcnow(),
        "processed": True,
        "nlp_features": nlp_features,
    }
    inter_res = await db.interviews.insert_one(interview_doc)
    interview_id = str(inter_res.inserted_id)
    
    await db.candidates.update_one({"_id": ObjectId(candidate_id)}, {"$set": {"interview_id": interview_id}})
    
    # Predict and Explain
    try:
        profile = {
            "skills": candidate.get("skills", []),
            "experience_years": candidate.get("experience_years", 0),
            "education": candidate.get("education", ""),
            "job_role": candidate.get("job_role", ""),
        }
        prediction = predict(nlp_features, profile)
        feature_vec = prediction["feature_vector"]
        explanation = explain(nlp_features, profile, prediction["decision"])
        bias_flags = check_bias(feature_vec, FEATURE_NAMES)
        feedback = generate_feedback(explanation["reasons"], nlp_features, profile)
        logger.info(f"Prediction done: score={prediction['score']}")
    except Exception as e:
        logger.error(f"Prediction failed: {e}")
        raise HTTPException(status_code=500, detail=f"ML prediction failed: {str(e)[:200]}")
    
    # Save Results
    result_doc = {
        "interview_id": interview_id,
        "candidate_id": candidate_id,
        "score": prediction["score"],
        "decision": prediction["decision"],
        "confidence": prediction["confidence"],
        "shap_values": explanation["shap_values"],
        "feature_breakdown": explanation["feature_breakdown"],
        "explanations": explanation["reasons"],
        "bias_flags": bias_flags,
        "created_at": datetime.utcnow(),
    }
    res_db = await db.results.insert_one(result_doc)
    result_id = str(res_db.inserted_id)

    feedback_doc = {
        **feedback,
        "result_id": result_id,
        "candidate_id": candidate_id,
        "created_at": datetime.utcnow(),
    }
    await db.feedback.insert_one(feedback_doc)
    
    return {"result_id": result_id, "message": "Self-evaluation complete"}
