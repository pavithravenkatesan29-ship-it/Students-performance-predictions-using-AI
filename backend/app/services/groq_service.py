from groq import Groq

from app.config import Settings
from app.schemas import AssessmentCreate
from app.services.risk import RiskResult


class AIUnavailableError(RuntimeError):
    pass


def _client(settings: Settings) -> Groq:
    if not settings.groq_api_key:
        raise AIUnavailableError("AI features require GROQ_API_KEY to be configured.")
    return Groq(api_key=settings.groq_api_key)


def _complete(settings: Settings, system_prompt: str, user_prompt: str) -> str:
    response = _client(settings).chat.completions.create(
        model=settings.groq_model,
        temperature=0.4,
        max_tokens=900,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    )
    content = response.choices[0].message.content
    if not content:
        raise RuntimeError("The AI provider returned an empty response.")
    return content.strip()


def generate_analysis(
    settings: Settings, data: AssessmentCreate, risk: RiskResult
) -> str:
    scores = ", ".join(f"{item.subject}: {item.score:g}%" for item in data.subjects)
    return _complete(
        settings,
        "You are a supportive academic coach. Use only the supplied facts. "
        "Explain that this is a current-indicator review, not a guaranteed exam result. "
        "Avoid diagnosing learning or health conditions. Be specific and encouraging.",
        (
            f"Grade: {data.grade_level}; subject scores: {scores}; "
            f"average: {risk.average_score}%; attendance: {data.attendance_rate}%; "
            f"assignment completion: {data.assignment_completion}%; "
            f"weekly study: {data.weekly_study_hours} hours; "
            f"rules-based risk: {risk.risk_level}; rule reasons: {' '.join(risk.reasons)}. "
            f"Strengths: {', '.join(risk.strengths) or 'none met the configured strength threshold'}. "
            f"Areas to improve: {', '.join(risk.areas_to_improve) or 'none below the configured threshold'}. "
            "Give a concise explanation, 3-5 practical personalized recommendations, and a "
            "simple 5-day study schedule. Format exactly with sections "
            "'Analysis:', 'Recommendations:' (one bullet per item), and "
            "'5-Day Study Schedule:' (one bullet per day)."
        ),
    )


def answer_question(settings: Settings, question: str, context: str) -> str:
    return _complete(
        settings,
        "You are a helpful academic support chatbot. Answer clearly, age-appropriately, "
        "and without claiming certainty about grades or future results. Use the provided "
        "retrieved guidance and student context when relevant. If context is insufficient, "
        "say so and ask a focused follow-up question.",
        f"Retrieved academic guidance and student context:\n{context}\n\nStudent question:\n{question}",
    )
