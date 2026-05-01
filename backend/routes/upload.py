from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException
from fastapi.responses import JSONResponse
from routes.auth import get_current_user, require_admin
from database import get_db
from models.candidate import CandidateProfile
from models.interview import InterviewData
from utils.pdf_utils import extract_text_from_pdf
from utils.logger import get_logger
from bson import ObjectId
from datetime import datetime
import json
import os
import tempfile
from utils.gemini_utils import transcribe_audio

router = APIRouter(prefix="/upload", tags=["Upload"])
logger = get_logger(__name__)


@router.post("/profile")
async def upload_profile(
    name: str = Form(...),
    email: str = Form(...),
    skills: str = Form("[]"),
    experience_years: float = Form(0.0),
    education: str = Form(""),
    job_role: str = Form(""),
    current_user: dict = Depends(require_admin),
):
    """Upload a candidate profile (recruiter only)."""
    db = get_db()
    try:
        skills_list = json.loads(skills)
    except Exception:
        skills_list = [s.strip() for s in skills.split(",") if s.strip()]

    candidate_doc = {
        "name": name,
        "email": email,
        "skills": skills_list,
        "experience_years": experience_years,
        "education": education,
        "job_role": job_role,
        "uploaded_by": str(current_user["_id"]),
        "created_at": datetime.utcnow(),
    }
    result = await db.candidates.insert_one(candidate_doc)
    return {"candidate_id": str(result.inserted_id), "message": "Profile uploaded successfully"}


@router.post("/transcript/{candidate_id}")
async def upload_transcript(
    candidate_id: str,
    file: UploadFile = File(...),
    current_user: dict = Depends(require_admin),
):
    """Upload a PDF or text transcript for a candidate (recruiter only)."""
    db = get_db()

    try:
        obj_id = ObjectId(candidate_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid candidate ID")

    candidate = await db.candidates.find_one({"_id": obj_id})
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")

    file_bytes = await file.read()
    filename = file.filename or ""

    if filename.lower().endswith((".mp3", ".wav", ".m4a")):
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(filename)[1]) as tmp:
            tmp.write(file_bytes)
            tmp_path = tmp.name
        try:
            import asyncio
            loop = asyncio.get_running_loop()
            transcript_text = await loop.run_in_executor(None, lambda: transcribe_audio(tmp_path))
        except Exception as e:
            logger.error(f"Audio transcription failed: {e}")
            raise HTTPException(status_code=422, detail=f"Audio transcription failed: {str(e)[:200]}")
        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
    elif filename.lower().endswith(".pdf"):
        transcript_text = extract_text_from_pdf(file_bytes)
    else:
        try:
            transcript_text = file_bytes.decode("utf-8")
        except UnicodeDecodeError:
            transcript_text = file_bytes.decode("latin-1")

    if not transcript_text.strip():
        raise HTTPException(status_code=400, detail="Could not extract text from the uploaded file.")

    interview_doc = {
        "candidate_id": candidate_id,
        "transcript_text": transcript_text,
        "file_name": filename,
        "uploaded_by": str(current_user["_id"]),
        "created_at": datetime.utcnow(),
        "processed": False,
        "nlp_features": None,
    }
    res = await db.interviews.insert_one(interview_doc)
    interview_id = str(res.inserted_id)

    await db.candidates.update_one(
        {"_id": obj_id},
        {"$set": {"interview_id": interview_id}},
    )
    return {"interview_id": interview_id, "message": "Transcript uploaded successfully"}
