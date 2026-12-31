from app.config import Settings
from app.schemas import AssessmentCreate, SubjectScoreInput
from app.services.risk import assess_risk


def payload(**updates):
    values = {
        "student_name": "Test Student",
        "grade_level": "10",
        "attendance_rate": 90,
        "assignment_completion": 90,
        "weekly_study_hours": 8,
        "subjects": [
            SubjectScoreInput(subject="Math", score=80),
            SubjectScoreInput(subject="Science", score=70),
        ],
    }
    values.update(updates)
    return AssessmentCreate(**values)


def test_assessment_is_low_when_all_indicators_meet_thresholds():
    result = assess_risk(payload(), Settings())
    assert result.average_score == 75
    assert result.risk_level == "low"
    assert result.reasons == ["All entered indicators meet the configured thresholds."]


def test_high_risk_threshold_takes_precedence_and_reports_each_trigger():
    result = assess_risk(
        payload(attendance_rate=60, subjects=[SubjectScoreInput(subject="Math", score=40)]),
        Settings(),
    )
    assert result.risk_level == "high"
    assert len(result.reasons) >= 2
    assert any("Subject average" in reason for reason in result.reasons)
    assert any("Attendance" in reason for reason in result.reasons)


def test_study_hours_below_guideline_marks_moderate_risk():
    result = assess_risk(payload(weekly_study_hours=2), Settings())
    assert result.risk_level == "moderate"
    assert any("study time" in reason for reason in result.reasons)
