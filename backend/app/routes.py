from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.config import Settings, get_settings
from app.database import get_db
from app.models import Assessment, Student, SubjectScore
from app.schemas import AssessmentCreate, AssessmentOut, ChatRequest, ChatResponse
from app.services.assessment import assessment_output
from app.services.groq_service import (
    AIUnavailableError,
    answer_question,
    generate_analysis,
)
from app.services.knowledge import retrieve_guidance
from app.services.risk import assess_risk


router = APIRouter(prefix="/api")


@router.post(
    "/assessments",
    response_model=AssessmentOut,
    status_code=status.HTTP_201_CREATED,
)
def create_assessment(
    payload: AssessmentCreate,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
):
    risk = assess_risk(payload, settings)
    student = Student(name=payload.student_name, grade_level=payload.grade_level)
    assessment = Assessment(
        student=student,
        attendance_rate=payload.attendance_rate,
        assignment_completion=payload.assignment_completion,
        weekly_study_hours=payload.weekly_study_hours,
        average_score=risk.average_score,
        risk_level=risk.risk_level,
        risk_reasons="\n".join(risk.reasons),
        strengths="\n".join(risk.strengths),
        areas_to_improve="\n".join(risk.areas_to_improve),
    )
    assessment.subject_scores = [
        SubjectScore(subject=item.subject, score=item.score) for item in payload.subjects
    ]
    try:
        assessment.analysis = generate_analysis(settings, payload, risk)
    except AIUnavailableError as exc:
        assessment.analysis = None
        ai_message = str(exc)
    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=502, detail="AI analysis could not be generated. Please try again."
        ) from exc
    else:
        ai_message = None

    db.add(assessment)
    db.commit()
    db.refresh(assessment)
    response = assessment_output(assessment)
    if ai_message:
        response["analysis"] = ai_message
    return response


@router.get("/students/{student_id}/assessments", response_model=list[AssessmentOut])
def list_assessments(student_id: str, db: Session = Depends(get_db)):
    student = db.get(Student, student_id)
    if student is None:
        raise HTTPException(status_code=404, detail="Student not found.")
    records = db.scalars(
        select(Assessment)
        .where(Assessment.student_id == student_id)
        .options(joinedload(Assessment.student), joinedload(Assessment.subject_scores))
        .order_by(Assessment.created_at.desc())
    ).unique().all()
    return [assessment_output(item) for item in records]


@router.post("/chat", response_model=ChatResponse)
def chat(
    payload: ChatRequest,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
):
    student = db.get(Student, payload.student_id)
    if student is None:
        raise HTTPException(status_code=404, detail="Student not found.")

    latest = db.scalars(
        select(Assessment)
        .where(Assessment.student_id == student.id)
        .options(joinedload(Assessment.subject_scores))
        .order_by(Assessment.created_at.desc())
        .limit(1)
    ).unique().first()
    student_context = "No assessment has been submitted yet."
    if latest:
        scores = ", ".join(f"{item.subject} {item.score:g}%" for item in latest.subject_scores)
        student_context = (
            f"Student grade level: {student.grade_level}; latest subject scores: {scores}; "
            f"average: {latest.average_score:g}%; risk level: {latest.risk_level}; "
            f"risk reasons: {latest.risk_reasons}; attendance: {latest.attendance_rate:g}%; "
            f"assignment completion: {latest.assignment_completion:g}%."
        )

    try:
        guidance, sources = retrieve_guidance(payload.question)
        answer = answer_question(
            settings,
            payload.question,
            f"{student_context}\n\nRetrieved study guidance:\n{guidance}",
        )
    except AIUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=502, detail="Academic chat is temporarily unavailable."
        ) from exc
    return ChatResponse(answer=answer, sources=sources)
