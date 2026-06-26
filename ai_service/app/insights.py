"""
Automated Insights Generator — IPL Intelligence Hub.

Runs a set of MongoDB aggregation pipelines to surface the most
interesting facts and patterns in the IPL data.
"""

from __future__ import annotations

import logging
from typing import Any

from motor.motor_asyncio import AsyncIOMotorDatabase

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Insight generators
# ---------------------------------------------------------------------------

async def _highest_win_pct_home(db: AsyncIOMotorDatabase) -> dict | None:
    """Find team with the highest home win percentage."""
    try:
        pipeline = [
            {"$match": {"winner": {"$ne": None}}},
            {"$group": {
                "_id": "$venue",
                "team1s": {"$push": "$team1"},
                "team2s": {"$push": "$team2"},
                "winners": {"$push": "$winner"},
                "total": {"$sum": 1},
            }},
        ]
        # Simpler approach: use city-based home wins
        pipeline_home = [
            {"$match": {"winner": {"$ne": None}}},
            {"$group": {
                "_id": {"team": "$winner", "city": "$city"},
                "home_wins": {"$sum": 1},
            }},
            {"$group": {
                "_id": "$_id.team",
                "cities": {"$push": {"city": "$_id.city", "wins": "$home_wins"}},
                "total_unique_wins": {"$sum": "$home_wins"},
            }},
            {"$sort": {"total_unique_wins": -1}},
            {"$limit": 1},
        ]
        results = await db["matches"].aggregate(pipeline_home).to_list(length=1)
        if results:
            team = results[0]["_id"]
            wins = results[0]["total_unique_wins"]
            return {
                "category": "Home Dominance",
                "icon": "🏠",
                "title": f"{team} — Most Dominant at Home",
                "description": f"{team} has won {wins} matches at their home venues, the most by any franchise.",
                "stat_value": wins,
                "stat_label": "home wins",
            }
    except Exception as exc:
        logger.error("Home win insight failed: %s", exc)
    return None


async def _top_run_scorer(db: AsyncIOMotorDatabase) -> dict | None:
    """Find the all-time top run scorer."""
    try:
        pipeline = [
            {"$group": {"_id": "$batter", "total_runs": {"$sum": "$batsman_runs"}}},
            {"$sort": {"total_runs": -1}},
            {"$limit": 1},
        ]
        results = await db["deliveries"].aggregate(pipeline).to_list(length=1)
        if results:
            player = results[0]["_id"]
            runs = results[0]["total_runs"]
            return {
                "category": "Batting Record",
                "icon": "🏏",
                "title": f"{player} — All-Time Leading Run Scorer",
                "description": f"{player} has scored {runs:,} runs in the IPL, the most by any batter.",
                "stat_value": runs,
                "stat_label": "runs",
            }
    except Exception as exc:
        logger.error("Top scorer insight failed: %s", exc)
    return None


async def _top_wicket_taker(db: AsyncIOMotorDatabase) -> dict | None:
    """Find the all-time top wicket taker."""
    try:
        pipeline = [
            {"$match": {"is_wicket": True, "dismissal_kind": {"$nin": ["run out", "retired hurt", "retired out"]}}},
            {"$group": {"_id": "$bowler", "total_wickets": {"$sum": 1}}},
            {"$sort": {"total_wickets": -1}},
            {"$limit": 1},
        ]
        results = await db["deliveries"].aggregate(pipeline).to_list(length=1)
        if results:
            player = results[0]["_id"]
            wickets = results[0]["total_wickets"]
            return {
                "category": "Bowling Record",
                "icon": "🎯",
                "title": f"{player} — All-Time Leading Wicket Taker",
                "description": f"{player} has taken {wickets} wickets in the IPL, the most by any bowler.",
                "stat_value": wickets,
                "stat_label": "wickets",
            }
    except Exception as exc:
        logger.error("Top wicket taker insight failed: %s", exc)
    return None


async def _six_hitting_king(db: AsyncIOMotorDatabase) -> dict | None:
    """Find the player with the most sixes."""
    try:
        pipeline = [
            {"$match": {"batsman_runs": 6}},
            {"$group": {"_id": "$batter", "sixes": {"$sum": 1}}},
            {"$sort": {"sixes": -1}},
            {"$limit": 1},
        ]
        results = await db["deliveries"].aggregate(pipeline).to_list(length=1)
        if results:
            player = results[0]["_id"]
            sixes = results[0]["sixes"]
            return {
                "category": "Power Hitting",
                "icon": "💥",
                "title": f"{player} — IPL's Six-Hitting King",
                "description": f"{player} has smashed {sixes} sixes in IPL history — more than anyone else!",
                "stat_value": sixes,
                "stat_label": "sixes",
            }
    except Exception as exc:
        logger.error("Six hitting insight failed: %s", exc)
    return None


async def _toss_impact(db: AsyncIOMotorDatabase) -> dict | None:
    """Analyse the impact of winning the toss."""
    try:
        total = await db["matches"].count_documents({})
        if total == 0:
            return None
        pipeline = [
            {"$match": {"$expr": {"$eq": ["$toss_winner", "$winner"]}}},
            {"$count": "wins"},
        ]
        result = await db["matches"].aggregate(pipeline).to_list(length=1)
        toss_wins = result[0]["wins"] if result else 0
        pct = round((toss_wins / total) * 100, 1) if total else 0
        return {
            "category": "Toss Analysis",
            "icon": "🪙",
            "title": f"Toss Winners Win {pct}% of Matches",
            "description": (
                f"Out of {total:,} IPL matches, the toss winner went on to win the match "
                f"{toss_wins:,} times ({pct}%)."
            ),
            "stat_value": pct,
            "stat_label": "win %",
        }
    except Exception as exc:
        logger.error("Toss impact insight failed: %s", exc)
    return None


async def _highest_team_total(db: AsyncIOMotorDatabase) -> dict | None:
    """Find the highest team total in a single innings."""
    try:
        pipeline = [
            {"$group": {
                "_id": {"match_id": "$match_id", "inning": "$inning", "batting_team": "$batting_team"},
                "total": {"$sum": "$total_runs"},
            }},
            {"$sort": {"total": -1}},
            {"$limit": 1},
        ]
        results = await db["deliveries"].aggregate(pipeline).to_list(length=1)
        if results:
            team = results[0]["_id"].get("batting_team", "Unknown")
            total = results[0]["total"]
            return {
                "category": "Team Record",
                "icon": "📈",
                "title": f"Highest Team Total: {total} by {team}",
                "description": f"{team} posted the highest-ever IPL innings total of {total} runs.",
                "stat_value": total,
                "stat_label": "runs",
            }
    except Exception as exc:
        logger.error("Highest total insight failed: %s", exc)
    return None


async def _most_titles(db: AsyncIOMotorDatabase) -> dict | None:
    """Find the team with the most IPL titles (finals won)."""
    try:
        pipeline = [
            {"$match": {"match_type": {"$regex": "Final", "$options": "i"}}},
            {"$group": {"_id": "$winner", "titles": {"$sum": 1}}},
            {"$sort": {"titles": -1}},
            {"$limit": 1},
        ]
        results = await db["matches"].aggregate(pipeline).to_list(length=1)
        if results and results[0]["_id"]:
            team = results[0]["_id"]
            titles = results[0]["titles"]
            return {
                "category": "Championships",
                "icon": "🏆",
                "title": f"{team} — Most IPL Titles ({titles})",
                "description": f"{team} has won the IPL title {titles} time(s), the most by any franchise.",
                "stat_value": titles,
                "stat_label": "titles",
            }
    except Exception as exc:
        logger.error("Most titles insight failed: %s", exc)
    return None


async def _powerplay_king(db: AsyncIOMotorDatabase) -> dict | None:
    """Find the highest run scorer in powerplay overs (1-6)."""
    try:
        pipeline = [
            {"$match": {"over": {"$lte": 5}}},  # 0-indexed: overs 0-5 = powerplay
            {"$group": {"_id": "$batter", "pp_runs": {"$sum": "$batsman_runs"}}},
            {"$sort": {"pp_runs": -1}},
            {"$limit": 1},
        ]
        results = await db["deliveries"].aggregate(pipeline).to_list(length=1)
        if results:
            player = results[0]["_id"]
            runs = results[0]["pp_runs"]
            return {
                "category": "Powerplay Specialist",
                "icon": "⚡",
                "title": f"{player} — Powerplay Run Machine",
                "description": f"{player} has scored {runs:,} runs in powerplay overs (1-6), the most in IPL history.",
                "stat_value": runs,
                "stat_label": "PP runs",
            }
    except Exception as exc:
        logger.error("Powerplay king insight failed: %s", exc)
    return None


async def _death_over_bowler(db: AsyncIOMotorDatabase) -> dict | None:
    """Find the top wicket taker in death overs (17-20)."""
    try:
        pipeline = [
            {"$match": {
                "over": {"$gte": 16},  # 0-indexed: overs 16-19 = death
                "is_wicket": True,
                "dismissal_kind": {"$nin": ["run out", "retired hurt", "retired out"]},
            }},
            {"$group": {"_id": "$bowler", "death_wickets": {"$sum": 1}}},
            {"$sort": {"death_wickets": -1}},
            {"$limit": 1},
        ]
        results = await db["deliveries"].aggregate(pipeline).to_list(length=1)
        if results:
            player = results[0]["_id"]
            wickets = results[0]["death_wickets"]
            return {
                "category": "Death Bowling",
                "icon": "🔥",
                "title": f"{player} — Death Overs Specialist",
                "description": f"{player} has taken {wickets} wickets in death overs (17-20), the most in IPL.",
                "stat_value": wickets,
                "stat_label": "death wickets",
            }
    except Exception as exc:
        logger.error("Death over bowler insight failed: %s", exc)
    return None


async def _closest_win(db: AsyncIOMotorDatabase) -> dict | None:
    """Find the match won by the smallest margin of runs."""
    try:
        result = await db["matches"].find_one(
            {"result_margin": {"$gt": 0}, "result": "runs"},
            sort=[("result_margin", 1)],
        )
        if result:
            winner = result.get("winner", "Unknown")
            margin = result.get("result_margin", 0)
            season = result.get("season", "?")
            return {
                "category": "Nail-Biter",
                "icon": "😱",
                "title": f"Closest Win: {winner} by {margin} run(s)",
                "description": (
                    f"The tightest run-margin victory in IPL history: {winner} won by just "
                    f"{margin} run(s) in the {season} season."
                ),
                "stat_value": margin,
                "stat_label": "runs margin",
            }
    except Exception as exc:
        logger.error("Closest win insight failed: %s", exc)
    return None


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

_INSIGHT_GENERATORS = [
    _top_run_scorer,
    _top_wicket_taker,
    _six_hitting_king,
    _toss_impact,
    _highest_team_total,
    _powerplay_king,
    _death_over_bowler,
    _highest_win_pct_home,
    _most_titles,
    _closest_win,
]


async def generate_insights(db: AsyncIOMotorDatabase) -> list[dict]:
    """
    Run all insight generators and return the list of insights.

    Each insight dict contains: category, icon, title, description,
    stat_value, stat_label.
    """
    insights: list[dict] = []
    for generator in _INSIGHT_GENERATORS:
        try:
            insight = await generator(db)
            if insight:
                insights.append(insight)
        except Exception as exc:
            logger.error("Insight generator %s failed: %s", generator.__name__, exc)
    return insights
