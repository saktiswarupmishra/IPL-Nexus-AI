"""
Live Win Probability Calculator.

Computes real-time win probability for an ongoing IPL match based on the
current match state (score, wickets, overs, required run rate, etc.).
Uses a logistic-regression-inspired heuristic that can operate without a
trained model — ideal for live dashboards.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np


# ── Constants ────────────────────────────────────────────────────────────────
TOTAL_OVERS = 20
TOTAL_WICKETS = 10
TOTAL_BALLS = TOTAL_OVERS * 6

# Par scores by over (average first-innings score at each over mark in IPL)
PAR_SCORES = {
    0: 0, 1: 8, 2: 16, 3: 25, 4: 34, 5: 42,
    6: 52, 7: 62, 8: 72, 9: 82, 10: 92,
    11: 102, 12: 112, 13: 123, 14: 134, 15: 146,
    16: 158, 17: 170, 18: 182, 19: 194, 20: 205,
}


def _wicket_penalty(wickets_lost: int) -> float:
    """
    Returns a multiplicative penalty [0, 1] reflecting how much
    batting firepower remains.  Losing early wickets is more damaging
    than late ones in T20 cricket.
    """
    penalties = {
        0: 1.00, 1: 0.94, 2: 0.87, 3: 0.78, 4: 0.66,
        5: 0.52, 6: 0.38, 7: 0.24, 8: 0.12, 9: 0.05, 10: 0.00,
    }
    return penalties.get(min(wickets_lost, 10), 0.0)


def _run_rate_factor(current_rr: float, required_rr: float) -> float:
    """
    Returns a value in (-1, 1) reflecting how far the current run rate
    is from the required run rate.  Positive → ahead of required rate.
    """
    if required_rr <= 0:
        return 0.5
    ratio = current_rr / required_rr
    return float(np.clip((ratio - 1.0) * 0.5, -0.5, 0.5))


def _overs_to_balls(overs: float) -> int:
    """Convert overs (e.g. 6.3) to total balls bowled."""
    full = int(overs)
    partial = round((overs - full) * 10)
    return full * 6 + partial


def calculate_win_probability(match_state: dict[str, Any]) -> dict[str, Any]:
    """
    Calculate win probability for the batting and bowling teams.

    Parameters
    ----------
    match_state : dict
        Required keys:
          - innings          : 1 or 2
          - batting_team     : str
          - bowling_team     : str
          - current_score    : int  (runs scored so far)
          - wickets_lost     : int
          - overs_completed  : float (e.g. 12.4)
        For 2nd innings additionally:
          - target           : int  (runs required to win)
        Optional:
          - team1_strength   : float  (0-1, prior strength for batting team)
          - team2_strength   : float  (0-1, prior strength for bowling team)

    Returns
    -------
    dict  with batting_team_probability, bowling_team_probability, factors
    """
    innings = match_state.get("innings", 1)
    batting_team = match_state.get("batting_team", "Team A")
    bowling_team = match_state.get("bowling_team", "Team B")
    current_score = int(match_state.get("current_score", 0))
    wickets_lost = int(match_state.get("wickets_lost", 0))
    overs = float(match_state.get("overs_completed", 0.0))
    target = int(match_state.get("target", 0))

    # Prior strengths (used as a mild bias)
    bat_strength = float(match_state.get("team1_strength", 0.5))
    bowl_strength = float(match_state.get("team2_strength", 0.5))

    balls_bowled = _overs_to_balls(overs)
    balls_remaining = max(TOTAL_BALLS - balls_bowled, 0)
    over_int = min(int(overs), TOTAL_OVERS)
    wickets_in_hand = max(TOTAL_WICKETS - wickets_lost, 0)
    current_rr = (current_score / (balls_bowled / 6)) if balls_bowled > 0 else 0.0

    factors: dict[str, float] = {}

    if innings == 1:
        # ── First innings: estimate projected total vs par ──────────────
        resource_pct = _wicket_penalty(wickets_lost) * (balls_remaining / TOTAL_BALLS)
        projected_total = current_score + current_rr * (balls_remaining / 6) * _wicket_penalty(wickets_lost)
        par = PAR_SCORES.get(over_int, over_int * 10)

        score_advantage = (current_score - par) / max(par, 1)
        wicket_factor = _wicket_penalty(wickets_lost)

        # Batting team probability: they want a big total
        batting_prob = 0.50 + 0.20 * score_advantage + 0.15 * (wicket_factor - 0.5) + 0.05 * (bat_strength - bowl_strength)

        factors = {
            "score_vs_par": round(score_advantage, 4),
            "wicket_resource": round(wicket_factor, 4),
            "projected_total": round(projected_total, 1),
            "par_score": par,
            "strength_bias": round(bat_strength - bowl_strength, 4),
        }

    else:
        # ── Second innings: chase scenario ──────────────────────────────
        runs_needed = max(target - current_score, 0)
        required_rr = (runs_needed / (balls_remaining / 6)) if balls_remaining > 0 else 999.0

        rr_factor = _run_rate_factor(current_rr, required_rr)
        wicket_factor = _wicket_penalty(wickets_lost)
        resource_pct = wicket_factor * (balls_remaining / TOTAL_BALLS)

        # Chase feasibility: combination of resource remaining and rate comparison
        chase_factor = 0.0
        if runs_needed <= 0:
            batting_prob = 1.0  # Already won
        elif balls_remaining == 0 or wickets_in_hand == 0:
            batting_prob = 0.0  # Already lost
        else:
            # Base probability from run rate comparison
            chase_factor = rr_factor

            batting_prob = (
                0.50
                + 0.30 * chase_factor
                + 0.20 * (wicket_factor - 0.5)
                + 0.10 * (resource_pct - 0.3)
                + 0.03 * (bat_strength - bowl_strength)
            )

        factors = {
            "runs_needed": runs_needed,
            "balls_remaining": balls_remaining,
            "required_run_rate": round(required_rr, 2),
            "current_run_rate": round(current_rr, 2),
            "run_rate_factor": round(rr_factor, 4),
            "wicket_resource": round(wicket_factor, 4),
            "chase_resource_pct": round(resource_pct, 4),
            "strength_bias": round(bat_strength - bowl_strength, 4),
        }

    # Clamp and round
    batting_prob = float(np.clip(batting_prob, 0.01, 0.99))
    bowling_prob = round(1.0 - batting_prob, 4)
    batting_prob = round(batting_prob, 4)

    return {
        "batting_team": batting_team,
        "bowling_team": bowling_team,
        "batting_team_probability": batting_prob,
        "bowling_team_probability": bowling_prob,
        "innings": innings,
        "match_phase": _match_phase(over_int),
        "factors": factors,
        "method": "live_heuristic",
    }


def _match_phase(overs: int) -> str:
    """Label the current phase of the innings."""
    if overs <= 6:
        return "powerplay"
    elif overs <= 15:
        return "middle_overs"
    else:
        return "death_overs"
