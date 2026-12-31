from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class SubjectScoreInput(BaseModel):
    subject: str = Field(min_length=1, max_length=80)
    score: float = Field(ge=0, le=100)

    @field_validator("subject")
    @classmethod
    def clean_subject(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Subject cannot be blank")
        return value


class AssessmentCreate(BaseModel):
    student_name: str = Field(min_length=1, max_length=120)
    grade_level: str = Field(min_length=1, max_length=40)
    attendance_rate: float = Field(ge=0, le=100)
    assignment_completion: float = Field(ge=0, le=100)
    weekly_study_hours: float = Field(ge=0, le=100)
    subjects: list[SubjectScoreInput] = Field(min_length=1, max_length=20)

    @field_validator("student_name", "grade_level")
    @classmethod
    def trim_required_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("This field cannot be blank")
        return value

    @field_validator("subjects")
    @classmethod
    def unique_subject_names(cls, value: list[SubjectScoreInput]) -> list[SubjectScoreInput]:
        names = [item.subject.casefold() for item in value]
        if len(names) != len(set(names)):
            raise ValueError("Subject names must be unique")
        return value


class SubjectScoreOut(BaseModel):
    subject: str
    score: float
    model_config = ConfigDict(from_attributes=True)


class AssessmentOut(BaseModel):
    id: str
    student_id: str
    student_name: str
    grade_level: str
    average_score: float
    attendance_rate: float
    assignment_completion: float
    weekly_study_hours: float
    risk_level: Literal["low", "moderate", "high"]
    risk_reasons: list[str]
    strengths: list[str]
    areas_to_improve: list[str]
    analysis: str | None
    recommendations: list[str]
    study_schedule: list[str]
    subjects: list[SubjectScoreOut]
    created_at: datetime


class ChatRequest(BaseModel):
    student_id: str = Field(min_length=1, max_length=36)
    question: str = Field(min_length=3, max_length=2000)

    @field_validator("question")
    @classmethod
    def non_blank_question(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Question cannot be blank")
        return value


class ChatResponse(BaseModel):
    answer: str
    sources: list[str]
