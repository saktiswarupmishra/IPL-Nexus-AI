"""
IPL Intelligence Hub - Match & Delivery Models
"""
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class MatchModel(BaseModel):
    match_id: int
    season: int
    date: str
    city: Optional[str] = None
    venue: str
    team1: str
    team2: str
    toss_winner: str
    toss_decision: str
    winner: Optional[str] = None
    result: Optional[str] = None
    result_margin: Optional[float] = None
    player_of_match: Optional[str] = None
    umpire1: Optional[str] = None
    umpire2: Optional[str] = None
    dl_applied: bool = False


class DeliveryModel(BaseModel):
    match_id: int
    inning: int
    over: int
    ball: int
    batting_team: str
    bowling_team: str
    striker: str
    non_striker: str
    bowler: str
    runs_off_bat: int = 0
    extras: int = 0
    wides: int = 0
    noballs: int = 0
    byes: int = 0
    legbyes: int = 0
    penalty: int = 0
    wicket_type: Optional[str] = None
    player_dismissed: Optional[str] = None
    fielder: Optional[str] = None


class TeamStats(BaseModel):
    team: str
    matches_played: int
    wins: int
    losses: int
    win_percentage: float
    titles: int
    avg_score: float
    highest_score: int
    lowest_score: int


class PlayerStats(BaseModel):
    name: str
    team: str
    role: str
    matches: int
    runs: int
    wickets: int
    average: float
    strike_rate: float
    economy: Optional[float] = None
    fifties: int = 0
    hundreds: int = 0


class VenueStats(BaseModel):
    venue: str
    city: Optional[str] = None
    matches_played: int
    avg_first_innings_score: float
    avg_second_innings_score: float
    bat_first_wins: int
    field_first_wins: int
    highest_score: int
    lowest_score: int
