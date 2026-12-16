import os
import re
from typing import List, Dict, Any
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pypdf import PdfReader
from io import BytesIO

from scoring_engine import build_fit_report, extract_skills

app = FastAPI(title="SmartHire AI - Career Readiness API", version="2.1.0")

frontend_url = os.getenv("FRONTEND_URL", "http://localhost:5173")
origins = [frontend_url, "http://localhost:5173", "http://127.0.0.1:5173"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=list(set(origins)),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def read_pdf(data: bytes) -> str:
    try:
        reader = PdfReader(BytesIO(data))
        return "\n".join(page.extract_text() or "" for page in reader.pages).strip()
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not read PDF: {exc}")

async def get_resume_text(resume_text: str, resume_file: UploadFile | None) -> str:
    text = (resume_text or "").strip()
    if resume_file:
        if resume_file.content_type != "application/pdf":
            raise HTTPException(status_code=400, detail="Please upload a PDF resume.")
        data = await resume_file.read()
        if len(data) > 5 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="PDF must be smaller than 5 MB.")
        extracted = read_pdf(data)
        text = (text + "\n" + extracted).strip()
    if len(text) < 50:
        raise HTTPException(status_code=400, detail="Upload a PDF resume or paste at least 50 characters of resume text.")
    return text

def list_lines(text: str, limit: int = 12) -> List[str]:
    lines = [re.sub(r"\s+", " ", x).strip(" •-\t") for x in text.splitlines()]
    return [x for x in lines if len(x) > 3][:limit]

@app.get("/")
def health():
    return {"status": "ok", "service": "SmartHire AI", "version": "2.1.0"}

@app.post("/analyze-resume")
async def analyze_resume(
    resume_text: str = Form(""),
    resume_file: UploadFile | None = File(None)
):
    text = await get_resume_text(resume_text, resume_file)
    skills = extract_skills(text)
    lines = list_lines(text)
    email = re.findall(r"[\w.+-]+@[\w-]+\.[\w.-]+", text)
    phone = re.findall(r"(?:\+?\d[\d\s().-]{7,}\d)", text)
    return {
        "candidate_name": lines[0] if lines else "Candidate",
        "professional_summary": "Resume content was extracted successfully. Review the sections below and ensure all information is accurate and up to date.",
        "contact_details": (["Email: " + email[0]] if email else []) + (["Phone: " + phone[0]] if phone else []),
        "education": [x for x in lines if re.search(r"education|university|college|bachelor|b\.tech|degree|cgpa|gpa", x, re.I)],
        "experience": [x for x in lines if re.search(r"experience|intern|developer|engineer|worked|employment", x, re.I)],
        "technical_skills": skills,
        "soft_skills": [],
        "projects": [x for x in lines if re.search(r"project|developed|built|created|implemented", x, re.I)],
        "certifications": [x for x in lines if re.search(r"certification|certificate|course", x, re.I)],
        "achievements": [x for x in lines if re.search(r"achievement|award|rank|winner|hackathon", x, re.I)],
        "suggested_roles": [],
        "improvement_suggestions": [
            "Add measurable outcomes to project and experience descriptions.",
            "Include relevant technical skills that you can confidently demonstrate.",
            "Keep education, project links, and contact details easy to find."
        ]
    }

@app.post("/match-job")
async def match_job(
    resume_text: str = Form(""),
    job_description: str = Form(...),
    resume_file: UploadFile | None = File(None)
):
    text = await get_resume_text(resume_text, resume_file)
    if len(job_description.strip()) < 30:
        raise HTTPException(status_code=400, detail="Enter a job description with at least 30 characters.")
    return build_fit_report(text, job_description)
