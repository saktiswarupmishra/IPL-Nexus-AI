"""
FastAPI application – IPL Intelligence Hub ML Service.

Endpoints:
    POST /predict/match-winner    – pre-match winner prediction
    POST /predict/win-probability – live in-match win probability
    GET  /models                  – list available model info
"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Any, Optional

import motor.motor_asyncio as motor
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.config import settings
from app.feature_engineering import build_match_features
from app.models.match_predictor import (
    get_feature_importance,
    is_model_loaded,
    load_model,
    predict_winner,
)
from app.models.win_probability import calculate_win_probability

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s  %(message)s",
)
logger = logging.getLogger("ipl_ml_api")

# ── Shared state ─────────────────────────────────────────────────────────────
db_client: motor.AsyncIOMotorClient | None = None
db: Any = None


# ── Lifespan (startup / shutdown) ───────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    global db_client, db
    # Startup
    logger.info("Connecting to MongoDB …")
    db_client = motor.AsyncIOMotorClient(settings.MONGODB_URI)
    db = db_client[settings.MONGODB_DATABASE]
    try:
        await db.command("ping")
        logger.info("✓ MongoDB connected")
    except Exception as exc:
        logger.warning("MongoDB not reachable (%s) – predictions will use heuristic fallback", exc)

    model_loaded = load_model()
    logger.info("Model loaded: %s", model_loaded)

    yield

    # Shutdown
    if db_client:
        db_client.close()
    logger.info("ML Service shut down")


# ── FastAPI app ──────────────────────────────────────────────────────────────
app = FastAPI(
    title=settings.API_TITLE,
    version=settings.API_VERSION,
    description="Machine-learning powered cricket match predictions for the IPL Intelligence Hub.",
    lifespan=lifespan,
)


# ── Request / Response schemas ───────────────────────────────────────────────

class MatchWinnerRequest(BaseModel):
    team1: str = Field(..., description="First team name")
    team2: str = Field(..., description="Second team name")
    venue: str = Field("Unknown", description="Match venue")
    toss_winner: str = Field("", description="Team that won the toss")
    toss_decision: str = Field("field", description="bat or field")


class MatchWinnerResponse(BaseModel):
    team1: str
    team2: str
    prediction: str
    team1_win_probability: float
    team2_win_probability: float
    confidence: float
    method: str
    feature_importance: dict[str, float]
    timestamp: str


class WinProbabilityRequest(BaseModel):
    innings: int = Field(1, ge=1, le=2)
    batting_team: str
    bowling_team: str
    current_score: int = Field(0, ge=0)
    wickets_lost: int = Field(0, ge=0, le=10)
    overs_completed: float = Field(0.0, ge=0.0, le=20.0)
    target: Optional[int] = Field(None, ge=0, description="Required for 2nd innings")
    team1_strength: Optional[float] = Field(None, ge=0, le=1)
    team2_strength: Optional[float] = Field(None, ge=0, le=1)


class WinProbabilityResponse(BaseModel):
    batting_team: str
    bowling_team: str
    batting_team_probability: float
    bowling_team_probability: float
    innings: int
    match_phase: str
    factors: dict[str, Any]
    method: str
    timestamp: str


class ModelInfo(BaseModel):
    name: str
    loaded: bool
    method: str
    feature_count: int
    feature_importance: dict[str, float]


# ── Endpoints ────────────────────────────────────────────────────────────────

@app.post("/predict/match-winner", response_model=MatchWinnerResponse)
async def predict_match_winner(req: MatchWinnerRequest):
    """Predict the winner of an upcoming match."""
    try:
        features = await build_match_features(
            team1=req.team1,
            team2=req.team2,
            venue=req.venue,
            toss_winner=req.toss_winner or req.team1,
            toss_decision=req.toss_decision,
            db=db,
        )
    except Exception as exc:
        logger.error("Feature engineering failed: %s", exc)
        raise HTTPException(status_code=500, detail=f"Feature engineering error: {exc}")

    result = predict_winner(features)

    return MatchWinnerResponse(
        team1=req.team1,
        team2=req.team2,
        prediction=req.team1 if result["prediction"] == "team1" else req.team2,
        team1_win_probability=result["team1_win_probability"],
        team2_win_probability=result["team2_win_probability"],
        confidence=result["confidence"],
        method=result["method"],
        feature_importance=result.get("feature_importance", {}),
        timestamp=datetime.now(timezone.utc).isoformat(),
    )


@app.post("/predict/win-probability", response_model=WinProbabilityResponse)
async def predict_win_probability(req: WinProbabilityRequest):
    """Calculate live win probability for an in-progress match."""
    if req.innings == 2 and req.target is None:
        raise HTTPException(status_code=422, detail="target is required for 2nd innings")

    state = req.model_dump()
    if state.get("target") is None:
        state["target"] = 0

    result = calculate_win_probability(state)

    return WinProbabilityResponse(
        **result,
        timestamp=datetime.now(timezone.utc).isoformat(),
    )


@app.get("/models", response_model=list[ModelInfo])
async def list_models():
    """List available ML models and their status."""
    importance = get_feature_importance()
    return [
        ModelInfo(
            name="match_predictor",
            loaded=is_model_loaded(),
            method="XGBoost / RandomForest" if is_model_loaded() else "heuristic_fallback",
            feature_count=len(importance),
            feature_importance=importance,
        ),
        ModelInfo(
            name="win_probability",
            loaded=True,   # always available (heuristic)
            method="live_heuristic",
            feature_count=0,
            feature_importance={},
        ),
    ]


@app.get("/health")
async def health():
    """Health-check endpoint."""
    return {
        "status": "healthy",
        "model_loaded": is_model_loaded(),
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
