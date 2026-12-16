# SmartHire AI – Student Career Helper (v2.1)

**Tagline:** Know your job match. Improve step by step.

SmartHire AI helps students and freshers understand a job post in simple language. Add your resume and paste the job description to see:

- An estimated resume-to-job match score.
- Whether you may apply now, prepare a little first, or build the basics first.
- Skills found in your resume and skills missing from it.
- Main work/tasks mentioned in the job description.
- Resume strengths and sections you may need to add.
- A short next-action plan and skill practice roadmap.
- A score breakdown so the estimate is easier to understand.

It also has a separate resume check page.

## Important: what this version does and does not do

This version uses a transparent Python keyword/rule-based engine. It does **not** currently use Gemini, embeddings, semantic AI, or an ML model. It cannot confirm real skill ability, predict hiring results, or guarantee that a company will shortlist you. The score is only a resume-text estimate. If a job description is incomplete or uses uncommon wording, some tasks or skills may not be detected. Read the original job post before applying.

The apply suggestion is guidance, not a gate. A low score does not mean you must not apply, especially for fresher, trainee or internship roles.

## Project structure

```text
SmartHire_AI_Student_Edition/
  README.md
  backend/
    main.py
    scoring_engine.py
    requirements.txt
    .env.example
  frontend/
    package.json
    index.html
    vite.config.js
    src/
      main.jsx
      App.jsx
      styles.css
```

## Run on Windows 10/11

### 1. Backend
Open PowerShell in the `backend` folder:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload
```

If PowerShell blocks activation, run this once in that terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

Backend check: `http://localhost:8000`  
API docs: `http://localhost:8000/docs`

### 2. Frontend
Open a second PowerShell terminal in the `frontend` folder:

```powershell
npm install
npm run dev
```

Open the local address shown by Vite, usually `http://localhost:5173`.

## How to use

1. Open **Job match check**.
2. Upload a PDF resume or paste the resume text.
3. Paste the complete job description, including responsibilities and requirements.
4. Click **Check my job match**.
5. Read the apply suggestion, matching skills, missing skills, job tasks, improvement list and action plan.
6. Verify every requirement against the company's original job post.

Use **Resume check** if you only want to review the resume sections.

## API

- `GET /` – service health.
- `POST /analyze-resume` – resume section and skill extraction.
- `POST /match-job` – job match estimate and action plan.

Both POST endpoints accept multipart form data. `resume_text` is optional if `resume_file` is uploaded. `resume_file` must be a PDF smaller than 5 MB. `/match-job` also requires `job_description`.

## Current limitations / next upgrades

- Skill detection uses a built-in list and may miss synonyms or skills outside that list.
- Task extraction is based on action words and may not capture every responsibility.
- Resume parsing is basic; scanned PDFs may need OCR.
- No login, database, saved history, Gemini integration, semantic matching or mock interview module yet.
- Before production use, add stronger validation, privacy controls, automated tests, OCR and semantic matching.

Never upload sensitive documents to an app unless you trust how the data is handled. This local prototype processes uploads through your own backend and does not include a database or cloud storage.
