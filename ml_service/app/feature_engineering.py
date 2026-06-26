"""
Feature Engineering Pipeline for IPL Match Prediction.

Extracts historical performance signals from MongoDB match data and
transforms them into a numeric feature vector suitable for ML models.
All database operations use the async motor driver.
"""

from __future__ import annotations

import logging
from collections import defaultdict
from typing import Any

import numpy as np
import pandas as pd
from motor.motor_asyncio import AsyncIOMotorDatabase

logger = logging.getLogger(__name__)

# ── IPL team canonical names ────────────────────────────────────────────────
IPL_TEAMS = [
    "Chennai Super Kings",
    "Mumbai Indians",
    "Royal Challengers Bangalore",
    "Kolkata Knight Riders",
    "Delhi Capitals",
    "Rajasthan Royals",
    "Sunrisers Hyderabad",
    "Punjab Kings",
    "Gujarat Titans",
    "Lucknow Super Giants",
]

# Historical team strength priors (used as heuristic fallback)
TEAM_STRENGTH_PRIORS: dict[str, float] = {
    "Chennai Super Kings": 0.72,
    "Mumbai Indians": 0.70,
    "Kolkata Knight Riders": 0.62,
    "Royal Challengers Bangalore": 0.58,
    "Rajasthan Royals": 0.60,
    "Delhi Capitals": 0.55,
    "Sunrisers Hyderabad": 0.56,
    "Punjab Kings": 0.48,
    "Gujarat Titans": 0.65,
    "Lucknow Super Giants": 0.54,
}


# ── In-Memory Caches for Performance Optimization ────────────────────────────
_WIN_RATE_CACHE: dict[str, float] = {}
_H2H_CACHE: dict[str, dict[str, float]] = {}
_VENUE_CACHE: dict[str, dict[str, float]] = {}
_TOSS_CACHE: dict[str, dict[str, float]] = {}
_BAT_BOWL_CACHE: dict[str, dict[str, float]] = {}


# ─────────────────────────────────────────────────────────────────────────────
# Helper aggregation functions
# ─────────────────────────────────────────────────────────────────────────────

async def _team_win_rate(team: str, db: AsyncIOMotorDatabase) -> float:
    """Overall win-rate for *team* across all stored matches."""
    global _WIN_RATE_CACHE
    if team in _WIN_RATE_CACHE:
        return _WIN_RATE_CACHE[team]

    total = await db.matches.count_documents({
        "$or": [{"team1": team}, {"team2": team}]
    })
    if total == 0:
        res = TEAM_STRENGTH_PRIORS.get(team, 0.50)
    else:
        wins = await db.matches.count_documents({"winner": team})
        res = round(wins / total, 4)
    
    _WIN_RATE_CACHE[team] = res
    return res


async def _head_to_head(team1: str, team2: str, db: AsyncIOMotorDatabase) -> dict[str, float]:
    """Head-to-head record between two teams."""
    global _H2H_CACHE
    key = tuple(sorted([team1, team2]))
    if key in _H2H_CACHE:
        return _H2H_CACHE[key]

    query = {
        "$or": [
            {"team1": team1, "team2": team2},
            {"team1": team2, "team2": team1},
        ]
    }
    total = await db.matches.count_documents(query)
    if total == 0:
        res = {"team1_h2h_wins": 0.5, "team2_h2h_wins": 0.5, "h2h_matches": 0}
    else:
        t1_wins = await db.matches.count_documents({**query, "winner": team1})
        t2_wins = await db.matches.count_documents({**query, "winner": team2})
        res = {
            "team1_h2h_wins": round(t1_wins / total, 4),
            "team2_h2h_wins": round(t2_wins / total, 4),
            "h2h_matches": total,
        }
    
    _H2H_CACHE[key] = res
    return res


async def _venue_stats(team: str, venue: str, db: AsyncIOMotorDatabase) -> dict[str, float]:
    """Win-rate for *team* at *venue*."""
    global _VENUE_CACHE
    key = (team, venue)
    if key in _VENUE_CACHE:
        return _VENUE_CACHE[key]

    query = {
        "venue": venue,
        "$or": [{"team1": team}, {"team2": team}],
    }
    total = await db.matches.count_documents(query)
    if total == 0:
        res = {"venue_win_rate": 0.5, "venue_matches": 0}
    else:
        wins = await db.matches.count_documents({**query, "winner": team})
        res = {"venue_win_rate": round(wins / total, 4), "venue_matches": total}
    
    _VENUE_CACHE[key] = res
    return res


async def _recent_form(team: str, db: AsyncIOMotorDatabase, n: int = 5) -> float:
    """Win-rate in the last *n* matches (recency bias)."""
    cursor = db.matches.find(
        {"$or": [{"team1": team}, {"team2": team}]},
        sort=[("date", -1), ("_id", -1)],
    ).limit(n)
    matches = await cursor.to_list(length=n)
    if not matches:
        return TEAM_STRENGTH_PRIORS.get(team, 0.50)
    wins = sum(1 for m in matches if m.get("winner") == team)
    return round(wins / len(matches), 4)


async def _toss_impact(team: str, db: AsyncIOMotorDatabase) -> dict[str, float]:
    """How often winning the toss translates to winning the match."""
    global _TOSS_CACHE
    if team in _TOSS_CACHE:
        return _TOSS_CACHE[team]

    toss_won = await db.matches.count_documents({"toss_winner": team})
    if toss_won == 0:
        res = {"toss_win_match_rate": 0.50, "toss_matches": 0}
    else:
        toss_and_match = await db.matches.count_documents({
            "toss_winner": team, "winner": team
        })
        res = {
            "toss_win_match_rate": round(toss_and_match / toss_won, 4),
            "toss_matches": toss_won,
        }
    
    _TOSS_CACHE[team] = res
    return res


async def _batting_bowling_index(team: str, db: AsyncIOMotorDatabase) -> dict[str, float]:
    """
    Approximate batting / bowling strength index.
    Uses average runs scored and conceded from the deliveries collection.
    Falls back to neutral values when data is absent.
    """
    global _BAT_BOWL_CACHE
    if team in _BAT_BOWL_CACHE:
        return _BAT_BOWL_CACHE[team]

    pipeline_bat = [
        {"$match": {"batting_team": team}},
        {"$group": {"_id": None, "avg_runs": {"$avg": {"$add": ["$runs_off_bat", "$extras"]}}, "total_balls": {"$sum": 1}}},
    ]
    pipeline_bowl = [
        {"$match": {"bowling_team": team}},
        {"$group": {"_id": None, "avg_conceded": {"$avg": {"$add": ["$runs_off_bat", "$extras"]}}, "total_balls": {"$sum": 1}}},
    ]
    bat_result = await db.deliveries.aggregate(pipeline_bat).to_list(length=1)
    bowl_result = await db.deliveries.aggregate(pipeline_bowl).to_list(length=1)

    batting_idx = bat_result[0]["avg_runs"] if (bat_result and bat_result[0]["avg_runs"] is not None) else 1.20
    bowling_idx = bowl_result[0]["avg_conceded"] if (bowl_result and bowl_result[0]["avg_conceded"] is not None) else 1.20
    res = {
        "batting_strength_index": round(float(batting_idx), 4),
        "bowling_strength_index": round(float(bowling_idx), 4),
    }
    
    _BAT_BOWL_CACHE[team] = res
    return res


async def _home_away_differential(team: str, venue: str, db: AsyncIOMotorDatabase) -> float:
    """
    Positive value → team performs better at this venue than average.
    """
    overall = await _team_win_rate(team, db)
    venue_stats = await _venue_stats(team, venue, db)
    return round(venue_stats["venue_win_rate"] - overall, 4)


# ─────────────────────────────────────────────────────────────────────────────
# Public API
# ─────────────────────────────────────────────────────────────────────────────

async def build_match_features(
    team1: str,
    team2: str,
    venue: str,
    toss_winner: str,
    toss_decision: str,
    db: AsyncIOMotorDatabase,
) -> dict[str, Any]:
    """
    Build the full feature dictionary for a single match prediction.

    Returns a flat dict whose keys map 1-to-1 to the training column names.
    """
    # ── Parallel-friendly sequential calls (motor is single-threaded) ───────
    t1_wr = await _team_win_rate(team1, db)
    t2_wr = await _team_win_rate(team2, db)

    h2h = await _head_to_head(team1, team2, db)

    t1_venue = await _venue_stats(team1, venue, db)
    t2_venue = await _venue_stats(team2, venue, db)

    t1_form = await _recent_form(team1, db)
    t2_form = await _recent_form(team2, db)

    t1_toss = await _toss_impact(team1, db)
    t2_toss = await _toss_impact(team2, db)

    t1_bat_bowl = await _batting_bowling_index(team1, db)
    t2_bat_bowl = await _batting_bowling_index(team2, db)

    t1_ha = await _home_away_differential(team1, venue, db)
    t2_ha = await _home_away_differential(team2, venue, db)

    features: dict[str, Any] = {
        # Win rates
        "team1_win_rate": t1_wr,
        "team2_win_rate": t2_wr,
        "win_rate_diff": round(t1_wr - t2_wr, 4),

        # Head-to-head
        "team1_h2h_win_rate": h2h["team1_h2h_wins"],
        "team2_h2h_win_rate": h2h["team2_h2h_wins"],
        "h2h_matches": h2h["h2h_matches"],

        # Venue performance
        "team1_venue_win_rate": t1_venue["venue_win_rate"],
        "team2_venue_win_rate": t2_venue["venue_win_rate"],
        "team1_venue_matches": t1_venue["venue_matches"],
        "team2_venue_matches": t2_venue["venue_matches"],

        # Recent form (last 5)
        "team1_recent_form": t1_form,
        "team2_recent_form": t2_form,
        "form_diff": round(t1_form - t2_form, 4),

        # Toss features
        "toss_winner_is_team1": 1.0 if toss_winner == team1 else 0.0,
        "toss_decision_bat": 1.0 if toss_decision.lower() == "bat" else 0.0,
        "team1_toss_match_rate": t1_toss["toss_win_match_rate"],
        "team2_toss_match_rate": t2_toss["toss_win_match_rate"],

        # Batting / bowling strength
        "team1_batting_idx": t1_bat_bowl["batting_strength_index"],
        "team1_bowling_idx": t1_bat_bowl["bowling_strength_index"],
        "team2_batting_idx": t2_bat_bowl["batting_strength_index"],
        "team2_bowling_idx": t2_bat_bowl["bowling_strength_index"],
        "batting_diff": round(t1_bat_bowl["batting_strength_index"] - t2_bat_bowl["batting_strength_index"], 4),
        "bowling_diff": round(t1_bat_bowl["bowling_strength_index"] - t2_bat_bowl["bowling_strength_index"], 4),

        # Home/away differential
        "team1_home_away_diff": t1_ha,
        "team2_home_away_diff": t2_ha,
    }
    return features


async def build_training_dataset(db: AsyncIOMotorDatabase) -> pd.DataFrame:
    """
    Iterate over every match in the database and produce a labeled DataFrame
    with all engineered features plus a binary target column `team1_wins`.

    Returns an empty DataFrame (with expected columns) when no match data exists.
    """
    cursor = db.matches.find({}).sort("date", 1)
    matches = await cursor.to_list(length=None)
    logger.info("Found %d matches in the database", len(matches))

    if not matches:
        logger.warning("No match data available – returning empty DataFrame")
        return pd.DataFrame()

    rows: list[dict[str, Any]] = []
    for match in matches:
        team1 = match.get("team1")
        team2 = match.get("team2")
        venue = match.get("venue", "Unknown")
        toss_winner = match.get("toss_winner", "")
        toss_decision = match.get("toss_decision", "field")
        winner = match.get("winner")

        if not team1 or not team2 or not winner:
            continue  # skip incomplete records

        try:
            features = await build_match_features(
                team1, team2, venue, toss_winner, toss_decision, db
            )
            features["team1_wins"] = 1 if winner == team1 else 0
            features["match_id"] = str(match.get("_id", ""))
            rows.append(features)
        except Exception as exc:
            logger.warning("Skipping match %s: %s", match.get("_id"), exc)

    df = pd.DataFrame(rows)
    logger.info("Built training dataset with %d rows × %d columns", len(df), len(df.columns))
    return df
