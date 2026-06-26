"""
IPL Intelligence Hub - Recommendation Service
Fantasy XI, Captain/VC picks, and Player Similarity.
"""
import numpy as np
from app.database import get_db


async def _build_player_vectors() -> dict:
    """Build player feature vectors from deliveries data"""
    db = get_db()
    # Batting vectors
    bat_pipeline = [
        {"$group": {
            "_id": "$striker",
            "runs": {"$sum": "$runs_off_bat"},
            "balls": {"$sum": 1},
            "fours": {"$sum": {"$cond": [{"$eq": ["$runs_off_bat", 4]}, 1, 0]}},
            "sixes": {"$sum": {"$cond": [{"$eq": ["$runs_off_bat", 6]}, 1, 0]}},
            "matches": {"$addToSet": "$match_id"}
        }},
        {"$match": {"balls": {"$gte": 60}}}
    ]
    batsmen = await db.deliveries.aggregate(bat_pipeline).to_list(500)

    # Bowling vectors
    bowl_pipeline = [
        {"$group": {
            "_id": "$bowler",
            "runs_conceded": {"$sum": {"$add": ["$runs_off_bat", "$extras"]}},
            "balls": {"$sum": 1},
            "wickets": {"$sum": {"$cond": [{"$and": [
                {"$ne": ["$wicket_type", None]},
                {"$not": {"$in": ["$wicket_type", ["run out", "retired hurt"]]}}
            ]}, 1, 0]}}
        }},
        {"$match": {"balls": {"$gte": 60}}}
    ]
    bowlers = await db.deliveries.aggregate(bowl_pipeline).to_list(500)

    players = {}
    for b in batsmen:
        name = b["_id"]
        matches = len(b["matches"])
        sr = (b["runs"] / max(b["balls"], 1)) * 100
        avg = b["runs"] / max(matches, 1)
        players[name] = {
            "runs": b["runs"], "balls": b["balls"], "matches": matches,
            "strike_rate": sr, "average": avg, "fours": b["fours"], "sixes": b["sixes"],
            "wickets": 0, "economy": 0, "bowl_sr": 0
        }

    for b in bowlers:
        name = b["_id"]
        overs = b["balls"] / 6
        eco = b["runs_conceded"] / max(overs, 1)
        bowl_sr = b["balls"] / max(b["wickets"], 1)
        if name in players:
            players[name]["wickets"] = b["wickets"]
            players[name]["economy"] = eco
            players[name]["bowl_sr"] = bowl_sr
        else:
            players[name] = {
                "runs": 0, "balls": 0, "matches": 0, "strike_rate": 0,
                "average": 0, "fours": 0, "sixes": 0,
                "wickets": b["wickets"], "economy": eco, "bowl_sr": bowl_sr
            }

    return players


def _cosine_similarity(v1, v2):
    dot = np.dot(v1, v2)
    norm1 = np.linalg.norm(v1)
    norm2 = np.linalg.norm(v2)
    if norm1 == 0 or norm2 == 0:
        return 0.0
    return float(dot / (norm1 * norm2))


async def get_similar_players(player_name: str, top_n: int = 5) -> dict:
    """Find similar players using cosine similarity"""
    players = await _build_player_vectors()
    if player_name not in players:
        return {"query_player": player_name, "similar_players": [], "error": "Player not found"}

    feature_keys = ["average", "strike_rate", "fours", "sixes", "wickets", "economy"]
    target = np.array([players[player_name].get(k, 0) for k in feature_keys])

    # Normalize
    all_vectors = {name: np.array([p.get(k, 0) for k in feature_keys]) for name, p in players.items()}
    from sklearn.preprocessing import StandardScaler
    names = list(all_vectors.keys())
    matrix = np.array([all_vectors[n] for n in names])
    scaler = StandardScaler()
    normalized = scaler.fit_transform(matrix)
    target_idx = names.index(player_name)
    target_vec = normalized[target_idx]

    similarities = []
    for i, name in enumerate(names):
        if name == player_name:
            continue
        sim = _cosine_similarity(target_vec, normalized[i])
        similarities.append({"name": name, "similarity": round(sim, 4), **players[name]})

    similarities.sort(key=lambda x: x["similarity"], reverse=True)
    return {"query_player": player_name, "similar_players": similarities[:top_n]}


async def get_fantasy_xi(req) -> dict:
    """Recommend Fantasy XI based on player performance"""
    db = get_db()
    players = await _build_player_vectors()

    # Get players who played for these teams
    team_players_pipeline = [
        {"$match": {"batting_team": {"$in": [req.team1, req.team2]}}},
        {"$group": {"_id": {"player": "$striker", "team": "$batting_team"}}},
    ]
    team_players = await db.deliveries.aggregate(team_players_pipeline).to_list(200)

    # Score each player
    scored = []
    for tp in team_players:
        name = tp["_id"]["player"]
        team = tp["_id"]["team"]
        if name not in players:
            continue
        p = players[name]
        # Fantasy score: batting impact + bowling impact
        bat_score = p["average"] * 0.3 + p["strike_rate"] * 0.2 + p["sixes"] * 0.1
        bowl_score = p["wickets"] * 2 + max(0, (8 - p["economy"])) * 5 if p["wickets"] > 0 else 0
        total = bat_score + bowl_score
        scored.append({"name": name, "team": team, "score": round(total, 2),
                       "runs": p["runs"], "wickets": p["wickets"],
                       "strike_rate": round(p["strike_rate"], 2)})

    scored.sort(key=lambda x: x["score"], reverse=True)
    xi = scored[:11]
    captain = xi[0] if xi else {}
    vc = xi[1] if len(xi) > 1 else {}

    return {
        "fantasy_xi": xi,
        "captain": captain,
        "vice_captain": vc,
        "total_points_predicted": round(sum(p["score"] for p in xi), 2),
        "reasoning": f"Selected top 11 players by fantasy score for {req.team1} vs {req.team2} at {req.venue}"
    }


async def get_captain_pick(req) -> dict:
    result = await get_fantasy_xi(req)
    return {"captain": result["captain"], "reasoning": "Highest fantasy score in the XI"}


async def get_vice_captain_pick(req) -> dict:
    result = await get_fantasy_xi(req)
    return {"vice_captain": result["vice_captain"], "reasoning": "Second highest fantasy score"}
