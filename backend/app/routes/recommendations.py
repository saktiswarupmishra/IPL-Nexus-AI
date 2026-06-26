"""
IPL Intelligence Hub - Recommendation Routes
"""
from fastapi import APIRouter, HTTPException
from app.models.prediction import FantasyXIRequest, SimilarPlayerRequest

router = APIRouter(prefix="/api/recommend", tags=["Recommendations"])


@router.post("/fantasy-xi")
async def fantasy_xi(req: FantasyXIRequest):
    try:
        from app.services.recommendation_service import get_fantasy_xi
        return await get_fantasy_xi(req)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/captain")
async def captain(req: FantasyXIRequest):
    try:
        from app.services.recommendation_service import get_captain_pick
        return await get_captain_pick(req)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/vice-captain")
async def vice_captain(req: FantasyXIRequest):
    try:
        from app.services.recommendation_service import get_vice_captain_pick
        return await get_vice_captain_pick(req)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/similar-players/{player_name}")
async def similar_players(player_name: str, top_n: int = 5):
    try:
        from app.services.recommendation_service import get_similar_players
        return await get_similar_players(player_name, top_n)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
