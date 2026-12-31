from dataclasses import dataclass

from app.config import Settings
from app.schemas import AssessmentCreate


@dataclass(frozen=True)
class RiskResult:
    average_score: float
    risk_level: str
    reasons: list[str]
    strengths: list[str]
    areas_to_improve: list[str]


def assess_risk(data: AssessmentCreate, settings: Settings) -> RiskResult:
    average = round(sum(subject.score for subject in data.subjects) / len(data.subjects), 2)
    high_reasons = []
    moderate_reasons = []

    if average < settings.high_risk_average_below:
        high_reasons.append(
            f"Subject average ({average:.1f}%) is below {settings.high_risk_average_below:.1f}%."
        )
    elif average < settings.moderate_risk_average_below:
        moderate_reasons.append(
            f"Subject average ({average:.1f}%) is below {settings.moderate_risk_average_below:.1f}%."
        )

    if data.attendance_rate < settings.high_risk_attendance_below:
        high_reasons.append(
            f"Attendance ({data.attendance_rate:.1f}%) is below {settings.high_risk_attendance_below:.1f}%."
        )
    elif data.attendance_rate < settings.moderate_risk_attendance_below:
        moderate_reasons.append(
            f"Attendance ({data.attendance_rate:.1f}%) is below {settings.moderate_risk_attendance_below:.1f}%."
        )

    if data.assignment_completion < settings.high_risk_assignment_below:
        high_reasons.append(
            "Assignment completion "
            f"({data.assignment_completion:.1f}%) is below {settings.high_risk_assignment_below:.1f}%."
        )
    elif data.assignment_completion < settings.moderate_risk_assignment_below:
        moderate_reasons.append(
            "Assignment completion "
            f"({data.assignment_completion:.1f}%) is below {settings.moderate_risk_assignment_below:.1f}%."
        )

    if data.weekly_study_hours < settings.min_weekly_study_hours:
        moderate_reasons.append(
            f"Weekly study time ({data.weekly_study_hours:g} hours) is below "
            f"the {settings.min_weekly_study_hours:g}-hour guideline."
        )

    risk_level = "high" if high_reasons else "moderate" if moderate_reasons else "low"
    reasons = high_reasons + moderate_reasons
    if not reasons:
        reasons.append("All entered indicators meet the configured thresholds.")

    sorted_scores = sorted(data.subjects, key=lambda item: item.score, reverse=True)
    strengths = [
        f"{item.subject} ({item.score:g}%)"
        for item in sorted_scores
        if item.score >= settings.moderate_risk_average_below
    ]
    areas = [
        f"{item.subject} ({item.score:g}%)"
        for item in sorted(data.subjects, key=lambda item: item.score)
        if item.score < settings.moderate_risk_average_below
    ]
    return RiskResult(average, risk_level, reasons, strengths, areas)
