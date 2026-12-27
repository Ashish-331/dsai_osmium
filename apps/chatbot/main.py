import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from config import get_settings
from schemas.chat import ChatRequest, ChatResponse
from agent import orchestrator
from tools.club_tools import TOOL_DEFINITIONS

settings = get_settings()

app = FastAPI(
    title="DSAI Osmium - Agentic RAG Chatbot Service",
    description="FastAPI AI Microservice powered by xAI Grok API with RAG & Live MongoDB Tools.",
    version="1.0.0",
)

# CORS setup for React frontend and local dev
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {
        "service": "DSAI Agentic Chatbot",
        "status": "online",
        "model": settings.grok_model,
        "docs": "/docs",
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "environment": settings.environment,
        "has_api_key": bool(settings.xai_api_key),
    }


@app.get("/api/tools")
async def list_tools():
    """Returns available tools and their function-calling schemas."""
    return {"count": len(TOOL_DEFINITIONS), "tools": TOOL_DEFINITIONS}


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Standard synchronous chat endpoint.
    Executes ReAct tool-calling loop and returns the complete synthesized response.
    """
    if not settings.xai_api_key:
        raise HTTPException(
            status_code=500,
            detail="XAI_API_KEY is not configured in .env",
        )

    try:
        response = await orchestrator.run(
            user_message=request.message,
            history=request.history,
        )
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/chat/stream")
async def chat_stream(request: ChatRequest):
    """
    Streaming chat endpoint emitting Server-Sent Events (SSE).
    Streams tool execution events and markdown text tokens in real time.
    """
    if not settings.xai_api_key:
        raise HTTPException(
            status_code=500,
            detail="XAI_API_KEY is not configured in .env",
        )

    return StreamingResponse(
        orchestrator.stream_run(
            user_message=request.message,
            history=request.history,
        ),
        media_type="text/event-stream",
    )


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=(settings.environment == "development"),
    )
