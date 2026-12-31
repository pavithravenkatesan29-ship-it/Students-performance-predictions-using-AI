import { useState } from "react";
import { askAcademicQuestion, createAssessment } from "./api.js";
import PerformanceChart from "./PerformanceChart.jsx";

const initialForm = {
  student_name: "",
  grade_level: "",
  attendance_rate: "",
  assignment_completion: "",
  weekly_study_hours: "",
  subjects: [{ subject: "", score: "" }],
};

function displayPercent(value) {
  return `${Number(value).toFixed(1)}%`;
}

export default function App() {
  const [form, setForm] = useState(initialForm);
  const [assessment, setAssessment] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [question, setQuestion] = useState("");
  const [chatAnswer, setChatAnswer] = useState(null);
  const [chatLoading, setChatLoading] = useState(false);

  function updateField(event) {
    setForm((current) => ({ ...current, [event.target.name]: event.target.value }));
  }

  function updateSubject(index, key, value) {
    setForm((current) => ({
      ...current,
      subjects: current.subjects.map((subject, position) =>
        position === index ? { ...subject, [key]: value } : subject,
      ),
    }));
  }

  function addSubject() {
    setForm((current) => ({ ...current, subjects: [...current.subjects, { subject: "", score: "" }] }));
  }

  function removeSubject(index) {
    setForm((current) => ({
      ...current,
      subjects: current.subjects.filter((_, position) => position !== index),
    }));
  }

  async function submitAssessment(event) {
    event.preventDefault();
    setLoading(true);
    setError("");
    setChatAnswer(null);
    try {
      const result = await createAssessment({
        ...form,
        attendance_rate: Number(form.attendance_rate),
        assignment_completion: Number(form.assignment_completion),
        weekly_study_hours: Number(form.weekly_study_hours),
        subjects: form.subjects.map((item) => ({
          subject: item.subject,
          score: Number(item.score),
        })),
      });
      setAssessment(result);
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoading(false);
    }
  }

  async function submitQuestion(event) {
    event.preventDefault();
    if (!assessment || !question.trim()) return;
    setChatLoading(true);
    setError("");
    try {
      const result = await askAcademicQuestion(assessment.student_id, question.trim());
      setChatAnswer(result);
      setQuestion("");
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setChatLoading(false);
    }
  }

  return (
    <main className="page-shell">
      <header className="topbar">
        <a className="brand" href="#" aria-label="Student Performance Support home">
          <span className="brand-mark">S</span>
          <span>Study<span className="brand-light">wise</span></span>
        </a>
        <span className="topbar-note">Academic support, made personal</span>
      </header>

      <section className="hero">
        <div>
          <p className="eyebrow">YOUR ACADEMIC CHECK-IN</p>
          <h1>Make your next step<br /><span>your strongest one.</span></h1>
          <p className="hero-copy">
            Add your current indicators to see what’s going well and where a little focused effort can help.
          </p>
        </div>
        <div className="hero-illustration" aria-hidden="true">
          <div className="hero-orbit orbit-one" />
          <div className="hero-orbit orbit-two" />
          <div className="hero-book"><span /><span /><span /></div>
          <div className="hero-spark">✦</div>
        </div>
      </section>

      {error && <div className="notice error-notice" role="alert">{error}</div>}

      <div className="content-grid">
        <section className="card form-card">
          <div className="card-heading">
            <div className="step-badge">01</div>
            <div>
              <h2>Your learning snapshot</h2>
              <p>Use your recent scores and routines for a helpful check-in.</p>
            </div>
          </div>
          <form onSubmit={submitAssessment}>
            <div className="field-grid">
              <label>
                Student name
                <input name="student_name" value={form.student_name} onChange={updateField} required maxLength="120" placeholder="Your name" />
              </label>
              <label>
                Grade / year
                <input name="grade_level" value={form.grade_level} onChange={updateField} required maxLength="40" placeholder="e.g. Grade 10" />
              </label>
              <label>
                Attendance <span className="field-unit">(%)</span>
                <input type="number" name="attendance_rate" value={form.attendance_rate} onChange={updateField} required min="0" max="100" step="0.1" placeholder="0–100" />
              </label>
              <label>
                Assignments completed <span className="field-unit">(%)</span>
                <input type="number" name="assignment_completion" value={form.assignment_completion} onChange={updateField} required min="0" max="100" step="0.1" placeholder="0–100" />
              </label>
              <label className="full-width">
                Study time per week <span className="field-unit">(hours)</span>
                <input type="number" name="weekly_study_hours" value={form.weekly_study_hours} onChange={updateField} required min="0" max="100" step="0.5" placeholder="e.g. 8" />
              </label>
            </div>

            <div className="subject-heading">
              <div><h3>Subject scores</h3><p>Enter recent marks as percentages.</p></div>
            </div>
            <div className="subject-list">
              {form.subjects.map((item, index) => (
                <div className="subject-row" key={index}>
                  <label className="subject-name">
                    <span className="sr-only">Subject {index + 1} name</span>
                    <input value={item.subject} onChange={(event) => updateSubject(index, "subject", event.target.value)} required maxLength="80" placeholder={`Subject ${index + 1}`} />
                  </label>
                  <label className="subject-score">
                    <span className="sr-only">Subject {index + 1} score percent</span>
                    <input type="number" value={item.score} onChange={(event) => updateSubject(index, "score", event.target.value)} required min="0" max="100" step="0.1" placeholder="Score %" />
                  </label>
                  {form.subjects.length > 1 && (
                    <button className="icon-button" type="button" onClick={() => removeSubject(index)} aria-label={`Remove subject ${index + 1}`}>×</button>
                  )}
                </div>
              ))}
            </div>
            {form.subjects.length < 20 && <button className="text-button" type="button" onClick={addSubject}>＋ Add another subject</button>}
            <button className="primary-button submit-button" type="submit" disabled={loading}>
              {loading ? "Reviewing your snapshot…" : "Get my academic review"} <span aria-hidden="true">→</span>
            </button>
            <p className="privacy-note">Your information is used to prepare this review and is stored by this app.</p>
          </form>
        </section>

        <aside className="side-note">
          <span className="note-icon">✳</span>
          <h3>A snapshot, not a forecast</h3>
          <p>Your risk level is calculated from clear academic thresholds. AI offers supportive guidance—not a promise about future exam results.</p>
          <div className="note-divider" />
          <p className="note-small"><strong>Useful to have:</strong> recent subject marks, attendance, and a realistic estimate of your weekly study time.</p>
        </aside>
      </div>

      {assessment && (
        <section className="results-section" aria-live="polite">
          <div className="results-title">
            <div><p className="eyebrow">YOUR REVIEW</p><h2>A clearer view of your progress</h2></div>
            <span className={`risk-pill risk-${assessment.risk_level}`}>{assessment.risk_level} attention</span>
          </div>
          <div className="metrics-grid">
            <article className="metric-card"><span>Subject average</span><strong>{displayPercent(assessment.average_score)}</strong></article>
            <article className="metric-card"><span>Attendance</span><strong>{displayPercent(assessment.attendance_rate)}</strong></article>
            <article className="metric-card"><span>Assignments</span><strong>{displayPercent(assessment.assignment_completion)}</strong></article>
            <article className="metric-card"><span>Study / week</span><strong>{assessment.weekly_study_hours} <small>hrs</small></strong></article>
          </div>
          <div className="results-grid">
            <article className="card result-card">
              <h3>Scores by subject</h3>
              <PerformanceChart subjects={assessment.subjects} />
            </article>
            <article className="card result-card">
              <h3>What the indicators say</h3>
              <ul className="plain-list">
                {assessment.risk_reasons.map((reason, index) => <li key={index}>{reason}</li>)}
              </ul>
              {assessment.strengths.length > 0 && <div className="insight-block"><h4>Building on strengths</h4><p>{assessment.strengths.join(", ")}</p></div>}
              {assessment.areas_to_improve.length > 0 && <div className="insight-block"><h4>Good areas to focus on</h4><p>{assessment.areas_to_improve.join(", ")}</p></div>}
            </article>
          </div>
          <div className="results-grid">
            <article className="card result-card ai-card">
              <div className="section-kicker">GROQ AI SUPPORT</div>
              <h3>Your personalized review</h3>
              {assessment.analysis ? <p className="analysis-copy">{assessment.analysis}</p> : <p className="muted-copy">AI analysis is unavailable. Configure GROQ_API_KEY on the backend to receive personalized guidance.</p>}
              {assessment.recommendations.length > 0 && (
                <div className="insight-block"><h4>Recommendations</h4><ul className="plain-list">{assessment.recommendations.map((item, index) => <li key={index}>{item}</li>)}</ul></div>
              )}
              {assessment.study_schedule.length > 0 && (
                <div className="insight-block"><h4>5-day study schedule</h4><ol className="schedule-list">{assessment.study_schedule.map((item, index) => <li key={index}>{item}</li>)}</ol></div>
              )}
            </article>
            <article className="card result-card chat-card">
              <div className="section-kicker">ACADEMIC CHAT</div>
              <h3>Ask a study question</h3>
              <p className="muted-copy">Get an explanation grounded in your latest snapshot and study guidance.</p>
              {chatAnswer && <div className="chat-answer"><p>{chatAnswer.answer}</p>{chatAnswer.sources.length > 0 && <small>Guidance: {chatAnswer.sources.join(", ")}</small>}</div>}
              <form className="chat-form" onSubmit={submitQuestion}>
                <label className="sr-only" htmlFor="academic-question">Your academic question</label>
                <textarea id="academic-question" value={question} onChange={(event) => setQuestion(event.target.value)} required minLength="3" maxLength="2000" placeholder="What would you like help understanding?" />
                <button className="primary-button" type="submit" disabled={chatLoading}>{chatLoading ? "Thinking…" : "Ask question"} <span aria-hidden="true">→</span></button>
              </form>
            </article>
          </div>
          <p className="disclaimer">This review reflects the information entered and the institution’s configured rules. It is not a guaranteed prediction of future performance.</p>
        </section>
      )}
      <footer className="footer">Studywise <span>·</span> Small, steady steps add up.</footer>
    </main>
  );
}
