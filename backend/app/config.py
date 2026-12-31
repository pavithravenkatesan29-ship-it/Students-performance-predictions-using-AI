from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


ROOT_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"
    database_url: str = f"sqlite:///{(ROOT_DIR / 'backend' / 'student_performance.db').as_posix()}"
    chroma_persist_directory: str = str(ROOT_DIR / "backend" / "chroma_data")
    cors_origins: str = "http://localhost:5173"

    high_risk_average_below: float = 50
    high_risk_attendance_below: float = 65
    high_risk_assignment_below: float = 50
    moderate_risk_average_below: float = 65
    moderate_risk_attendance_below: float = 80
    moderate_risk_assignment_below: float = 70
    min_weekly_study_hours: float = 5

    model_config = SettingsConfigDict(
        env_file=ROOT_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
