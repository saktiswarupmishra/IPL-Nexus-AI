"""
IPL Intelligence Hub - Analytics Routes
"""
from fastapi import APIRouter, Query, Depends
from app.services.analytics_service import (
    get_dashboard_stats, get_team_analysis, get_player_analysis,
    get_venue_analysis, get_toss_impact, get_powerplay_analysis,
    get_death_overs_analysis, get_head_to_head
)
from app.middleware.auth_middleware import get_current_user
from typing import Optional

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


@router.get("/dashboard")
async def dashboard():
    return await get_dashboard_stats()


@router.get("/teams")
async def teams():
    return await get_team_analysis()


@router.get("/teams/{team_name}")
async def team_detail(team_name: str):
    return await get_team_analysis(team_name)


@router.get("/players")
async def players():
    return await get_player_analysis()


@router.get("/players/{player_name}")
async def player_detail(player_name: str):
    return await get_player_analysis(player_name)


@router.get("/venues")
async def venues():
    return await get_venue_analysis()


@router.get("/venues/{venue_name:path}")
async def venue_detail(venue_name: str):
    return await get_venue_analysis(venue_name)


@router.get("/toss-impact")
async def toss_impact():
    return await get_toss_impact()


@router.get("/powerplay")
async def powerplay(team: Optional[str] = None):
    return await get_powerplay_analysis(team)


@router.get("/death-overs")
async def death_overs(team: Optional[str] = None):
    return await get_death_overs_analysis(team)


@router.get("/head-to-head")
async def head_to_head(team1: str = Query(...), team2: str = Query(...)):
    return await get_head_to_head(team1, team2)
