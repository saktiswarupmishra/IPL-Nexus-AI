"""
IPL Intelligence Hub - Prediction Service
Uses trained ML models (or heuristic fallback) for match predictions.
"""
import httpx
import logging
from app.config import get_settings
from app.database import get_db
from app.models.prediction import MatchPredictionRequest, WinProbabilityRequest

logger = logging.getLogger(__name__)
settings = get_settings()


async def _get_team_stats(team: str) -> dict:
    db = get_db()
    total = await db.matches.count_documents({"$or": [{"team1": team}, {"team2": team}]})
    wins = await db.matches.count_documents({"winner": team})
    return {"total": total, "wins": wins, "win_rate": wins / max(total, 1)}


async def predict_winner(req: MatchPredictionRequest) -> dict:
    """Predict match winner using ML model via ml_service, falling back to heuristic if needed."""
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            res = await client.post(
                f"{settings.ML_SERVICE_URL}/predict/match-winner",
                json={
                    "team1": req.team1,
                    "team2": req.team2,
                    "venue": req.venue,
                    "toss_winner": req.toss_winner,
                    "toss_decision": req.toss_decision
                }
            )
            if res.status_code == 200:
                data = res.json()
                return {
                    "predicted_winner": data["prediction"],
                    "win_probability": {
                        req.team1: data["team1_win_probability"],
                        req.team2: data["team2_win_probability"]
                    },
                    "model_used": data["method"],
                    "confidence": data["confidence"],
                    "features_importance": data["feature_importance"],
                    "explanation": f"{data['prediction']} is predicted to win based on ML model predictions ({data['method']})."
                }
    except Exception as e:
        logger.warning("ML Service predict-winner call failed (falling back to heuristic): %s", e)

    t1_stats = await _get_team_stats(req.team1)
    t2_stats = await _get_team_stats(req.team2)
    db = get_db()

    # Head-to-head
    h2h = await db.matches.count_documents({"winner": req.team1, "$or": [
        {"team1": req.team2, "team2": req.team1}, {"team1": req.team1, "team2": req.team2}
    ]})
    h2h_total = await db.matches.count_documents({"$or": [
        {"team1": req.team1, "team2": req.team2}, {"team1": req.team2, "team2": req.team1}
    ]})

    # Venue advantage
    v1 = await db.matches.count_documents({"venue": req.venue, "winner": req.team1})
    v2 = await db.matches.count_documents({"venue": req.venue, "winner": req.team2})
    v_total = await db.matches.count_documents({"venue": req.venue})

    # Toss advantage
    toss_bonus = 0.05 if req.toss_winner == req.team1 else -0.05

    # Calculate probabilities
    base1 = t1_stats["win_rate"]
    base2 = t2_stats["win_rate"]
    h2h_factor1 = (h2h / max(h2h_total, 1)) * 0.2
    h2h_factor2 = ((h2h_total - h2h) / max(h2h_total, 1)) * 0.2
    venue_factor1 = (v1 / max(v_total, 1)) * 0.15
    venue_factor2 = (v2 / max(v_total, 1)) * 0.15

    score1 = base1 * 0.5 + h2h_factor1 + venue_factor1 + toss_bonus
    score2 = base2 * 0.5 + h2h_factor2 + venue_factor2 - toss_bonus

    total_score = score1 + score2
    prob1 = round(score1 / max(total_score, 0.01), 4)
    prob2 = round(score2 / max(total_score, 0.01), 4)

    predicted_winner = req.team1 if prob1 > prob2 else req.team2

    return {
        "predicted_winner": predicted_winner,
        "win_probability": {req.team1: prob1, req.team2: prob2},
        "model_used": "heuristic_v1",
        "confidence": round(max(prob1, prob2), 4),
        "features_importance": {
            "overall_win_rate": 0.50,
            "head_to_head": 0.20,
            "venue_advantage": 0.15,
            "toss_advantage": 0.10,
            "recent_form": 0.05
        },
        "explanation": f"{predicted_winner} is predicted to win based on overall win rate, head-to-head record, and venue stats."
    }


async def predict_win_prob(req: WinProbabilityRequest) -> dict:
    """Predict live win probability using ML service, falling back to heuristic if needed."""
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            batting_team = req.team1 if req.innings == 1 else req.team2
            bowling_team = req.team2 if req.innings == 1 else req.team1
            res = await client.post(
                f"{settings.ML_SERVICE_URL}/predict/win-probability",
                json={
                    "innings": req.innings,
                    "batting_team": batting_team,
                    "bowling_team": bowling_team,
                    "current_score": req.current_score,
                    "wickets_lost": req.current_wickets,
                    "overs_completed": req.current_over,
                    "target": req.target
                }
            )
            if res.status_code == 200:
                data = res.json()
                if req.innings == 1:
                    t1_prob = data["batting_team_probability"]
                    t2_prob = data["bowling_team_probability"]
                else:
                    t2_prob = data["batting_team_probability"]
                    t1_prob = data["bowling_team_probability"]
                predicted_winner = req.team1 if t1_prob > t2_prob else req.team2
                momentum = "batting" if (req.innings == 2 and t2_prob > 0.5) or (req.innings == 1 and t1_prob > 0.5) else "bowling"
                return {
                    "team1_probability": t1_prob,
                    "team2_probability": t2_prob,
                    "predicted_winner": predicted_winner,
                    "momentum": momentum
                }
    except Exception as e:
        logger.warning("ML Service win-probability call failed (falling back to heuristic): %s", e)

    db = get_db()
    venue_matches = await db.matches.find({"venue": req.venue}).to_list(200)

    # Calculate average scores at venue
    avg_first = 165  # default
    if venue_matches:
        match_ids = [m["match_id"] for m in venue_matches]
        score_pipeline = [
            {"$match": {"match_id": {"$in": match_ids}, "inning": 1}},
            {"$group": {"_id": "$match_id", "total": {"$sum": {"$add": ["$runs_off_bat", "$extras"]}}}},
            {"$group": {"_id": None, "avg": {"$avg": "$total"}}}
        ]
        result = await db.deliveries.aggregate(score_pipeline).to_list(1)
        if result:
            avg_first = result[0]["avg"]

    if req.innings == 1:
        # Project final score
        balls_done = int(req.current_over) * 6 + int((req.current_over % 1) * 10)
        balls_remaining = 120 - balls_done
        current_rr = req.current_score / max(balls_done / 6, 1)
        projected = req.current_score + (current_rr * balls_remaining / 6)
        wicket_factor = max(0, 1 - (req.current_wickets * 0.08))
        projected *= wicket_factor
        prob1 = min(0.95, max(0.05, projected / (avg_first * 2)))
        prob2 = 1 - prob1
    else:
        # Chase scenario
        target = req.target or int(avg_first)
        runs_needed = target - req.current_score
        balls_done = int(req.current_over) * 6 + int((req.current_over % 1) * 10)
        balls_remaining = 120 - balls_done
        required_rr = (runs_needed / max(balls_remaining / 6, 0.1))
        current_rr = req.current_score / max(balls_done / 6, 1)
        rr_ratio = current_rr / max(required_rr, 0.1)
        wicket_factor = max(0, 1 - (req.current_wickets * 0.1))
        prob2 = min(0.95, max(0.05, rr_ratio * 0.5 * wicket_factor))
        prob1 = 1 - prob2

    predicted_winner = req.team1 if prob1 > prob2 else req.team2
    momentum = "batting" if (req.innings == 2 and prob2 > 0.5) or (req.innings == 1 and prob1 > 0.5) else "bowling"

    return {
        "team1_probability": round(prob1, 4),
        "team2_probability": round(prob2, 4),
        "predicted_winner": predicted_winner,
        "momentum": momentum
    }
