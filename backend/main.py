"""Resume Screening Automation - FastAPI application.

Endpoints:
    GET  /api/health            - liveness probe
    GET  /api/sample-job        - returns the bundled sample job description
    POST /api/extract-text      - PDF upload -> extracted text
    POST /api/extract-skills    - JSON text -> extracted skills
    POST /api/match-resume      - JSON resume text + job description -> score
    POST /api/screen-resumes    - multi-PDF upload + job description -> ranked list

Run (from the ``backend/`` directory):
    uvicorn main:app --reload --port 8000
or simply:
    python main.py
"""

from __future__ import annotations

from pathlib import Path
from typing import List

import spacy
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from nlp.extractor import PDFExtractionError, extract_text_from_bytes
from nlp.matcher import MatchResult, match_resume_to_job
from nlp.skills import SkillExtractor

# ---------------------------------------------------------------------------
# Paths & constants
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
SAMPLE_JOB_PATH = BASE_DIR / "data" / "sample_job_description.txt"

# Fallback used if the data generator has not been run yet.
DEFAULT_JOB_DESCRIPTION = """Data Science Intern

We are looking for a Data Science Intern to analyze data and build models.
Requirements: Python, SQL, Pandas, NumPy, scikit-learn, Statistics, Machine Learning, Git, Linux.
Nice to have: TensorFlow, AWS, Docker, Kubernetes, Deep Learning."""

MAX_FILE_BYTES = 10 * 1024 * 1024  # 10 MB per resume
MAX_FILES = 20

# ---------------------------------------------------------------------------
# App & CORS
# ---------------------------------------------------------------------------
app = FastAPI(title="Resume Screening Automation", version="1.0.0")

# The Vite dev server runs on 5173 by default. Allow both localhost and 127.0.0.1.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# NLP resources: load the spaCy model once at startup.
# ---------------------------------------------------------------------------
try:
    nlp = spacy.load("en_core_web_sm")
except OSError as exc:  # pragma: no cover - environment error
    raise OSError(
        "spaCy model 'en_core_web_sm' was not found. "
        "Run:  python -m spacy download en_core_web_sm"
    ) from exc

skill_extractor = SkillExtractor(nlp)


# ---------------------------------------------------------------------------
# Request / response schemas
# ---------------------------------------------------------------------------
class TextInput(BaseModel):
    text: str = Field(..., min_length=1, description="Free text to analyze.")


class MatchRequest(BaseModel):
    resume_text: str = Field(..., min_length=1)
    job_description: str = Field(..., min_length=1)


class MatchResponse(BaseModel):
    score: float
    tfidf_score: float
    skill_score: float
    matched_skills: List[str]
    missing_skills: List[str]
    reasoning: str


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
async def _read_upload(upload: UploadFile) -> bytes:
    data = await upload.read()
    if not data:
        raise HTTPException(status_code=400, detail=f"'{upload.filename}' is empty.")
    if len(data) > MAX_FILE_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"'{upload.filename}' is larger than 10 MB.",
        )
    return data


def _result_to_dict(filename: str, result: MatchResult) -> dict:
    return {
        "filename": filename,
        "score": result.score,
        "tfidf_score": result.tfidf_score,
        "skill_score": result.skill_score,
        "matched_skills": result.matched_skills,
        "missing_skills": result.missing_skills,
        "reasoning": result.reasoning,
    }


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
@app.get("/api/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/api/sample-job")
def sample_job() -> dict:
    """Return the bundled sample job description (or a built-in fallback)."""
    try:
        text = SAMPLE_JOB_PATH.read_text(encoding="utf-8").strip()
    except OSError:
        text = DEFAULT_JOB_DESCRIPTION.strip()
    return {"job_description": text}


@app.post("/api/extract-text")
async def extract_text(file: UploadFile = File(...)) -> dict:
    """Upload a single PDF and receive its extracted text."""
    data = await _read_upload(file)
    try:
        text = extract_text_from_bytes(data, filename=file.filename or "resume.pdf")
    except PDFExtractionError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"filename": file.filename, "text": text, "char_count": len(text)}


@app.post("/api/extract-skills")
def extract_skills(payload: TextInput) -> dict:
    """Extract canonical technical skills from raw text."""
    skills = skill_extractor.extract(payload.text)
    return {"skills": skills, "count": len(skills)}


@app.post("/api/match-resume", response_model=MatchResponse)
def match_resume(payload: MatchRequest) -> MatchResponse:
    """Score a single resume against a job description."""
    result = match_resume_to_job(payload.resume_text, payload.job_description, skill_extractor)
    return MatchResponse(
        score=result.score,
        tfidf_score=result.tfidf_score,
        skill_score=result.skill_score,
        matched_skills=result.matched_skills,
        missing_skills=result.missing_skills,
        reasoning=result.reasoning,
    )


@app.post("/api/screen-resumes")
async def screen_resumes(
    job_description: str = Form(..., description="Job description text."),
    files: List[UploadFile] = File(..., description="One or more PDF resumes."),
) -> dict:
    """Screen multiple resumes against a job description and return them ranked.

    A malformed/non-PDF file does not abort the batch: it is reported with an
    ``error`` field and a score of 0, and the rest are still processed.
    """
    if not job_description.strip():
        raise HTTPException(status_code=400, detail="A job description is required.")
    if not files:
        raise HTTPException(status_code=400, detail="At least one resume file is required.")
    if len(files) > MAX_FILES:
        raise HTTPException(status_code=400, detail=f"Maximum {MAX_FILES} files per batch.")

    results: list[dict] = []
    for upload in files:
        try:
            data = await _read_upload(upload)
        except HTTPException as exc:
            results.append({"filename": upload.filename, "error": exc.detail, "score": 0.0})
            continue

        try:
            text = extract_text_from_bytes(data, filename=upload.filename or "resume.pdf")
        except PDFExtractionError as exc:
            results.append({"filename": upload.filename, "error": str(exc), "score": 0.0})
            continue

        match = match_resume_to_job(text, job_description, skill_extractor)
        results.append(_result_to_dict(upload.filename or "resume.pdf", match))

    # Rank best-first; errored entries (score 0) sink to the bottom.
    results.sort(key=lambda r: r.get("score", 0.0), reverse=True)
    return {"results": results, "count": len(results)}


# ---------------------------------------------------------------------------
# Allow `python main.py` as an alternative to the uvicorn CLI.
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
