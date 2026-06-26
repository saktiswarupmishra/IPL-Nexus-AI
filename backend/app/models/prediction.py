"""
IPL Intelligence Hub - Prediction Models
"""
from pydantic import BaseModel
from typing import Optional, Dict, List


class MatchPredictionRequest(BaseModel):
    team1: str
    team2: str
    venue: str
    toss_winner: str
    toss_decision: str
    city: Optional[str] = None


class MatchPredictionResponse(BaseModel):
    predicted_winner: str
    win_probability: Dict[str, float]
    model_used: str
    confidence: float
    features_importance: Optional[Dict[str, float]] = None
    explanation: Optional[str] = None


class WinProbabilityRequest(BaseModel):
    team1: str
    team2: str
    venue: str
    current_score: int
    current_wickets: int
    current_over: float
    target: Optional[int] = None
    innings: int = 1


class WinProbabilityResponse(BaseModel):
    team1_probability: float
    team2_probability: float
    predicted_winner: str
    momentum: str


class FantasyXIRequest(BaseModel):
    team1: str
    team2: str
    venue: str


class FantasyXIResponse(BaseModel):
    fantasy_xi: List[Dict]
    captain: Dict
    vice_captain: Dict
    total_points_predicted: float
    reasoning: str


class SimilarPlayerRequest(BaseModel):
    player_name: str
    top_n: int = 5
    role_filter: Optional[str] = None


class SimilarPlayerResponse(BaseModel):
    query_player: str
    similar_players: List[Dict]
