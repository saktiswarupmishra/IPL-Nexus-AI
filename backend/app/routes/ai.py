"""
IPL Intelligence Hub - AI Routes
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

router = APIRouter(prefix="/api/ai", tags=["AI Features"])


class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None


class NLQRequest(BaseModel):
    query: str


class CommentaryRequest(BaseModel):
    match_id: int
    over: Optional[int] = None


class ReportRequest(BaseModel):
    report_type: str  # "team", "player", "season", "match"
    entity_name: str
    season: Optional[int] = None


@router.post("/chat")
async def chat(req: ChatRequest):
    try:
        from app.services.ai_service import chat_with_ai
        return await chat_with_ai(req.message, req.session_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/nlq")
async def natural_language_query(req: NLQRequest):
    try:
        from app.services.ai_service import process_nlq
        return await process_nlq(req.query)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/commentary")
async def generate_commentary(req: CommentaryRequest):
    try:
        from app.services.ai_service import generate_commentary
        return await generate_commentary(req.match_id, req.over)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/insights")
async def auto_insights():
    try:
        from app.services.ai_service import generate_insights
        return await generate_insights()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/report")
async def generate_report(req: ReportRequest):
    try:
        from app.services.ai_service import generate_pdf_report
        return await generate_pdf_report(req.report_type, req.entity_name, req.season)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
