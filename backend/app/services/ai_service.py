import httpx
import logging
from datetime import datetime
from app.database import get_db
from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


async def _get_context_data(query: str) -> str:
    """Get relevant data context for AI responses"""
    db = get_db()
    context_parts = []

    # Get basic stats
    total_matches = await db.matches.count_documents({})
    seasons = await db.matches.distinct("season")
    context_parts.append(f"IPL Database: {total_matches} matches across {len(seasons)} seasons ({min(seasons) if seasons else 'N/A'}-{max(seasons) if seasons else 'N/A'})")

    # Top performers
    top_bat = await db.deliveries.aggregate([
        {"$group": {"_id": "$striker", "runs": {"$sum": "$runs_off_bat"}}},
        {"$sort": {"runs": -1}}, {"$limit": 5}
    ]).to_list(5)
    if top_bat:
        context_parts.append("Top run scorers: " + ", ".join(f"{b['_id']} ({b['runs']})" for b in top_bat))

    top_bowl = await db.deliveries.aggregate([
        {"$match": {"wicket_type": {"$ne": None, "$nin": ["run out", "retired hurt"]}}},
        {"$group": {"_id": "$bowler", "wickets": {"$sum": 1}}},
        {"$sort": {"wickets": -1}}, {"$limit": 5}
    ]).to_list(5)
    if top_bowl:
        context_parts.append("Top wicket takers: " + ", ".join(f"{b['_id']} ({b['wickets']})" for b in top_bowl))

    team_wins = await db.matches.aggregate([
        {"$match": {"winner": {"$ne": None}}},
        {"$group": {"_id": "$winner", "wins": {"$sum": 1}}},
        {"$sort": {"wins": -1}}, {"$limit": 10}
    ]).to_list(10)
    if team_wins:
        context_parts.append("Team wins: " + ", ".join(f"{t['_id']} ({t['wins']})" for t in team_wins))

    return "\n".join(context_parts)


async def chat_with_ai(message: str, session_id: str = None) -> dict:
    """Chat with AI cricket assistant using AI service, fallback to rule-based/Gemini local."""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            res = await client.post(
                f"{settings.AI_SERVICE_URL}/ai/chat",
                json={"message": message, "session_id": session_id}
            )
            if res.status_code == 200:
                return res.json()
    except Exception as e:
        logger.warning("AI Service chat call failed (falling back to local): %s", e)

    settings_local = get_settings()
    context = await _get_context_data(message)

    if settings_local.GEMINI_API_KEY:
        try:
            import google.generativeai as genai
            genai.configure(api_key=settings_local.GEMINI_API_KEY)
            model = genai.GenerativeModel("gemini-1.5-flash")
            prompt = f"""You are an IPL Cricket Expert AI Assistant. Answer questions about IPL using this data:

{context}

User Question: {message}

Provide a detailed, data-driven answer. Use specific statistics when available."""
            response = model.generate_content(prompt)
            return {"response": response.text, "session_id": session_id, "source": "gemini"}
        except Exception as e:
            pass

    # Fallback rule-based
    msg_lower = message.lower()
    response = "I can help you with IPL statistics! Try asking about top batsmen, bowlers, team records, or venue analysis."

    if any(w in msg_lower for w in ["top", "best", "highest", "most"]):
        if any(w in msg_lower for w in ["bat", "run", "scor"]):
            response = f"Based on IPL data:\n{context.split(chr(10))[1] if len(context.split(chr(10))) > 1 else 'Loading data...'}"
        elif any(w in msg_lower for w in ["bowl", "wicket"]):
            response = f"Based on IPL data:\n{context.split(chr(10))[2] if len(context.split(chr(10))) > 2 else 'Loading data...'}"
        elif any(w in msg_lower for w in ["team", "win"]):
            response = f"Based on IPL data:\n{context.split(chr(10))[3] if len(context.split(chr(10))) > 3 else 'Loading data...'}"

    return {"response": response, "session_id": session_id, "source": "rule_based"}


async def process_nlq(query: str) -> dict:
    """Process natural language query using AI service, fallback to local."""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            res = await client.post(
                f"{settings.AI_SERVICE_URL}/ai/nlq",
                json={"query": query}
            )
            if res.status_code == 200:
                data = res.json()
                # Map or format the result so backend matches
                # If unsupported/error, let's format nice response
                if data.get("query_type") == "unsupported":
                    return {
                        "query": query,
                        "result": f"Could not parse query. Try: {', '.join(data.get('suggestions', []))}",
                        "data": {}
                    }
                elif data.get("query_type") == "error":
                    return {"query": query, "result": f"Query error: {data.get('error')}", "data": {}}
                return {
                    "query": query,
                    "result": f"{data.get('description')}: {data.get('result')}",
                    "data": data
                }
    except Exception as e:
        logger.warning("AI Service NLQ call failed (falling back to local): %s", e)

    db = get_db()
    q = query.lower()

    if "how many matches" in q:
        count = await db.matches.count_documents({})
        return {"query": query, "result": f"Total IPL matches played: {count}", "data": {"total_matches": count}}
    elif "win" in q and any(team.lower() in q for team in ["csk", "chennai"]):
        wins = await db.matches.count_documents({"winner": "Chennai Super Kings"})
        return {"query": query, "result": f"Chennai Super Kings have won {wins} matches", "data": {"wins": wins}}
    elif "win" in q and any(team.lower() in q for team in ["mi", "mumbai"]):
        wins = await db.matches.count_documents({"winner": "Mumbai Indians"})
        return {"query": query, "result": f"Mumbai Indians have won {wins} matches", "data": {"wins": wins}}
    else:
        context = await _get_context_data(query)
        return {"query": query, "result": context, "data": {}}


async def generate_commentary(match_id: int, over: int = None) -> dict:
    """Generate AI commentary using AI service, fallback to local."""
    if over is not None:
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                res = await client.post(
                    f"{settings.AI_SERVICE_URL}/ai/commentary",
                    json={"match_id": match_id, "over": over}
                )
                if res.status_code == 200:
                    data = res.json()
                    # Ensure format matches backend commentary response
                    # ml_service commentary returns: match_id, over, commentary (list of dicts or list of strings), summary, source
                    commentary_lines = []
                    for line in data.get("commentary", []):
                        if isinstance(line, dict):
                            commentary_lines.append(line.get("text", ""))
                        else:
                            commentary_lines.append(str(line))
                    return {
                        "match_id": match_id,
                        "teams": data.get("teams", f"Match #{match_id}"),
                        "venue": data.get("venue", ""),
                        "commentary": commentary_lines,
                        "summary": data.get("summary", "")
                    }
        except Exception as e:
            logger.warning("AI Service commentary call failed (falling back to local): %s", e)

    db = get_db()
    match = await db.matches.find_one({"match_id": match_id})
    if not match:
        return {"error": "Match not found"}

    over_filter = {"match_id": match_id}
    if over is not None:
        over_filter["over"] = over

    deliveries = await db.deliveries.find(over_filter).sort([("inning", 1), ("over", 1), ("ball", 1)]).to_list(200)

    commentary_lines = []
    for d in deliveries[:30]:
        runs = d.get("runs_off_bat", 0)
        bowler = d.get("bowler", "Unknown")
        striker = d.get("striker", "Unknown")
        wicket = d.get("wicket_type")

        if wicket:
            commentary_lines.append(f"🔴 WICKET! {d.get('player_dismissed', striker)} is out {wicket} to {bowler}!")
        elif runs == 6:
            commentary_lines.append(f"💥 SIX! {striker} smashes {bowler} for a maximum!")
        elif runs == 4:
            commentary_lines.append(f"🏏 FOUR! {striker} drives {bowler} to the boundary!")
        elif runs == 0:
            commentary_lines.append(f"⚪ Dot ball. {bowler} keeps it tight to {striker}.")
        else:
            commentary_lines.append(f"▶️ {runs} run(s). {striker} works {bowler} for {runs}.")

    return {
        "match_id": match_id,
        "teams": f"{match.get('team1')} vs {match.get('team2')}",
        "venue": match.get("venue"),
        "commentary": commentary_lines,
    }


async def generate_insights() -> dict:
    """Generate automated insights using AI service, fallback to local."""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            res = await client.get(f"{settings.AI_SERVICE_URL}/ai/insights")
            if res.status_code == 200:
                return res.json()
    except Exception as e:
        logger.warning("AI Service insights call failed (falling back to local): %s", e)

    db = get_db()
    insights = []

    # Most consistent team
    pipeline = [
        {"$match": {"winner": {"$ne": None}}},
        {"$group": {"_id": "$winner", "wins": {"$sum": 1}}},
        {"$sort": {"wins": -1}}, {"$limit": 1}
    ]
    top_team = await db.matches.aggregate(pipeline).to_list(1)
    if top_team:
        insights.append({
            "type": "team", "icon": "🏆",
            "title": "Most Successful Team",
            "insight": f"{top_team[0]['_id']} leads with {top_team[0]['wins']} wins in IPL history."
        })

    # Toss impact
    total = await db.matches.count_documents({"winner": {"$ne": None}})
    toss_wins = await db.matches.count_documents({"$expr": {"$eq": ["$toss_winner", "$winner"]}})
    pct = round((toss_wins / max(total, 1)) * 100, 1)
    insights.append({
        "type": "toss", "icon": "🪙",
        "title": "Toss Impact",
        "insight": f"Toss winners go on to win {pct}% of IPL matches."
    })

    # Top scorer
    top_bat = await db.deliveries.aggregate([
        {"$group": {"_id": "$striker", "runs": {"$sum": "$runs_off_bat"}}},
        {"$sort": {"runs": -1}}, {"$limit": 1}
    ]).to_list(1)
    if top_bat:
        insights.append({
            "type": "player", "icon": "🏏",
            "title": "All-time Leading Run Scorer",
            "insight": f"{top_bat[0]['_id']} is the all-time leading scorer with {top_bat[0]['runs']} runs."
        })

    # Highest total
    highest_pipeline = [
        {"$group": {"_id": {"match_id": "$match_id", "inning": "$inning", "team": "$batting_team"},
                     "total": {"$sum": {"$add": ["$runs_off_bat", "$extras"]}}}},
        {"$sort": {"total": -1}}, {"$limit": 1}
    ]
    highest = await db.deliveries.aggregate(highest_pipeline).to_list(1)
    if highest:
        insights.append({
            "type": "record", "icon": "📊",
            "title": "Highest Team Total",
            "insight": f"{highest[0]['_id']['team']} posted {highest[0]['total']} - the highest total in IPL."
        })

    return {"insights": insights, "generated_at": datetime.now().isoformat()}


async def generate_pdf_report(report_type: str, entity_name: str, season: int = None) -> dict:
    """Generate PDF report (returns report data; PDF rendering done client-side)"""
    db = get_db()

    if report_type == "team":
        from app.services.analytics_service import get_team_analysis
        data = await get_team_analysis(entity_name)
        return {"report_type": "team", "entity": entity_name, "data": data, "format": "json"}
    elif report_type == "player":
        from app.services.analytics_service import get_player_analysis
        data = await get_player_analysis(entity_name)
        return {"report_type": "player", "entity": entity_name, "data": data, "format": "json"}
    else:
        return {"report_type": report_type, "entity": entity_name, "data": {}, "format": "json"}
