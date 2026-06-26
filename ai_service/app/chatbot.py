"""
AI Cricket Chatbot — IPL Intelligence Hub.

Uses Google Gemini when an API key is available, otherwise falls back to
rule-based pattern matching with MongoDB lookups.
"""

from __future__ import annotations

import re
import logging
from datetime import datetime, timezone
from typing import Any

from motor.motor_asyncio import AsyncIOMotorDatabase

from .config import settings, has_gemini_key

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Gemini client (lazy init)
# ---------------------------------------------------------------------------
_gemini_model = None


def _get_gemini_model():
    """Lazily initialise the Gemini generative model."""
    global _gemini_model
    if _gemini_model is None and has_gemini_key():
        try:
            import google.generativeai as genai
            genai.configure(api_key=settings.GEMINI_API_KEY)
            _gemini_model = genai.GenerativeModel(
                model_name=settings.GEMINI_MODEL,
                system_instruction=(
                    "You are an expert IPL cricket analyst chatbot named 'IPL Nexus AI'. "
                    "You provide data-driven insights about the Indian Premier League. "
                    "Be conversational yet precise. Use stats when possible. "
                    "If you don't know something, say so honestly."
                ),
            )
            logger.info("Gemini model initialised: %s", settings.GEMINI_MODEL)
        except Exception as exc:
            logger.warning("Failed to initialise Gemini: %s", exc)
    return _gemini_model


# ---------------------------------------------------------------------------
# Rule-based response engine
# ---------------------------------------------------------------------------

# Each rule is (compiled regex, handler coroutine factory)
_RULES: list[tuple[re.Pattern, Any]] = []


def _rule(pattern: str, flags: int = re.IGNORECASE):
    """Decorator to register a rule-based handler."""
    compiled = re.compile(pattern, flags)

    def decorator(func):
        _RULES.append((compiled, func))
        return func
    return decorator


@_rule(r"(?:top|best|highest)\s+(?:(\d+)\s+)?(?:run\s*)?scorers?")
async def _top_scorers(match: re.Match, db: AsyncIOMotorDatabase) -> str:
    n = int(match.group(1) or 10)
    pipeline = [
        {"$group": {"_id": "$batter", "total_runs": {"$sum": "$batsman_runs"}}},
        {"$sort": {"total_runs": -1}},
        {"$limit": n},
    ]
    try:
        results = await db["deliveries"].aggregate(pipeline).to_list(length=n)
        if not results:
            return "I couldn't find batting data in the database yet."
        lines = [f"🏏 **Top {n} Run Scorers in IPL:**\n"]
        for i, r in enumerate(results, 1):
            lines.append(f"{i}. **{r['_id']}** — {r['total_runs']:,} runs")
        return "\n".join(lines)
    except Exception as exc:
        logger.error("Top scorers query failed: %s", exc)
        return "Sorry, I couldn't fetch the top scorers right now."


@_rule(r"(?:top|best|highest)\s+(?:(\d+)\s+)?wicket\s*takers?")
async def _top_wicket_takers(match: re.Match, db: AsyncIOMotorDatabase) -> str:
    n = int(match.group(1) or 10)
    pipeline = [
        {"$match": {"is_wicket": True, "dismissal_kind": {"$nin": ["run out", "retired hurt", "retired out", "obstructing the field"]}}},
        {"$group": {"_id": "$bowler", "total_wickets": {"$sum": 1}}},
        {"$sort": {"total_wickets": -1}},
        {"$limit": n},
    ]
    try:
        results = await db["deliveries"].aggregate(pipeline).to_list(length=n)
        if not results:
            return "I couldn't find bowling data in the database yet."
        lines = [f"🎯 **Top {n} Wicket Takers in IPL:**\n"]
        for i, r in enumerate(results, 1):
            lines.append(f"{i}. **{r['_id']}** — {r['total_wickets']} wickets")
        return "\n".join(lines)
    except Exception as exc:
        logger.error("Top wicket takers query failed: %s", exc)
        return "Sorry, I couldn't fetch the top wicket takers right now."


@_rule(r"how\s+many\s+matches?\s+(?:has|did|have)\s+(.+?)\s+(?:won|win)")
async def _team_wins(match: re.Match, db: AsyncIOMotorDatabase) -> str:
    team = match.group(1).strip()
    try:
        # Case-insensitive search
        count = await db["matches"].count_documents(
            {"winner": {"$regex": f"^{re.escape(team)}$", "$options": "i"}}
        )
        if count:
            return f"🏆 **{team}** has won **{count}** IPL matches."
        return f"I couldn't find any wins for '{team}'. Check the team name and try again."
    except Exception as exc:
        logger.error("Team wins query failed: %s", exc)
        return "Sorry, I couldn't look that up right now."


@_rule(r"(?:toss|coin\s*flip)\s+(?:impact|effect|analysis|advantage)")
async def _toss_impact(_match: re.Match, db: AsyncIOMotorDatabase) -> str:
    try:
        total = await db["matches"].count_documents({})
        if total == 0:
            return "No match data available yet."
        pipeline = [
            {"$match": {"$expr": {"$eq": ["$toss_winner", "$winner"]}}},
            {"$count": "toss_winner_won"},
        ]
        result = await db["matches"].aggregate(pipeline).to_list(length=1)
        toss_wins = result[0]["toss_winner_won"] if result else 0
        pct = round((toss_wins / total) * 100, 1) if total else 0
        return (
            f"🪙 **Toss Impact Analysis:**\n\n"
            f"- Total matches: **{total:,}**\n"
            f"- Toss winner also won the match: **{toss_wins:,}** times (**{pct}%**)\n"
            f"- {'Winning the toss gives a slight edge!' if pct > 50 else 'The toss doesn\\'t guarantee victory.'}"
        )
    except Exception as exc:
        logger.error("Toss impact query failed: %s", exc)
        return "Sorry, I couldn't analyse toss impact right now."


@_rule(r"(?:most|highest)\s+(?:sixes|6s)")
async def _most_sixes(_match: re.Match, db: AsyncIOMotorDatabase) -> str:
    pipeline = [
        {"$match": {"batsman_runs": 6}},
        {"$group": {"_id": "$batter", "sixes": {"$sum": 1}}},
        {"$sort": {"sixes": -1}},
        {"$limit": 10},
    ]
    try:
        results = await db["deliveries"].aggregate(pipeline).to_list(length=10)
        if not results:
            return "No six-hitting data found yet."
        lines = ["💥 **Most Sixes in IPL:**\n"]
        for i, r in enumerate(results, 1):
            lines.append(f"{i}. **{r['_id']}** — {r['sixes']} sixes")
        return "\n".join(lines)
    except Exception as exc:
        logger.error("Most sixes query failed: %s", exc)
        return "Sorry, couldn't fetch six-hitting data."


@_rule(r"(?:most|highest)\s+(?:fours|4s|boundaries)")
async def _most_fours(_match: re.Match, db: AsyncIOMotorDatabase) -> str:
    pipeline = [
        {"$match": {"batsman_runs": 4}},
        {"$group": {"_id": "$batter", "fours": {"$sum": 1}}},
        {"$sort": {"fours": -1}},
        {"$limit": 10},
    ]
    try:
        results = await db["deliveries"].aggregate(pipeline).to_list(length=10)
        if not results:
            return "No boundary data found yet."
        lines = ["🏏 **Most Fours in IPL:**\n"]
        for i, r in enumerate(results, 1):
            lines.append(f"{i}. **{r['_id']}** — {r['fours']} fours")
        return "\n".join(lines)
    except Exception as exc:
        logger.error("Most fours query failed: %s", exc)
        return "Sorry, couldn't fetch boundary data."


@_rule(r"(?:total|how\s+many)\s+matches?\s+(?:played|in\s+ipl)")
async def _total_matches(_match: re.Match, db: AsyncIOMotorDatabase) -> str:
    try:
        count = await db["matches"].count_documents({})
        return f"📊 A total of **{count:,}** IPL matches have been played in the database."
    except Exception as exc:
        logger.error("Total matches query failed: %s", exc)
        return "Sorry, I couldn't count the matches."


@_rule(r"(?:which|what)\s+team\s+(?:has\s+)?(?:best|highest)\s+win\s*(?:rate|percentage|%|ratio)")
async def _best_win_rate(_match: re.Match, db: AsyncIOMotorDatabase) -> str:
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
        {"$limit": 5},
    ]
    try:
        results = await db["matches"].aggregate(pipeline).to_list(length=5)
        if not results:
            return "Not enough match data to determine win rates."
        lines = ["📈 **Top 5 Teams by Win Rate (min 20 matches):**\n"]
        for i, r in enumerate(results, 1):
            lines.append(f"{i}. **{r['team']}** — {r['win_rate']}% ({r['wins']}W / {r['played']}P)")
        return "\n".join(lines)
    except Exception as exc:
        logger.error("Win rate query failed: %s", exc)
        return "Sorry, I couldn't compute win rates right now."


@_rule(r"(?:hello|hi|hey|greetings|yo)")
async def _greeting(_match: re.Match, _db: AsyncIOMotorDatabase) -> str:
    return (
        "👋 Hey there! I'm **IPL Nexus AI**, your IPL cricket analyst.\n\n"
        "Here are some things you can ask me:\n"
        "- *Top 10 run scorers*\n"
        "- *Most sixes in IPL*\n"
        "- *How many matches has CSK won?*\n"
        "- *Toss impact analysis*\n"
        "- *Which team has the best win rate?*\n"
        "- *Total matches in IPL*\n\n"
        "Go ahead, ask me anything about IPL! 🏏"
    )


@_rule(r"(?:help|what\s+can\s+you\s+do|commands?)")
async def _help(_match: re.Match, _db: AsyncIOMotorDatabase) -> str:
    return (
        "🤖 **IPL Nexus AI — Capabilities:**\n\n"
        "I can answer questions about IPL cricket using the database. Try:\n"
        "- *Top N run scorers / wicket takers*\n"
        "- *Most sixes / fours*\n"
        "- *How many matches has [team] won?*\n"
        "- *Which team has the best win rate?*\n"
        "- *Toss impact analysis*\n"
        "- *Total matches played*\n\n"
        "I also support free-form questions if Gemini AI is enabled!"
    )


# ---------------------------------------------------------------------------
# Core Chatbot class
# ---------------------------------------------------------------------------

class CricketChatbot:
    """IPL Cricket Chatbot with Gemini AI and rule-based fallback."""

    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db
        self._sessions: dict[str, list[dict]] = {}

    async def chat(self, message: str, session_id: str = "default") -> str:
        """Process a chat message and return a response."""
        # Try rule-based first for fast, data-driven answers
        response = await self._try_rules(message)

        # If no rule matched, try Gemini
        if response is None:
            response = await self._try_gemini(message, session_id)

        # Ultimate fallback
        if response is None:
            response = (
                "🤔 I'm not sure how to answer that. Try asking about:\n"
                "- Top scorers, wicket takers, sixes, or fours\n"
                "- Team wins or win rates\n"
                "- Toss impact analysis\n"
                "- Or just say *help* to see what I can do!"
            )

        # Persist chat history
        await self._save_history(session_id, message, response)
        return response

    async def _try_rules(self, message: str) -> str | None:
        """Attempt to match the message against rule-based handlers."""
        for pattern, handler in _RULES:
            m = pattern.search(message)
            if m:
                try:
                    return await handler(m, self.db)
                except Exception as exc:
                    logger.error("Rule handler error: %s", exc)
        return None

    async def _try_gemini(self, message: str, session_id: str) -> str | None:
        """Generate a response using Gemini AI if available."""
        model = _get_gemini_model()
        if model is None:
            return None
        try:
            # Build context from recent history
            history = self._sessions.get(session_id, [])[-10:]
            context_parts = []
            for h in history:
                context_parts.append(f"User: {h['user']}\nAssistant: {h['assistant']}")
            context = "\n\n".join(context_parts)

            prompt = (
                f"Previous conversation:\n{context}\n\n"
                f"User: {message}\n\n"
                "Respond as an expert IPL cricket analyst. Be concise and data-driven."
            ) if context else message

            result = model.generate_content(prompt)
            return result.text
        except Exception as exc:
            logger.warning("Gemini generation failed: %s", exc)
            return None

    async def _save_history(self, session_id: str, user_msg: str, bot_msg: str):
        """Save chat interaction to in-memory cache and MongoDB."""
        entry = {"user": user_msg, "assistant": bot_msg}

        # In-memory
        if session_id not in self._sessions:
            self._sessions[session_id] = []
        self._sessions[session_id].append(entry)
        # Trim
        if len(self._sessions[session_id]) > settings.MAX_CHAT_HISTORY:
            self._sessions[session_id] = self._sessions[session_id][-settings.MAX_CHAT_HISTORY:]

        # MongoDB
        try:
            await self.db["chat_history"].insert_one({
                "session_id": session_id,
                "user_message": user_msg,
                "bot_response": bot_msg,
                "timestamp": datetime.now(timezone.utc),
            })
        except Exception as exc:
            logger.warning("Failed to persist chat history: %s", exc)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

async def get_chat_response(message: str, session_id: str, db: AsyncIOMotorDatabase) -> str:
    """Convenience function used by the FastAPI route."""
    bot = CricketChatbot(db)
    return await bot.chat(message, session_id)
