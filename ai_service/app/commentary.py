"""
AI Commentary Generator — IPL Intelligence Hub.

Generates ball-by-ball commentary for a given match and over,
using Gemini AI when available or template-based generation otherwise.
"""

from __future__ import annotations

import logging
import random
from typing import Any

from motor.motor_asyncio import AsyncIOMotorDatabase

from .config import has_gemini_key, settings

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Commentary templates (rule-based fallback)
# ---------------------------------------------------------------------------

_DOT_BALL = [
    "Dot ball! Good tight bowling, {bowler} gives nothing away.",
    "No run. {batter} defends solidly but can't find a gap.",
    "{bowler} bowls a beauty! {batter} is beaten on the outside edge. Dot ball.",
    "Pushed back to the bowler. {bowler} keeps it tight.",
    "Played and missed! {batter} swings and misses. Dot ball.",
]

_SINGLE = [
    "{batter} nudges it to the off side and takes a quick single.",
    "One run. {batter} works it off the pads into the leg side.",
    "Smart cricket! {batter} rotates the strike with a single.",
    "Dabbed down to third man for a single by {batter}.",
    "Pushed through the covers for one. Good running by {batter}.",
]

_TWO_RUNS = [
    "Nicely placed! {batter} finds the gap and they come back for two.",
    "Driven through extra cover! Two runs for {batter}.",
    "Excellent running between the wickets! Two for {batter}.",
]

_THREE_RUNS = [
    "Three runs! {batter} hits it into the deep and they push for the third.",
    "Cut hard past point! The fielder gives chase but they get three.",
]

_FOUR = [
    "FOUR! {batter} smashes {bowler} through the covers! Brilliant shot!",
    "BOUNDARY! {batter} dispatches it to the fence with authority!",
    "FOUR runs! Gorgeous drive from {batter}, races to the boundary!",
    "Cracking shot! {batter} finds the gap and it's four all the way!",
    "Pulled hard! FOUR! {batter} sends it rocketing to the boundary!",
]

_SIX = [
    "SIX! MASSIVE! {batter} launches {bowler} into the stands! What a hit!",
    "HUGE SIX! {batter} goes downtown and the ball clears the rope by miles!",
    "That's into the crowd! SIX! {batter} muscles it with incredible power!",
    "SIX! {batter} takes the aerial route and it's gone! Spectacular hitting!",
    "OUT OF THE GROUND! SIX! {batter} smashes it with disdain!",
]

_WICKET = {
    "caught": "WICKET! {batter} is CAUGHT! {bowler} strikes! The fielder takes a good catch. {batter} has to walk back.",
    "bowled": "BOWLED HIM! {bowler} cleans up {batter}! The stumps are shattered! What a delivery!",
    "lbw": "LBW! {bowler} traps {batter} in front! The umpire raises the finger! Gone!",
    "stumped": "STUMPED! {batter} is out of the crease! Lightning-fast work behind the stumps. {bowler} gets the wicket!",
    "run out": "RUN OUT! Terrible mix-up! {batter} is short of the crease. Direct hit!",
    "caught and bowled": "CAUGHT AND BOWLED! {bowler} takes a brilliant return catch to dismiss {batter}!",
    "hit wicket": "HIT WICKET! Oh no! {batter} clips the stumps while playing the shot! Unfortunate dismissal!",
}

_WIDE = [
    "Wide! {bowler} strays down the leg side. Extra run for the batting team.",
    "That's called wide. {bowler} loses the line there.",
]

_NOBALL = [
    "NO BALL! {bowler} has overstepped! Free hit coming up!",
    "No ball! The front foot lands beyond the crease. Free hit next delivery!",
]

_OVER_SUMMARY_TEMPLATES = [
    "End of over {over}: {runs_in_over} runs scored. {batting_team}: {total}/{wickets}.",
    "Over {over} complete — {runs_in_over} off it. Score: {total}/{wickets}.",
]


def _pick(templates: list[str], **kwargs) -> str:
    """Pick a random template and format it."""
    return random.choice(templates).format(**kwargs)


def _generate_ball_commentary(delivery: dict) -> str:
    """Generate commentary for a single delivery using templates."""
    batter = delivery.get("batter", "Batsman")
    bowler = delivery.get("bowler", "Bowler")
    runs = delivery.get("batsman_runs", 0)
    extras = delivery.get("extras_type", "")
    is_wicket = delivery.get("is_wicket", False)
    dismissal = delivery.get("dismissal_kind", "")

    parts = []

    # Extras
    if extras == "wides":
        parts.append(_pick(_WIDE, bowler=bowler))
    elif extras == "noballs":
        parts.append(_pick(_NOBALL, bowler=bowler))

    # Wicket
    if is_wicket:
        kind = dismissal.lower() if dismissal else "caught"
        template = _WICKET.get(kind, _WICKET["caught"])
        parts.append(template.format(batter=batter, bowler=bowler))
    elif runs == 0 and not extras:
        parts.append(_pick(_DOT_BALL, batter=batter, bowler=bowler))
    elif runs == 1:
        parts.append(_pick(_SINGLE, batter=batter, bowler=bowler))
    elif runs == 2:
        parts.append(_pick(_TWO_RUNS, batter=batter, bowler=bowler))
    elif runs == 3:
        parts.append(_pick(_THREE_RUNS, batter=batter, bowler=bowler))
    elif runs == 4:
        parts.append(_pick(_FOUR, batter=batter, bowler=bowler))
    elif runs == 6:
        parts.append(_pick(_SIX, batter=batter, bowler=bowler))
    else:
        parts.append(f"{runs} run(s) scored by {batter} off {bowler}.")

    return " ".join(parts)


# ---------------------------------------------------------------------------
# Gemini-based commentary
# ---------------------------------------------------------------------------

async def _gemini_commentary(deliveries: list[dict]) -> str | None:
    """Generate richer commentary via Gemini if available."""
    if not has_gemini_key():
        return None
    try:
        import google.generativeai as genai
        genai.configure(api_key=settings.GEMINI_API_KEY)
        model = genai.GenerativeModel(
            model_name=settings.GEMINI_MODEL,
            system_instruction=(
                "You are an exciting IPL cricket commentator. Generate vivid, "
                "engaging ball-by-ball commentary for the following delivery data. "
                "Keep each ball's commentary to 1-2 sentences. Be enthusiastic."
            ),
        )
        delivery_text = "\n".join(
            f"Ball {d.get('ball', '?')}: {d.get('batter', '?')} vs {d.get('bowler', '?')} — "
            f"{d.get('batsman_runs', 0)} runs, extras={d.get('extras_type', 'none')}, "
            f"wicket={d.get('is_wicket', False)} ({d.get('dismissal_kind', '')})"
            for d in deliveries
        )
        result = model.generate_content(
            f"Generate exciting commentary for this IPL over:\n\n{delivery_text}"
        )
        return result.text
    except Exception as exc:
        logger.warning("Gemini commentary generation failed: %s", exc)
        return None


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

async def generate_commentary(match_id: int | str, over: int, db: AsyncIOMotorDatabase) -> dict:
    """
    Generate ball-by-ball commentary for a specific over in a match.

    Parameters
    ----------
    match_id : int or str
        The match identifier.
    over : int
        The over number (0-indexed in data, displayed as 1-indexed).
    db : AsyncIOMotorDatabase
        The MongoDB database handle.

    Returns
    -------
    dict with keys: match_id, over, commentary (list), summary, source.
    """
    try:
        # Convert match_id to int if possible
        try:
            match_id_query = int(match_id)
        except (ValueError, TypeError):
            match_id_query = match_id

        # Fetch deliveries for this over (over is typically 0-indexed in data)
        query = {"match_id": match_id_query, "over": over}
        deliveries = await db["deliveries"].find(query).sort("ball", 1).to_list(length=20)

        if not deliveries:
            # Try with over-1 (might be 1-indexed)
            query_alt = {"match_id": match_id_query, "over": over - 1}
            deliveries = await db["deliveries"].find(query_alt).sort("ball", 1).to_list(length=20)

        if not deliveries:
            return {
                "match_id": match_id,
                "over": over,
                "commentary": [],
                "summary": f"No delivery data found for match {match_id}, over {over}.",
                "source": "none",
            }

        # Try Gemini first
        gemini_text = await _gemini_commentary(deliveries)
        if gemini_text:
            return {
                "match_id": match_id,
                "over": over,
                "commentary": [gemini_text],
                "summary": f"AI-generated commentary for over {over}.",
                "source": "gemini",
            }

        # Rule-based commentary
        commentary_lines = []
        total_over_runs = 0
        wickets_in_over = 0

        for d in deliveries:
            ball_num = d.get("ball", "?")
            line = _generate_ball_commentary(d)
            commentary_lines.append({
                "ball": f"{over}.{ball_num}",
                "text": line,
                "runs": d.get("batsman_runs", 0),
                "is_wicket": d.get("is_wicket", False),
            })
            total_over_runs += d.get("total_runs", 0)
            if d.get("is_wicket"):
                wickets_in_over += 1

        summary = f"End of over {over}: {total_over_runs} runs scored"
        if wickets_in_over:
            summary += f", {wickets_in_over} wicket(s) fell"
        summary += "."

        return {
            "match_id": match_id,
            "over": over,
            "commentary": commentary_lines,
            "summary": summary,
            "source": "rule_based",
        }

    except Exception as exc:
        logger.error("Commentary generation failed: %s", exc)
        return {
            "match_id": match_id,
            "over": over,
            "commentary": [],
            "summary": f"Error generating commentary: {exc}",
            "source": "error",
        }
