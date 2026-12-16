import re
from typing import Dict, List

SKILL_ALIASES = {
    "Python": ["python"], "Java": ["java"], "C": ["c language", "programming in c"],
    "C++": ["c++", "cpp"], "JavaScript": ["javascript", "js"],
    "React": ["react", "react.js"], "Node.js": ["node.js", "nodejs"],
    "FastAPI": ["fastapi"], "Django": ["django"], "Flask": ["flask"],
    "Machine Learning": ["machine learning", "ml"], "Deep Learning": ["deep learning"],
    "SQL": ["sql", "mysql", "postgresql"], "MongoDB": ["mongodb", "mongo db"],
    "HTML": ["html"], "CSS": ["css"], "Git": ["git", "github"],
    "Docker": ["docker"], "AWS": ["aws", "amazon web services"],
    "Data Structures": ["data structures", "dsa"], "REST API": ["rest api", "restful api"],
    "Pandas": ["pandas"], "NumPy": ["numpy"], "Scikit-learn": ["scikit-learn", "sklearn"],
    "TensorFlow": ["tensorflow"], "PyTorch": ["pytorch"], "OpenCV": ["opencv"],
    "Computer Vision": ["computer vision"], "Power BI": ["power bi"],
    "Tableau": ["tableau"], "Linux": ["linux"], "Kubernetes": ["kubernetes"],
    "Communication": ["communication"], "Leadership": ["leadership"],
    "Problem Solving": ["problem solving", "problem-solving"], "Excel": ["excel", "ms excel"],
    "Statistics": ["statistics", "statistical analysis"], "NLP": ["natural language processing", "nlp"],
    "Cloud Computing": ["cloud computing"], "Cybersecurity": ["cybersecurity", "cyber security"],
    "Blockchain": ["blockchain"], "Figma": ["figma"], "TypeScript": ["typescript"],
    "Bootstrap": ["bootstrap"], "Tailwind CSS": ["tailwind", "tailwind css"],
}

TASK_VERBS = ("develop", "build", "create", "design", "maintain", "test", "debug", "analyze", "analyse", "deploy", "collaborate", "implement", "support", "manage", "write", "work", "research", "integrate", "document", "communicate", "monitor", "optimize", "optimise")

def has_term(text: str, term: str) -> bool:
    if term.lower() in {"js", "ml", "c"}:
        return re.search(r"(?<![a-z])" + re.escape(term) + r"(?![a-z])", text, re.I) is not None
    return re.search(r"(?<!\w)" + re.escape(term) + r"(?!\w)", text, re.I) is not None

def extract_skills(text: str) -> List[str]:
    return [skill for skill, aliases in SKILL_ALIASES.items() if any(has_term(text, alias) for alias in aliases)]

def readiness(score: int) -> str:
    if score >= 75: return "Good match"
    if score >= 45: return "Some preparation needed"
    return "Build basics first"

def clean_lines(text: str) -> List[str]:
    raw = re.split(r"[\n\r]+|(?<=[.!?])\s+(?=[A-Z•-])", text)
    return [re.sub(r"\s+", " ", x).strip(" •\t-–") for x in raw if len(x.strip(" •\t-–")) > 15]

def extract_job_tasks(jd: str) -> List[str]:
    lines = clean_lines(jd)
    tasks = []
    for line in lines:
        low = line.lower()
        if any(re.search(r"\b" + v + r"(?:s|es|ed|ing)?\b", low) for v in TASK_VERBS):
            if line not in tasks: tasks.append(line)
    return tasks[:8] or lines[:6]

def build_fit_report(resume: str, job_description: str) -> Dict:
    required = extract_skills(job_description)
    candidate = extract_skills(resume)
    matching = [s for s in required if s in candidate]
    missing = [s for s in required if s not in candidate]
    skill_score = round(100 * len(matching) / len(required)) if required else 0

    project_lines = [x for x in clean_lines(resume) if re.search(r"project|developed|built|implemented|created|application", x, re.I)]
    education_lines = [x for x in clean_lines(resume) if re.search(r"b\.?tech|bachelor|degree|university|college|education|cgpa|gpa", x, re.I)]
    experience_lines = [x for x in clean_lines(resume) if re.search(r"experience|internship|intern|employment|worked at", x, re.I)]
    project_score = 100 if project_lines else 0
    education_score = 100 if education_lines else 0
    experience_score = 100 if experience_lines else 0

    # A transparent estimate, not a prediction of hiring success.
    overall = round(skill_score * .65 + project_score * .15 + education_score * .10 + experience_score * .10)
    if not required:
        overall = round(project_score * .35 + education_score * .25 + experience_score * .15)

    if overall >= 65 and (not required or skill_score >= 50):
        apply_advice = "You can apply now. Before submitting, check the must-have skills and tailor your resume to this role."
        apply_status = "Apply now"
    elif overall >= 35:
        apply_advice = "You can consider applying, but prepare the missing skills and improve your project examples first."
        apply_status = "Apply after quick preparation"
    else:
        apply_advice = "First build the basic skills for this role. If the job is an entry-level or trainee role, you may still apply while learning."
        apply_status = "Prepare first"

    tasks = extract_job_tasks(job_description)
    strengths = []
    if matching: strengths.append("Your resume mentions these skills from the job description: " + ", ".join(matching) + ".")
    if project_lines: strengths.append("You have at least one project or practical-work example in your resume.")
    if education_lines: strengths.append("Your education details are present in the resume.")
    if experience_lines: strengths.append("Your resume includes work or internship details.")
    if not strengths: strengths.append("Your resume text was read, but add clear skills and project details to show your strengths.")

    improvements = []
    if missing: improvements.append("Learn and practise: " + ", ".join(missing) + ".")
    if not project_lines: improvements.append("Add one relevant project. Explain what you built, which tools you used and what your part was.")
    if not experience_lines: improvements.append("If you are a fresher, add internships, college work, volunteering or practical projects. Work experience is not always compulsory for fresher roles.")
    if not education_lines: improvements.append("Add your degree, college, graduation year and CGPA/percentage if you want to show them.")
    improvements.append("Use examples you can explain in an interview. Do not add skills you have not practised.")

    roadmap = []
    for index, skill in enumerate(missing[:8], 1):
        roadmap.append({"skill": skill, "action": f"Step {index}: Learn the basics of {skill}. Then complete a small hands-on task and add the work to a project only after you finish it."})
    if not roadmap:
        roadmap.append({"skill": "Job-specific practice", "action": "Pick one task from the job description, build a small demo and practise explaining how it works."})

    next_steps = []
    if missing: next_steps.append("Choose the top 2 missing skills and practise them first.")
    if not project_lines: next_steps.append("Build one small project related to this job role.")
    next_steps.append("Update your resume with relevant, truthful examples.")
    next_steps.append("Prepare answers for the tasks and skills listed in this report.")
    next_steps.append("Apply to suitable fresher or entry-level roles; do not wait until you know everything.")

    return {
        "match_percentage": overall,
        "readiness_status": readiness(overall),
        "apply_status": apply_status,
        "apply_advice": apply_advice,
        "summary": f"Your resume has an estimated {overall}% match with the details we could detect in this job description.",
        "score_breakdown": {"required_skills_match": skill_score, "project_evidence": project_score, "education_details": education_score, "experience_details": experience_score},
        "matching_skills": matching,
        "missing_skills": missing,
        "required_skills_detected": required,
        "candidate_skills_detected": candidate,
        "job_tasks": tasks,
        "strengths": strengths,
        "improvement_suggestions": improvements,
        "learning_roadmap": roadmap,
        "next_steps": next_steps,
        "resume_gaps": (["No project example detected"] if not project_lines else []) + (["No education details detected"] if not education_lines else []) + (["No work/internship details detected (may be normal for a fresher)"] if not experience_lines else []),
        "scoring_method": "Estimate: detected required skills 65%, project evidence 15%, education details 10%, experience details 10%. If the job description has no recognised skills, the score is incomplete.",
        "disclaimer": "This is a resume-text estimate, not a hiring decision. It cannot confirm your real skill level or guarantee selection. Check the job's must-have conditions before applying."
    }
