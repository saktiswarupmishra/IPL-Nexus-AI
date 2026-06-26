"""
IPL Intelligence Hub - Analytics Service
Deep analytics on teams, players, venues, toss impact, powerplay, and death overs.
"""
from app.database import get_db
from app.utils.helpers import serialize_docs


async def get_dashboard_stats() -> dict:
    """Get overall IPL dashboard statistics"""
    db = get_db()
    total_matches = await db.matches.count_documents({})
    total_seasons = len(await db.matches.distinct("season"))
    total_venues = len(await db.matches.distinct("venue"))
    total_players = len(await db.deliveries.distinct("striker"))

    # Top run scorer
    top_batsmen_pipeline = [
        {"$group": {"_id": "$striker", "total_runs": {"$sum": "$runs_off_bat"}}},
        {"$sort": {"total_runs": -1}},
        {"$limit": 1}
    ]
    top_batsman = await db.deliveries.aggregate(top_batsmen_pipeline).to_list(1)

    # Top wicket taker
    top_bowler_pipeline = [
        {"$match": {"wicket_type": {"$ne": None, "$nin": ["run out", "retired hurt", "retired out", "obstructing the field"]}}},
        {"$group": {"_id": "$bowler", "total_wickets": {"$sum": 1}}},
        {"$sort": {"total_wickets": -1}},
        {"$limit": 1}
    ]
    top_bowler = await db.deliveries.aggregate(top_bowler_pipeline).to_list(1)

    # Most player of the match
    pom_pipeline = [
        {"$match": {"player_of_match": {"$ne": None}}},
        {"$group": {"_id": "$player_of_match", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": 1}
    ]
    top_pom = await db.matches.aggregate(pom_pipeline).to_list(1)

    # Wins by team
    team_wins_pipeline = [
        {"$match": {"winner": {"$ne": None}}},
        {"$group": {"_id": "$winner", "wins": {"$sum": 1}}},
        {"$sort": {"wins": -1}}
    ]
    team_wins = await db.matches.aggregate(team_wins_pipeline).to_list(20)

    # Season-wise match count
    season_pipeline = [
        {"$group": {"_id": "$season", "matches": {"$sum": 1}}},
        {"$sort": {"_id": 1}}
    ]
    seasons = await db.matches.aggregate(season_pipeline).to_list(30)

    return {
        "total_matches": total_matches,
        "total_seasons": total_seasons,
        "total_venues": total_venues,
        "total_players": total_players,
        "top_run_scorer": top_batsman[0] if top_batsman else None,
        "top_wicket_taker": top_bowler[0] if top_bowler else None,
        "most_pom_awards": top_pom[0] if top_pom else None,
        "team_wins": team_wins,
        "seasons": seasons,
    }


async def get_team_analysis(team_name: str = None) -> list:
    """Get team performance analysis"""
    db = get_db()

    if team_name:
        match_filter = {"$or": [{"team1": team_name}, {"team2": team_name}]}
    else:
        match_filter = {}

    pipeline = [
        {"$match": match_filter} if match_filter else {"$match": {}},
        {"$facet": {
            "by_team": [
                {"$match": {"winner": {"$ne": None}}},
                {"$group": {
                    "_id": "$winner",
                    "wins": {"$sum": 1}
                }},
                {"$sort": {"wins": -1}}
            ],
            "total_by_team": [
                {"$unwind": {"path": "$team1"}},
                {"$group": {
                    "_id": None,
                    "all_teams": {"$addToSet": "$team1"}
                }}
            ]
        }}
    ]

    if team_name:
        # Detailed team analysis
        total = await db.matches.count_documents(
            {"$or": [{"team1": team_name}, {"team2": team_name}]}
        )
        wins = await db.matches.count_documents({"winner": team_name})
        toss_wins = await db.matches.count_documents({"toss_winner": team_name})

        # Season-wise performance
        season_pipeline = [
            {"$match": {"$or": [{"team1": team_name}, {"team2": team_name}]}},
            {"$group": {
                "_id": "$season",
                "matches": {"$sum": 1},
                "wins": {"$sum": {"$cond": [{"$eq": ["$winner", team_name]}, 1, 0]}}
            }},
            {"$sort": {"_id": 1}}
        ]
        seasons = await db.matches.aggregate(season_pipeline).to_list(30)

        # Venue performance
        venue_pipeline = [
            {"$match": {"$or": [{"team1": team_name}, {"team2": team_name}]}},
            {"$group": {
                "_id": "$venue",
                "matches": {"$sum": 1},
                "wins": {"$sum": {"$cond": [{"$eq": ["$winner", team_name]}, 1, 0]}}
            }},
            {"$sort": {"wins": -1}},
            {"$limit": 10}
        ]
        venues = await db.matches.aggregate(venue_pipeline).to_list(10)

        return {
            "team": team_name,
            "matches_played": total,
            "wins": wins,
            "losses": total - wins,
            "win_percentage": round((wins / total * 100), 2) if total > 0 else 0,
            "toss_wins": toss_wins,
            "season_performance": seasons,
            "venue_performance": venues,
        }
    else:
        # All teams summary
        teams_pipeline = [
            {"$match": {"winner": {"$ne": None}}},
            {"$group": {
                "_id": "$winner",
                "wins": {"$sum": 1}
            }},
            {"$sort": {"wins": -1}}
        ]
        all_teams = await db.matches.aggregate(teams_pipeline).to_list(20)

        # Get total matches per team
        result = []
        for team_data in all_teams:
            team = team_data["_id"]
            total = await db.matches.count_documents(
                {"$or": [{"team1": team}, {"team2": team}]}
            )
            result.append({
                "team": team,
                "matches_played": total,
                "wins": team_data["wins"],
                "losses": total - team_data["wins"],
                "win_percentage": round((team_data["wins"] / total * 100), 2) if total > 0 else 0,
            })

        return result


async def get_player_analysis(player_name: str = None) -> dict:
    """Get player performance analysis"""
    db = get_db()

    if player_name:
        # Batting stats
        batting_pipeline = [
            {"$match": {"striker": player_name}},
            {"$group": {
                "_id": "$striker",
                "total_runs": {"$sum": "$runs_off_bat"},
                "balls_faced": {"$sum": 1},
                "fours": {"$sum": {"$cond": [{"$eq": ["$runs_off_bat", 4]}, 1, 0]}},
                "sixes": {"$sum": {"$cond": [{"$eq": ["$runs_off_bat", 6]}, 1, 0]}},
                "matches": {"$addToSet": "$match_id"}
            }}
        ]
        batting = await db.deliveries.aggregate(batting_pipeline).to_list(1)

        # Bowling stats
        bowling_pipeline = [
            {"$match": {"bowler": player_name}},
            {"$group": {
                "_id": "$bowler",
                "runs_conceded": {"$sum": {"$add": ["$runs_off_bat", "$extras"]}},
                "balls_bowled": {"$sum": 1},
                "wickets": {"$sum": {"$cond": [
                    {"$and": [
                        {"$ne": ["$wicket_type", None]},
                        {"$not": {"$in": ["$wicket_type", ["run out", "retired hurt", "retired out"]]}}
                    ]}, 1, 0
                ]}},
                "wides_bowled": {"$sum": "$wides"},
                "noballs_bowled": {"$sum": "$noballs"},
            }}
        ]
        bowling = await db.deliveries.aggregate(bowling_pipeline).to_list(1)

        # Match-wise scores
        innings_pipeline = [
            {"$match": {"striker": player_name}},
            {"$group": {
                "_id": "$match_id",
                "runs": {"$sum": "$runs_off_bat"},
                "balls": {"$sum": 1},
                "fours": {"$sum": {"$cond": [{"$eq": ["$runs_off_bat", 4]}, 1, 0]}},
                "sixes": {"$sum": {"$cond": [{"$eq": ["$runs_off_bat", 6]}, 1, 0]}}
            }},
            {"$sort": {"_id": -1}},
            {"$limit": 20}
        ]
        recent_innings = await db.deliveries.aggregate(innings_pipeline).to_list(20)

        # POM awards
        pom_count = await db.matches.count_documents({"player_of_match": player_name})

        bat_data = batting[0] if batting else {}
        bowl_data = bowling[0] if bowling else {}
        total_runs = bat_data.get("total_runs", 0)
        balls = bat_data.get("balls_faced", 0)
        matches = len(bat_data.get("matches", []))
        wickets = bowl_data.get("wickets", 0)
        balls_bowled = bowl_data.get("balls_bowled", 0)
        runs_conceded = bowl_data.get("runs_conceded", 0)

        # Count 50s and 100s from innings
        fifties = 0
        hundreds = 0
        for inn in recent_innings:
            if inn["runs"] >= 100:
                hundreds += 1
            elif inn["runs"] >= 50:
                fifties += 1

        return {
            "name": player_name,
            "matches": matches,
            "batting": {
                "runs": total_runs,
                "balls_faced": balls,
                "average": round(total_runs / max(matches, 1), 2),
                "strike_rate": round((total_runs / max(balls, 1)) * 100, 2),
                "fours": bat_data.get("fours", 0),
                "sixes": bat_data.get("sixes", 0),
                "fifties": fifties,
                "hundreds": hundreds,
                "highest": max([i["runs"] for i in recent_innings], default=0),
            },
            "bowling": {
                "wickets": wickets,
                "balls_bowled": balls_bowled,
                "runs_conceded": runs_conceded,
                "economy": round((runs_conceded / max(balls_bowled / 6, 1)), 2) if balls_bowled > 0 else 0,
                "average": round(runs_conceded / max(wickets, 1), 2) if wickets > 0 else 0,
                "strike_rate": round(balls_bowled / max(wickets, 1), 2) if wickets > 0 else 0,
            },
            "pom_awards": pom_count,
            "recent_innings": recent_innings,
        }
    else:
        # Top batsmen
        top_batsmen = [
            {"$group": {"_id": "$striker", "total_runs": {"$sum": "$runs_off_bat"}, "balls": {"$sum": 1}}},
            {"$project": {"_id": 1, "total_runs": 1, "strike_rate": {"$multiply": [{"$divide": ["$total_runs", {"$max": ["$balls", 1]}]}, 100]}}},
            {"$sort": {"total_runs": -1}},
            {"$limit": 15}
        ]
        batsmen = await db.deliveries.aggregate(top_batsmen).to_list(15)

        # Top bowlers
        top_bowlers = [
            {"$match": {"wicket_type": {"$ne": None, "$nin": ["run out", "retired hurt", "retired out"]}}},
            {"$group": {"_id": "$bowler", "wickets": {"$sum": 1}}},
            {"$sort": {"wickets": -1}},
            {"$limit": 15}
        ]
        bowlers = await db.deliveries.aggregate(top_bowlers).to_list(15)

        return {
            "top_batsmen": batsmen,
            "top_bowlers": bowlers,
        }


async def get_venue_analysis(venue_name: str = None) -> dict:
    """Get venue analysis"""
    db = get_db()

    if venue_name:
        matches = await db.matches.find({"venue": venue_name}).to_list(500)
        total = len(matches)
        bat_first_wins = sum(1 for m in matches if m.get("toss_decision") == "bat" and m.get("toss_winner") == m.get("winner"))
        field_first_wins = sum(1 for m in matches if m.get("toss_decision") == "field" and m.get("toss_winner") == m.get("winner"))

        # Avg scores at venue
        score_pipeline = [
            {"$match": {"match_id": {"$in": [m["match_id"] for m in matches]}}},
            {"$group": {
                "_id": {"match_id": "$match_id", "inning": "$inning"},
                "total": {"$sum": {"$add": ["$runs_off_bat", "$extras"]}}
            }},
            {"$group": {
                "_id": "$_id.inning",
                "avg_score": {"$avg": "$total"},
                "highest": {"$max": "$total"},
                "lowest": {"$min": "$total"}
            }}
        ]
        scores = await db.deliveries.aggregate(score_pipeline).to_list(4)
        inn1 = next((s for s in scores if s["_id"] == 1), {})
        inn2 = next((s for s in scores if s["_id"] == 2), {})

        return {
            "venue": venue_name,
            "city": matches[0].get("city") if matches else None,
            "matches_played": total,
            "avg_first_innings_score": round(inn1.get("avg_score", 0), 1),
            "avg_second_innings_score": round(inn2.get("avg_score", 0), 1),
            "highest_score": inn1.get("highest", 0),
            "lowest_score": inn1.get("lowest", 0),
            "bat_first_wins": bat_first_wins,
            "field_first_wins": field_first_wins,
        }
    else:
        pipeline = [
            {"$group": {
                "_id": {"venue": "$venue", "city": "$city"},
                "matches": {"$sum": 1},
            }},
            {"$sort": {"matches": -1}},
            {"$limit": 20}
        ]
        venues = await db.matches.aggregate(pipeline).to_list(20)
        return {"venues": [{"venue": v["_id"]["venue"], "city": v["_id"].get("city"), "matches": v["matches"]} for v in venues]}


async def get_toss_impact() -> dict:
    """Analyze toss impact on match outcomes"""
    db = get_db()

    total = await db.matches.count_documents({"winner": {"$ne": None}})
    toss_winner_won = await db.matches.count_documents({
        "$expr": {"$eq": ["$toss_winner", "$winner"]}
    })

    # By decision
    bat_first = await db.matches.count_documents({"toss_decision": "bat"})
    bat_first_won = await db.matches.count_documents({
        "toss_decision": "bat",
        "$expr": {"$eq": ["$toss_winner", "$winner"]}
    })
    field_first = await db.matches.count_documents({"toss_decision": "field"})
    field_first_won = await db.matches.count_documents({
        "toss_decision": "field",
        "$expr": {"$eq": ["$toss_winner", "$winner"]}
    })

    # By season
    season_pipeline = [
        {"$match": {"winner": {"$ne": None}}},
        {"$group": {
            "_id": "$season",
            "total": {"$sum": 1},
            "toss_winner_won": {"$sum": {"$cond": [{"$eq": ["$toss_winner", "$winner"]}, 1, 0]}}
        }},
        {"$sort": {"_id": 1}}
    ]
    by_season = await db.matches.aggregate(season_pipeline).to_list(30)

    # By venue
    venue_pipeline = [
        {"$match": {"winner": {"$ne": None}}},
        {"$group": {
            "_id": "$venue",
            "total": {"$sum": 1},
            "toss_winner_won": {"$sum": {"$cond": [{"$eq": ["$toss_winner", "$winner"]}, 1, 0]}}
        }},
        {"$project": {
            "_id": 1, "total": 1, "toss_winner_won": 1,
            "toss_win_pct": {"$multiply": [{"$divide": ["$toss_winner_won", {"$max": ["$total", 1]}]}, 100]}
        }},
        {"$sort": {"toss_win_pct": -1}},
        {"$limit": 15}
    ]
    by_venue = await db.matches.aggregate(venue_pipeline).to_list(15)

    return {
        "overall": {
            "total_matches": total,
            "toss_winner_match_wins": toss_winner_won,
            "toss_win_percentage": round((toss_winner_won / max(total, 1)) * 100, 2),
        },
        "by_decision": {
            "bat_first": {"total": bat_first, "wins": bat_first_won, "win_pct": round((bat_first_won / max(bat_first, 1)) * 100, 2)},
            "field_first": {"total": field_first, "wins": field_first_won, "win_pct": round((field_first_won / max(field_first, 1)) * 100, 2)},
        },
        "by_season": by_season,
        "by_venue": by_venue,
    }


async def get_powerplay_analysis(team_name: str = None) -> dict:
    """Analyze powerplay performance (overs 0-5)"""
    db = get_db()

    match_filter = {}
    if team_name:
        match_filter = {"batting_team": team_name}

    pipeline = [
        {"$match": {**match_filter, "over": {"$lt": 6}}},
        {"$group": {
            "_id": "$batting_team",
            "total_runs": {"$sum": {"$add": ["$runs_off_bat", "$extras"]}},
            "total_balls": {"$sum": 1},
            "total_wickets": {"$sum": {"$cond": [{"$ne": ["$wicket_type", None]}, 1, 0]}},
            "fours": {"$sum": {"$cond": [{"$eq": ["$runs_off_bat", 4]}, 1, 0]}},
            "sixes": {"$sum": {"$cond": [{"$eq": ["$runs_off_bat", 6]}, 1, 0]}},
            "innings": {"$addToSet": {"match_id": "$match_id", "inning": "$inning"}},
        }},
        {"$project": {
            "_id": 1,
            "total_runs": 1, "total_balls": 1, "total_wickets": 1, "fours": 1, "sixes": 1,
            "innings_count": {"$size": "$innings"},
            "avg_pp_score": {"$divide": ["$total_runs", {"$max": [{"$size": "$innings"}, 1]}]},
            "run_rate": {"$multiply": [{"$divide": ["$total_runs", {"$max": ["$total_balls", 1]}]}, 6]},
        }},
        {"$sort": {"avg_pp_score": -1}},
        {"$limit": 15}
    ]
    teams = await db.deliveries.aggregate(pipeline).to_list(15)

    # Top powerplay batsmen
    batsman_pipeline = [
        {"$match": {**match_filter, "over": {"$lt": 6}}},
        {"$group": {
            "_id": "$striker",
            "runs": {"$sum": "$runs_off_bat"},
            "balls": {"$sum": 1},
            "fours": {"$sum": {"$cond": [{"$eq": ["$runs_off_bat", 4]}, 1, 0]}},
            "sixes": {"$sum": {"$cond": [{"$eq": ["$runs_off_bat", 6]}, 1, 0]}},
        }},
        {"$project": {
            "_id": 1, "runs": 1, "balls": 1, "fours": 1, "sixes": 1,
            "strike_rate": {"$multiply": [{"$divide": ["$runs", {"$max": ["$balls", 1]}]}, 100]}
        }},
        {"$sort": {"runs": -1}},
        {"$limit": 15}
    ]
    batsmen = await db.deliveries.aggregate(batsman_pipeline).to_list(15)

    # Top powerplay bowlers
    bowler_pipeline = [
        {"$match": {"over": {"$lt": 6}, "wicket_type": {"$ne": None, "$nin": ["run out", "retired hurt"]}}},
        {"$group": {"_id": "$bowler", "wickets": {"$sum": 1}}},
        {"$sort": {"wickets": -1}},
        {"$limit": 10}
    ]
    bowlers = await db.deliveries.aggregate(bowler_pipeline).to_list(10)

    return {"teams": teams, "top_batsmen": batsmen, "top_bowlers": bowlers}


async def get_death_overs_analysis(team_name: str = None) -> dict:
    """Analyze death overs performance (overs 16-19)"""
    db = get_db()

    match_filter = {}
    if team_name:
        match_filter = {"batting_team": team_name}

    pipeline = [
        {"$match": {**match_filter, "over": {"$gte": 16}}},
        {"$group": {
            "_id": "$batting_team",
            "total_runs": {"$sum": {"$add": ["$runs_off_bat", "$extras"]}},
            "total_balls": {"$sum": 1},
            "total_wickets": {"$sum": {"$cond": [{"$ne": ["$wicket_type", None]}, 1, 0]}},
            "sixes": {"$sum": {"$cond": [{"$eq": ["$runs_off_bat", 6]}, 1, 0]}},
            "fours": {"$sum": {"$cond": [{"$eq": ["$runs_off_bat", 4]}, 1, 0]}},
            "innings": {"$addToSet": {"match_id": "$match_id", "inning": "$inning"}},
        }},
        {"$project": {
            "_id": 1,
            "total_runs": 1, "total_balls": 1, "total_wickets": 1, "sixes": 1, "fours": 1,
            "innings_count": {"$size": "$innings"},
            "avg_death_score": {"$divide": ["$total_runs", {"$max": [{"$size": "$innings"}, 1]}]},
            "run_rate": {"$multiply": [{"$divide": ["$total_runs", {"$max": ["$total_balls", 1]}]}, 6]},
        }},
        {"$sort": {"avg_death_score": -1}},
        {"$limit": 15}
    ]
    teams = await db.deliveries.aggregate(pipeline).to_list(15)

    # Best death over batsmen
    batsman_pipeline = [
        {"$match": {**match_filter, "over": {"$gte": 16}}},
        {"$group": {
            "_id": "$striker",
            "runs": {"$sum": "$runs_off_bat"},
            "balls": {"$sum": 1},
            "sixes": {"$sum": {"$cond": [{"$eq": ["$runs_off_bat", 6]}, 1, 0]}},
        }},
        {"$project": {
            "_id": 1, "runs": 1, "balls": 1, "sixes": 1,
            "strike_rate": {"$multiply": [{"$divide": ["$runs", {"$max": ["$balls", 1]}]}, 100]}
        }},
        {"$sort": {"runs": -1}},
        {"$limit": 15}
    ]
    batsmen = await db.deliveries.aggregate(batsman_pipeline).to_list(15)

    # Best death over bowlers (most wickets)
    bowler_pipeline = [
        {"$match": {"over": {"$gte": 16}, "wicket_type": {"$ne": None, "$nin": ["run out", "retired hurt"]}}},
        {"$group": {"_id": "$bowler", "wickets": {"$sum": 1}}},
        {"$sort": {"wickets": -1}},
        {"$limit": 10}
    ]
    bowlers = await db.deliveries.aggregate(bowler_pipeline).to_list(10)

    return {"teams": teams, "top_batsmen": batsmen, "top_bowlers": bowlers}


async def get_head_to_head(team1: str, team2: str) -> dict:
    """Head-to-head comparison between two teams"""
    db = get_db()

    matches = await db.matches.find({
        "$or": [
            {"team1": team1, "team2": team2},
            {"team1": team2, "team2": team1}
        ]
    }).to_list(200)

    total = len(matches)
    team1_wins = sum(1 for m in matches if m.get("winner") == team1)
    team2_wins = sum(1 for m in matches if m.get("winner") == team2)
    no_result = total - team1_wins - team2_wins

    season_breakdown = {}
    for m in matches:
        season = m.get("season")
        if season not in season_breakdown:
            season_breakdown[season] = {"team1_wins": 0, "team2_wins": 0, "total": 0}
        season_breakdown[season]["total"] += 1
        if m.get("winner") == team1:
            season_breakdown[season]["team1_wins"] += 1
        elif m.get("winner") == team2:
            season_breakdown[season]["team2_wins"] += 1

    return {
        "team1": team1,
        "team2": team2,
        "total_matches": total,
        "team1_wins": team1_wins,
        "team2_wins": team2_wins,
        "no_result": no_result,
        "by_season": [{"season": k, **v} for k, v in sorted(season_breakdown.items())],
    }
