"""
Configuration settings for the IPL ML Service.
Centralizes all environment-driven configuration with sensible defaults.
"""

import os
from pathlib import Path
from pydantic_settings import BaseSettings


# ── Path constants ──────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent.parent
SAVED_MODELS_DIR = BASE_DIR / "saved_models"
SAVED_MODELS_DIR.mkdir(parents=True, exist_ok=True)


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # ── MongoDB ─────────────────────────────────────────────────────────────
    MONGODB_URI: str = "mongodb://localhost:27017/ipl_nexus"
    MONGODB_DATABASE: str = "ipl_nexus"

    # ── MLflow ──────────────────────────────────────────────────────────────
    MLFLOW_TRACKING_URI: str = "http://localhost:5000"
    MLFLOW_EXPERIMENT_NAME: str = "ipl-match-prediction"

    # ── Model paths ─────────────────────────────────────────────────────────
    MATCH_PREDICTOR_PATH: str = str(SAVED_MODELS_DIR / "match_predictor.joblib")
    FEATURE_COLUMNS_PATH: str = str(SAVED_MODELS_DIR / "feature_columns.joblib")
    SCALER_PATH: str = str(SAVED_MODELS_DIR / "scaler.joblib")

    # ── Training hyper-parameters ───────────────────────────────────────────
    TEST_SIZE: float = 0.2
    CV_FOLDS: int = 5
    RANDOM_STATE: int = 42

    # ── API ──────────────────────────────────────────────────────────────────
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8001
    API_TITLE: str = "IPL Intelligence Hub – ML Service"
    API_VERSION: str = "1.0.0"

    class Config:
        env_prefix = ""
        env_file = ".env"
        extra = "ignore"


settings = Settings()
