"""
IPL Intelligence Hub - Prediction Routes
"""
from fastapi import APIRouter, HTTPException
from app.models.prediction import (
    MatchPredictionRequest, MatchPredictionResponse,
    WinProbabilityRequest, WinProbabilityResponse,
    FantasyXIRequest, FantasyXIResponse,
    SimilarPlayerRequest, SimilarPlayerResponse
)

router = APIRouter(prefix="/api/predict", tags=["Predictions"])


@router.post("/match-winner")
async def predict_match_winner(req: MatchPredictionRequest):
    try:
        from app.services.prediction_service import predict_winner
        return await predict_winner(req)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/win-probability")
async def predict_win_probability(req: WinProbabilityRequest):
    try:
        from app.services.prediction_service import predict_win_prob
        return await predict_win_prob(req)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/models")
async def list_models():
    return {
        "models": [
            {"name": "logistic_regression", "type": "classification", "status": "active"},
            {"name": "random_forest", "type": "classification", "status": "active"},
            {"name": "xgboost", "type": "classification", "status": "active"},
            {"name": "lightgbm", "type": "classification", "status": "active"},
        ]
    }
