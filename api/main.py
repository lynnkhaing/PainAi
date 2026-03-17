"""
FastAPI server for the Nemotron agent. Frontend calls /chat/stream and /health.
"""
import json
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional

# Import from project root (run with: uvicorn api.main:app --reload)
import sys
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Load .env so NVIDIA_API_KEY is set before any agent code runs
import os
from dotenv import load_dotenv
for env_path in [PROJECT_ROOT / ".env", Path.cwd() / ".env"]:
    if env_path.exists():
        load_dotenv(env_path)
# If key still missing (e.g. uvicorn worker cwd), read .env file directly
if not os.environ.get("NVIDIA_API_KEY"):
    for env_path in [PROJECT_ROOT / ".env", Path.cwd() / ".env"]:
        if env_path.exists():
            try:
                with open(env_path, "r") as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith("#") and "=" in line:
                            k, _, v = line.partition("=")
                            if k.strip() == "NVIDIA_API_KEY":
                                os.environ["NVIDIA_API_KEY"] = v.strip().strip('"').strip("'")
                                break
            except Exception:
                pass
            if os.environ.get("NVIDIA_API_KEY"):
                break

from agent.react import run_agent_stream
from agent.pipeline import run_insight_pipeline, run_insight_pipeline_with_steps


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


app = FastAPI(title="Shortest Hack – Nemotron Agent", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Frontend can be on any origin (Vercel, localhost, etc.)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str
    history: Optional[list[dict]] = None  # optional: [{"role":"user","content":"..."}, ...]


class AnalyzeRequest(BaseModel):
    topic: str  # e.g. "college students", "commuters", "healthcare paperwork"


# Serve Customer Insight Agent frontend
FRONTEND_DIR = PROJECT_ROOT / "frontend"
if FRONTEND_DIR.is_dir():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")

    @app.get("/")
    def index():
        index_path = FRONTEND_DIR / "index.html"
        if index_path.is_file():
            return FileResponse(index_path)
        return {"message": "Shortest Hack API", "docs": "/docs"}

    @app.get("/app")
    def app_redirect():
        from fastapi.responses import RedirectResponse
        return RedirectResponse("/")
else:
    @app.get("/")
    def index():
        return {"message": "Shortest Hack API", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok", "service": "nemotron-agent"}


def _ensure_nvidia_key():
    """Set NVIDIA_API_KEY in os.environ from PROJECT_ROOT/.env if not set (so chat works in uvicorn worker)."""
    if os.environ.get("NVIDIA_API_KEY"):
        return
    env_file = PROJECT_ROOT / ".env"
    if not env_file.is_file():
        return
    try:
        with open(env_file, "r") as f:
            for line in f:
                line = line.strip()
                if line.startswith("NVIDIA_API_KEY="):
                    v = line.split("=", 1)[1].strip().strip('"').strip("'")
                    if v:
                        os.environ["NVIDIA_API_KEY"] = v
                    return
    except Exception:
        pass


@app.get("/env-check")
def env_check():
    """Debug: is .env found and is NVIDIA_API_KEY set? (does not reveal the key)"""
    _ensure_nvidia_key()
    env_file = PROJECT_ROOT / ".env"
    return {
        "env_file_path": str(env_file),
        "env_file_exists": env_file.is_file(),
        "NVIDIA_API_KEY_set": bool(os.environ.get("NVIDIA_API_KEY")),
    }


def _run_chat_stream(message: str, history=None):
    """Wrapper to catch missing API key and other runtime errors."""
    _ensure_nvidia_key()
    try:
        for chunk in run_agent_stream(message, history):
            yield chunk
    except RuntimeError as e:
        if "NVIDIA_API_KEY" in str(e):
            yield {"type": "error", "message": "NVIDIA_API_KEY not set. Add it to .env or export it."}
        else:
            raise


@app.post("/chat/stream")
def chat_stream(request: ChatRequest):
    """
    Stream agent response: reasoning + content + optional tool_use.
    Each line is a JSON object: {"type":"reasoning"|"content"|"tool_use", ...}
    """
    def generate():
        for chunk in _run_chat_stream(request.message, request.history):
            yield json.dumps(chunk) + "\n"
    return StreamingResponse(
        generate(),
        media_type="application/x-ndjson",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.post("/chat")
def chat(request: ChatRequest):
    """Non-streaming: collect full response (reasoning + content) and return once done."""
    _ensure_nvidia_key()
    reasoning_parts = []
    content_parts = []
    try:
        for chunk in run_agent_stream(request.message, request.history):
            if chunk.get("type") == "reasoning":
                reasoning_parts.append(chunk.get("text", ""))
            elif chunk.get("type") == "content":
                content_parts.append(chunk.get("text", ""))
            elif chunk.get("type") == "error":
                from fastapi.responses import JSONResponse
                return JSONResponse(
                    status_code=503,
                    content={"error": chunk.get("message", "Agent error")},
                )
        return {
            "reasoning": "".join(reasoning_parts),
            "content": "".join(content_parts),
        }
    except RuntimeError as e:
        if "NVIDIA_API_KEY" in str(e):
            from fastapi.responses import JSONResponse
            return JSONResponse(
                status_code=503,
                content={"error": "NVIDIA_API_KEY not set. Add it to .env or export it."},
            )
        raise


# -----------------------------------------------------------------------------
# InsightFlow: Customer Insight Agent pipeline
# -----------------------------------------------------------------------------

@app.post("/analyze")
def analyze(request: AnalyzeRequest):
    """
    Run 4-agent pipeline: Scout → Extractor → Cluster → Opportunity.
    Returns: complaints_found, clusters, top_recommendation, agent_steps.
    """
    _ensure_nvidia_key()
    try:
        result = run_insight_pipeline(request.topic)
        return result
    except RuntimeError as e:
        if "NVIDIA_API_KEY" in str(e):
            from fastapi.responses import JSONResponse
            return JSONResponse(
                status_code=503,
                content={"error": "NVIDIA_API_KEY not set. Add it to .env or export it."},
            )
        raise


@app.post("/analyze/stream")
def analyze_stream(request: AnalyzeRequest):
    """
    Same as /analyze but streams agent step updates (NDJSON), then final result.
    Lines: {"type":"step","agent":"Scout","status":"..."} then {"type":"result","data":{...}}
    """
    def generate():
        _ensure_nvidia_key()
        try:
            for chunk in run_insight_pipeline_with_steps(request.topic):
                yield json.dumps(chunk) + "\n"
        except RuntimeError as e:
            if "NVIDIA_API_KEY" in str(e):
                yield json.dumps({"type": "error", "message": "NVIDIA_API_KEY not set."}) + "\n"
            else:
                raise
    return StreamingResponse(
        generate(),
        media_type="application/x-ndjson",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
