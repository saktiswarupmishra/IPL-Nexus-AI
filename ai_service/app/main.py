"""
FastAPI Entrypoint for IPL Intelligence Hub AI Service.
Exposes endpoints for chat, NLQ, ball-by-ball commentary, and insights.
"""
from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from typing import Optional, Any
from datetime import datetime, timezone

import motor.motor_asyncio as motor
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.config import settings
from app.chatbot import get_chat_response
from app.nlq_engine import process_nlq as run_nlq
from app.commentary import generate_commentary as run_commentary
from app.insights import generate_insights as run_insights

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s  %(message)s",
)
logger = logging.getLogger("ipl_ai_api")

# Shared Database client state
db_client: motor.AsyncIOMotorClient | None = None
db: Any = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global db_client, db
    logger.info("Connecting to MongoDB at %s ...", settings.MONGODB_URI)
    db_client = motor.AsyncIOMotorClient(settings.MONGODB_URI)
    db = db_client[settings.DATABASE_NAME]
    try:
        await db.command("ping")
        logger.info("✓ MongoDB connected for AI Service")
    except Exception as exc:
        logger.error("✗ MongoDB not reachable by AI Service: %s", exc)
    
    yield
    
    if db_client:
        db_client.close()
    logger.info("AI Service shut down")


app = FastAPI(
    title="IPL Intelligence Hub - AI Service",
    version="1.0.0",
    description="Microservice providing Google Gemini and rule-based NLP features for the IPL Intelligence Hub.",
    lifespan=lifespan,
)


class ChatRequest(BaseModel):
    message: str = Field(..., description="User message to the chatbot")
    session_id: Optional[str] = Field("default", description="Conversation session ID")


class NLQRequest(BaseModel):
    query: str = Field(..., description="Natural language query about IPL stats")


class CommentaryRequest(BaseModel):
    match_id: int = Field(..., description="Match ID to generate commentary for")
    over: int = Field(..., description="Over number (0-19) to generate commentary for")


@app.post("/ai/chat")
async def chat(req: ChatRequest):
    if db is None:
        raise HTTPException(status_code=503, detail="Database connection not available")
    try:
        response = await get_chat_response(req.message, req.session_id or "default", db)
        return {"response": response, "session_id": req.session_id, "source": "ai_service"}
    except Exception as e:
        logger.error("Chat processing failed: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/ai/nlq")
async def nlq(req: NLQRequest):
    if db is None:
        raise HTTPException(status_code=530, detail="Database connection not available")
    try:
        result = await run_nlq(req.query, db)
        return result
    except Exception as e:
        logger.error("NLQ processing failed: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/ai/commentary")
async def commentary(req: CommentaryRequest):
    if db is None:
        raise HTTPException(status_code=530, detail="Database connection not available")
    try:
        result = await run_commentary(req.match_id, req.over, db)
        return result
    except Exception as e:
        logger.error("Commentary generation failed: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/ai/insights")
async def insights():
    if db is None:
        raise HTTPException(status_code=530, detail="Database connection not available")
    try:
        results = await run_insights(db)
        return {"insights": results, "generated_at": datetime.now(timezone.utc).isoformat()}
    except Exception as e:
        logger.error("Insights generation failed: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
async def health():
    if db_client is not None:
        try:
            await db.command("ping")
            return {"status": "healthy", "database": "connected"}
        except Exception:
            return {"status": "degraded", "database": "disconnected"}
    return {"status": "unhealthy", "database": "not_configured"}
