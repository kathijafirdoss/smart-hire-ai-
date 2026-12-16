import { useState } from "react";
import { PieChart, Pie, Cell, ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid } from "recharts";

const API = (import.meta.env.VITE_API_URL || "http://localhost:8000").replace(/\/$/, "");
const labels = { required_skills_match: "Skill match", project_evidence: "Projects", education_details: "Education", experience_details: "Experience" };
function Section({ title, items, empty = "Nothing found yet." }) {
  return <section className="result-section"><h3>{title}</h3>{items?.length ? <ul className="detail-list">{items.map((item, i) => <li key={`${title}-${i}`}>{typeof item === "string" ? item : <><b>{item.skill}</b> — {item.action}</>}</li>)}</ul> : <p className="muted">{empty}</p>}</section>;
}
function Panel({ title, subtitle, children, className = "" }) { return <div className={`result-card ${className}`}><div className="panel-heading"><h3>{title}</h3>{subtitle && <p>{subtitle}</p>}</div>{children}</div>; }

export default function App() {
  const [mode, setMode] = useState("match");
  const [resumeText, setResumeText] = useState("");
  const [file, setFile] = useState(null);
  const [jd, setJd] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);
  function chooseMode(next) { setMode(next); setResult(null); setError(""); }

  async function submit(e) {
    e.preventDefault(); setError(""); setResult(null);
    if (!file && resumeText.trim().length < 50) return setError("Upload your PDF resume or paste at least 50 characters of resume text.");
    if (file && (file.type !== "application/pdf" || file.size > 5 * 1024 * 1024)) return setError("Choose a PDF file smaller than 5 MB.");
    if (mode === "match" && jd.trim().length < 30) return setError("Paste a job description with at least 30 characters.");
    const fd = new FormData(); fd.append("resume_text", resumeText); if (file) fd.append("resume_file", file); if (mode === "match") fd.append("job_description", jd);
    setLoading(true);
    try {
      const res = await fetch(`${API}${mode === "analyze" ? "/analyze-resume" : "/match-job"}`, { method: "POST", body: fd });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(typeof data.detail === "string" ? data.detail : `Request failed (${res.status})`);
      setResult(data);
    } catch (err) { setError(err.message === "Failed to fetch" ? "Cannot connect to the backend. Please start the FastAPI server first." : err.message); }
    finally { setLoading(false); }
  }

  const pct = result?.match_percentage ?? 0;
  const chartColor = pct >= 65 ? "#169b68" : pct >= 35 ? "#d28a18" : "#d64f5b";
  const breakdown = result?.score_breakdown ? Object.entries(result.score_breakdown).map(([name, score]) => ({ name: labels[name] || name, score })) : [];

  return <main className="app-shell">
    <header className="topbar"><a className="brand" href="#top"><span className="brand-mark">S</span> SmartHire <span>AI</span></a><span className="top-note">Your job preparation helper</span></header>
    <div className="container" id="top">
      <section className="hero"><div className="eyebrow">FOR STUDENTS & FRESHERS</div><h1>Know your job fit.<br/><span>Know what to do next.</span></h1><p>Upload your resume and paste a job description to see how well your resume matches the role, which skills you already have, which skills are missing, and what to do next.</p></section>
      <section className="workspace card">
        <div className="tabs"><button type="button" className={mode === "analyze" ? "tab active" : "tab"} onClick={() => chooseMode("analyze")}>Resume check</button><button type="button" className={mode === "match" ? "tab active" : "tab"} onClick={() => chooseMode("match")}>Job match check</button></div>
        <form onSubmit={submit}>
          <div className="field-heading"><label htmlFor="resumeText">1. Your resume</label><span>PDF or text · Max PDF 5 MB</span></div>
          <textarea id="resumeText" rows={5} value={resumeText} onChange={e => setResumeText(e.target.value)} placeholder="Paste your resume text here..." />
          <div className="upload-row"><label className="upload-box"><input type="file" accept="application/pdf" onChange={e => setFile(e.target.files?.[0] || null)} /><span className="upload-icon">↑</span><span><strong>{file ? file.name : "Or choose your PDF resume"}</strong><small>{file ? `${(file.size / 1024 / 1024).toFixed(2)} MB selected` : "Click here to upload"}</small></span></label>{file && <button type="button" className="clear-file" onClick={() => setFile(null)}>Remove</button>}</div>
          {mode === "match" && <div className="jd-field"><label htmlFor="jobDescription">2. Job description</label><textarea id="jobDescription" rows={6} value={jd} onChange={e => setJd(e.target.value)} placeholder="Paste the role, skills, responsibilities, and requirements from the company’s job post here..." /><small className="hint">Paste the complete job description for better identification of tasks and required skills.</small></div>}
          <button className="primary-button" disabled={loading}>{loading ? <><span className="spinner"/> Checking...</> : mode === "match" ? "Check my job match →" : "Check my resume →"}</button>
          {error && <div className="error-box" role="alert">{error}</div>}
          <p className="privacy-note">Your resume is processed by this application’s backend. Avoid sharing sensitive personal information unless you trust the environment where the application is running.</p>
        </form>
      </section>

      {result && mode === "match" && <section className="results-area">
        <div className="results-title"><div><div className="eyebrow">YOUR JOB REPORT</div><h2>Here is your result</h2></div><span className="status-pill">{result.readiness_status}</span></div>
        <div className="decision-card" style={{borderColor: chartColor}}><div className="decision-top"><div><small>SHOULD YOU APPLY?</small><h2>{result.apply_status}</h2></div><div className="big-score" style={{color:chartColor}}>{pct}%<small>estimated match</small></div></div><p>{result.apply_advice}</p><p className="decision-summary">{result.summary}</p></div>
        <div className="match-overview card"><div className="score-chart"><ResponsiveContainer width="100%" height={180}><PieChart><Pie data={[{value:pct},{value:100-pct}]} dataKey="value" innerRadius={58} outerRadius={78} startAngle={90} endAngle={-270}><Cell fill={chartColor}/><Cell fill="#e9edf5"/></Pie></PieChart></ResponsiveContainer><div className="score-label" style={{color:chartColor}}>{pct}%<small>job match</small></div></div><div className="match-copy"><h3>What does this score mean?</h3><p>This is an estimate based on the information found in your resume and the requirements listed in the job description. Your actual skills can be verified through an interview or practical test.</p></div></div>
        <div className="results-grid two">
          <Panel title="Skills you already have" subtitle="These skills appear in both the job description and your resume."><Section title="Matching skills" items={result.matching_skills} empty="No matching skills were detected. Make sure your relevant skills are clearly listed in your resume."/></Panel>
          <Panel title="Skills you still need" subtitle="Learning these skills can help you prepare more effectively for this role."><Section title="Missing skills" items={result.missing_skills} empty="No missing skills were detected from the recognised skill list. Review the job requirements to make sure nothing was missed."/></Panel>
        </div>
        <Panel title="What work will you do in this job?" subtitle="The main tasks identified from the job description." className="spaced"><Section title="Job responsibilities" items={result.job_tasks} empty="No clear responsibilities were detected. Try pasting the complete job description."/></Panel>
        <Panel title="How was your score calculated?" subtitle="See how much each section contributes to the overall score." className="spaced"><ResponsiveContainer width="100%" height={210}><BarChart data={breakdown} layout="vertical" margin={{left:8,right:20}}><CartesianGrid strokeDasharray="3 3" horizontal={false}/><XAxis type="number" domain={[0,100]}/><YAxis type="category" dataKey="name" width={125} tick={{fontSize:12}}/><Tooltip formatter={v => `${v}%`}/><Bar dataKey="score" fill="#6268e8" radius={[0,7,7,0]}/></BarChart></ResponsiveContainer><p className="method-note">{result.scoring_method}</p></Panel>
        <div className="results-grid two spaced"><Panel title="Your strong points"><Section title="What is already good" items={result.strengths}/></Panel><Panel title="What to improve"><Section title="Improve these areas" items={result.improvement_suggestions}/></Panel></div>
        <Panel title="Your next action plan" subtitle="Follow these steps in order. You do not need to do everything at once." className="spaced"><Section title="Do these next" items={result.next_steps}/></Panel>
        <Panel title="Skill learning plan" subtitle="Small practice steps to improve your missing skills." className="spaced"><Section title="Learn and practise" items={result.learning_roadmap}/></Panel>
        {result.resume_gaps?.length > 0 && <Panel title="Details to add or check in your resume" className="spaced"><Section title="Resume gaps" items={result.resume_gaps}/></Panel>}
        <p className="disclaimer">Important: This result is not a hiring decision. A lower score does not automatically mean you should not apply. Review the requirements and consider applying for suitable fresher or trainee roles.</p>
      </section>}

      {result && mode === "analyze" && <section className="results-area"><div className="results-title"><div><div className="eyebrow">RESUME CHECK</div><h2>{result.candidate_name || "Your resume"}</h2></div><span className="status-pill">Done</span></div><div className="summary-card"><div className="summary-icon">✦</div><div><h3>Quick summary</h3><p>{result.professional_summary}</p></div></div><div className="results-grid"><div className="result-card"><Section title="Contact details" items={result.contact_details}/><Section title="Education" items={result.education}/><Section title="Experience" items={result.experience}/></div><div className="result-card"><Section title="Technical skills" items={result.technical_skills}/><Section title="Soft skills" items={result.soft_skills}/><Section title="Certifications" items={result.certifications}/></div><div className="result-card"><Section title="Projects" items={result.projects}/><Section title="Achievements" items={result.achievements}/></div><div className="result-card highlight-card"><Section title="Suggested job roles" items={result.suggested_roles}/><Section title="How to improve" items={result.improvement_suggestions}/></div></div></section>}
      <footer>SmartHire AI <span>·</span> Know your match. Improve step by step.</footer>
    </div>
  </main>;
}
