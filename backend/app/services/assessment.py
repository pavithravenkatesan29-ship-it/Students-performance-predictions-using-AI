from app.models import Assessment


def parse_bullets(section: str, next_section: str | None = None) -> list[str]:
    start = section.find(":")
    if start < 0:
        return []
    text = section[start + 1 :]
    if next_section:
        end = text.casefold().find(next_section.casefold())
        if end >= 0:
            text = text[:end]
    return [
        line.strip().lstrip("-*• ").strip()
        for line in text.splitlines()
        if line.strip().lstrip("-*• ").strip()
    ]


def assessment_output(assessment: Assessment) -> dict:
    analysis = assessment.analysis or ""
    analysis_section = analysis
    marker = "Recommendations:"
    if marker.casefold() in analysis.casefold():
        position = analysis.casefold().find(marker.casefold())
        analysis_section = analysis[:position].strip()

    schedule_marker = "5-Day Study Schedule:"
    recommendations = (
        parse_bullets(
            analysis[analysis.casefold().find(marker.casefold()) :],
            schedule_marker,
        )
        if marker.casefold() in analysis.casefold()
        else []
    )
    schedule = parse_bullets(
        analysis[analysis.casefold().find(schedule_marker.casefold()) :]
    ) if schedule_marker.casefold() in analysis.casefold() else []
    return {
        "id": assessment.id,
        "student_id": assessment.student_id,
        "student_name": assessment.student.name,
        "grade_level": assessment.student.grade_level,
        "average_score": assessment.average_score,
        "attendance_rate": assessment.attendance_rate,
        "assignment_completion": assessment.assignment_completion,
        "weekly_study_hours": assessment.weekly_study_hours,
        "risk_level": assessment.risk_level,
        "risk_reasons": [item for item in assessment.risk_reasons.split("\n") if item],
        "strengths": [item for item in assessment.strengths.split("\n") if item],
        "areas_to_improve": [
            item for item in assessment.areas_to_improve.split("\n") if item
        ],
        "analysis": analysis_section or None,
        "recommendations": recommendations,
        "study_schedule": schedule,
        "subjects": [
            {"subject": item.subject, "score": item.score}
            for item in assessment.subject_scores
        ],
        "created_at": assessment.created_at,
    }
