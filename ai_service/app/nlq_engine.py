"""
Natural Language Query (NLQ) Engine — IPL Intelligence Hub.

Converts natural-language questions about IPL into MongoDB aggregation
pipelines, executes them, and returns structured results.
"""

from __future__ import annotations

import re
import logging
from typing import Any

from motor.motor_asyncio import AsyncIOMotorDatabase

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Query pattern registry
# ---------------------------------------------------------------------------

_PATTERNS: list[tuple[re.Pattern, Any]] = []


def _pattern(regex: str, flags: int = re.IGNORECASE):
    """Decorator to register a NLQ pattern handler."""
    compiled = re.compile(regex, flags)

    def decorator(func):
        _PATTERNS.append((compiled, func))
        return func
    return decorator


# ---------------------------------------------------------------------------
# Pattern handlers — each returns (description, pipeline, collection)
# ---------------------------------------------------------------------------

@_pattern(r"how\s+many\s+matches?\s+(?:has|did|have)\s+(.+?)\s+(?:won|win)")
async def _matches_won(match: re.Match, db: AsyncIOMotorDatabase) -> dict:
    team = match.group(1).strip()
    count = await db["matches"].count_documents(
        {"winner": {"$regex": f"^{re.escape(team)}$", "$options": "i"}}
    )
    return {
        "query_type": "count",
        "description": f"Number of matches won by {team}",
        "result": count,
        "team": team,
    }


@_pattern(r"(?:top|best|highest)\s+(?:(\d+)\s+)?(?:run\s*)?scorers?")
async def _top_scorers(match: re.Match, db: AsyncIOMotorDatabase) -> dict:
    n = int(match.group(1) or 10)
    pipeline = [
        {"$group": {"_id": "$batter", "total_runs": {"$sum": "$batsman_runs"}}},
        {"$sort": {"total_runs": -1}},
        {"$limit": n},
    ]
    results = await db["deliveries"].aggregate(pipeline).to_list(length=n)
    return {
        "query_type": "aggregation",
        "description": f"Top {n} run scorers in IPL",
        "result": [{"player": r["_id"], "runs": r["total_runs"]} for r in results],
    }


@_pattern(r"(?:top|best|highest)\s+(?:(\d+)\s+)?wicket\s*takers?")
async def _top_wicket_takers(match: re.Match, db: AsyncIOMotorDatabase) -> dict:
    n = int(match.group(1) or 10)
    pipeline = [
        {"$match": {"is_wicket": True, "dismissal_kind": {"$nin": ["run out", "retired hurt", "retired out"]}}},
        {"$group": {"_id": "$bowler", "total_wickets": {"$sum": 1}}},
        {"$sort": {"total_wickets": -1}},
        {"$limit": n},
    ]
    results = await db["deliveries"].aggregate(pipeline).to_list(length=n)
    return {
        "query_type": "aggregation",
        "description": f"Top {n} wicket takers in IPL",
        "result": [{"player": r["_id"], "wickets": r["total_wickets"]} for r in results],
    }


@_pattern(r"(?:which|what)\s+team\s+(?:has\s+)?(?:best|highest|top)\s+win\s*(?:rate|percentage|%|ratio)")
async def _best_win_rate(_match: re.Match, db: AsyncIOMotorDatabase) -> dict:
    pipeline = [
        {"$facet": {
            "played": [
                {"$project": {"teams": ["$team1", "$team2"]}},
                {"$unwind": "$teams"},
                {"$group": {"_id": "$teams", "played": {"$sum": 1}}},
            ],
            "won": [
                {"$match": {"winner": {"$ne": None}}},
                {"$group": {"_id": "$winner", "wins": {"$sum": 1}}},
            ],
        }},
        {"$project": {
            "stats": {
                "$map": {
                    "input": "$played",
                    "as": "p",
                    "in": {
                        "team": "$$p._id",
                        "played": "$$p.played",
                        "wins": {
                            "$let": {
                                "vars": {
                                    "w": {
                                        "$arrayElemAt": [
                                            {"$filter": {"input": "$won", "as": "wn", "cond": {"$eq": ["$$wn._id", "$$p._id"]}}},
                                            0,
                                        ]
                                    }
                                },
                                "in": {"$ifNull": ["$$w.wins", 0]},
                            }
                        },
                    },
                }
            }
        }},
        {"$unwind": "$stats"},
        {"$replaceRoot": {"newRoot": "$stats"}},
        {"$match": {"played": {"$gte": 20}}},
        {"$addFields": {"win_rate": {"$round": [{"$multiply": [{"$divide": ["$wins", "$played"]}, 100]}, 1]}}},
        {"$sort": {"win_rate": -1}},
        {"$limit": 10},
    ]
    results = await db["matches"].aggregate(pipeline).to_list(length=10)
    return {
        "query_type": "aggregation",
        "description": "Teams ranked by win rate (min 20 matches)",
        "result": [
            {"team": r["team"], "win_rate": r["win_rate"], "wins": r["wins"], "played": r["played"]}
            for r in results
        ],
    }


@_pattern(r"(?:most|highest)\s+(?:sixes|6s)")
async def _most_sixes(_match: re.Match, db: AsyncIOMotorDatabase) -> dict:
    pipeline = [
        {"$match": {"batsman_runs": 6}},
        {"$group": {"_id": "$batter", "sixes": {"$sum": 1}}},
        {"$sort": {"sixes": -1}},
        {"$limit": 10},
    ]
    results = await db["deliveries"].aggregate(pipeline).to_list(length=10)
    return {
        "query_type": "aggregation",
        "description": "Players with most sixes in IPL",
        "result": [{"player": r["_id"], "sixes": r["sixes"]} for r in results],
    }


@_pattern(r"(?:most|highest)\s+(?:fours|4s|boundaries)")
async def _most_fours(_match: re.Match, db: AsyncIOMotorDatabase) -> dict:
    pipeline = [
        {"$match": {"batsman_runs": 4}},
        {"$group": {"_id": "$batter", "fours": {"$sum": 1}}},
        {"$sort": {"fours": -1}},
        {"$limit": 10},
    ]
    results = await db["deliveries"].aggregate(pipeline).to_list(length=10)
    return {
        "query_type": "aggregation",
        "description": "Players with most fours in IPL",
        "result": [{"player": r["_id"], "fours": r["fours"]} for r in results],
    }


@_pattern(r"(?:total|how\s+many)\s+matches?\s+(?:played|in\s+ipl|overall)")
async def _total_matches(_match: re.Match, db: AsyncIOMotorDatabase) -> dict:
    count = await db["matches"].count_documents({})
    return {
        "query_type": "count",
        "description": "Total IPL matches in the database",
        "result": count,
    }


@_pattern(r"(?:average|mean)\s+(?:first\s+innings?\s+)?score")
async def _avg_score(_match: re.Match, db: AsyncIOMotorDatabase) -> dict:
    pipeline = [
        {"$match": {"inning": 1}},
        {"$group": {"_id": "$match_id", "innings_total": {"$sum": "$total_runs"}}},
        {"$group": {"_id": None, "avg_score": {"$avg": "$innings_total"}}},
    ]
    results = await db["deliveries"].aggregate(pipeline).to_list(length=1)
    avg = round(results[0]["avg_score"], 1) if results else 0
    return {
        "query_type": "aggregation",
        "description": "Average first innings score in IPL",
        "result": avg,
    }


@_pattern(r"matches?\s+(?:in|at)\s+(?:season|year)\s+(\d{4})")
async def _matches_in_season(match: re.Match, db: AsyncIOMotorDatabase) -> dict:
    year = int(match.group(1))
    count = await db["matches"].count_documents({"season": year})
    return {
        "query_type": "count",
        "description": f"Matches played in IPL {year}",
        "result": count,
        "season": year,
    }


@_pattern(r"(?:orange\s+cap|most\s+runs?)\s+(?:in\s+)?(\d{4})")
async def _orange_cap(match: re.Match, db: AsyncIOMotorDatabase) -> dict:
    year = int(match.group(1))
    pipeline = [
        {"$lookup": {"from": "matches", "localField": "match_id", "foreignField": "id", "as": "match_info"}},
        {"$unwind": "$match_info"},
        {"$match": {"match_info.season": year}},
        {"$group": {"_id": "$batter", "total_runs": {"$sum": "$batsman_runs"}}},
        {"$sort": {"total_runs": -1}},
        {"$limit": 1},
    ]
    results = await db["deliveries"].aggregate(pipeline).to_list(length=1)
    if results:
        return {
            "query_type": "aggregation",
            "description": f"Orange Cap holder (most runs) in IPL {year}",
            "result": {"player": results[0]["_id"], "runs": results[0]["total_runs"]},
        }
    return {
        "query_type": "aggregation",
        "description": f"Orange Cap holder in IPL {year}",
        "result": None,
        "message": f"No data found for season {year}.",
    }


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

async def process_nlq(query: str, db: AsyncIOMotorDatabase) -> dict:
    """
    Process a natural language query and return structured results.

    Returns a dict with keys: query_type, description, result, and optionally
    the original_query and an error message.
    """
    if not query or not query.strip():
        return {
            "query_type": "error",
            "description": "Empty query",
            "result": None,
            "error": "Please provide a question.",
        }

    for pattern, handler in _PATTERNS:
        m = pattern.search(query)
        if m:
            try:
                result = await handler(m, db)
                result["original_query"] = query
                return result
            except Exception as exc:
                logger.error("NLQ handler error for query '%s': %s", query, exc)
                return {
                    "query_type": "error",
                    "description": "Query execution failed",
                    "result": None,
                    "error": str(exc),
                    "original_query": query,
                }

    return {
        "query_type": "unsupported",
        "description": "Could not parse the query",
        "result": None,
        "original_query": query,
        "suggestions": [
            "Top 10 run scorers",
            "How many matches has CSK won?",
            "Which team has the best win rate?",
            "Most sixes",
            "Average first innings score",
            "Orange cap 2023",
        ],
    }
