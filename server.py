# backend/server.py
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import uvicorn
import requests
import os

from .llm import ask_llm
from .config import OLLAMA_URL, LLM_MODEL
from .commands import run_safe_command
from .memory import save_interaction

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="ui"), name="static")


@app.get("/")
def serve_index():
    return FileResponse("ui/index.html")


@app.get("/api/status")
def status():
    try:
        r = requests.get(OLLAMA_URL.replace("/generate", "/tags"), timeout=3)
        ok = (r.status_code == 200)
    except Exception:
        ok = False

    return {
        "model": LLM_MODEL,
        "connected": ok,
    }


@app.post("/api/ask")
async def ask(payload: dict):
    message = payload.get("message", "")
    use_memory = bool(payload.get("memory", False))
    reply = ask_llm(message, use_memory=use_memory)

    if payload.get("memory", False):
        save_interaction(message, reply)

    return {"reply": reply}


@app.post("/api/command")
async def command(payload: dict):
    key = payload.get("key", "")
    result = run_safe_command(key)
    return {"result": result}


@app.post("/api/clipboard")
async def from_clipboard(payload: dict):
    """
    Payload: { "text": "copied text" , "mode": "summarize" | "explain" | "improve" }
    """
    text = payload.get("text", "")
    mode = payload.get("mode", "summarize")
    if not text.strip():
        return {"reply": "[Clipboard is empty]"}

    if mode == "summarize":
        prompt = f"Summarize this text:\n\n{text}"
    elif mode == "explain":
        prompt = f"Explain this in simple terms:\n\n{text}"
    elif mode == "improve":
        prompt = f"Improve the writing of this text while keeping meaning:\n\n{text}"
    else:
        prompt = f"Help me with this clipboard content:\n\n{text}"

    reply = ask_llm(prompt, use_memory=False)
    return {"reply": reply}


@app.post("/api/voice")
async def voice_input(file: UploadFile = File(...)):
    """
    Accepts recorded audio (webm) and returns a placeholder transcript + reply.
    Replace with real STT (Vosk / Whisper.cpp) later.
    """
    audio_bytes = await file.read()

    # Placeholder response
    transcript = "[Voice captured – STT not yet configured]"
    reply = "I received your voice clip. Enable STT to transcribe."

    return {
        "transcript": transcript,
        "reply": reply
    }


if __name__ == "__main__":
    uvicorn.run("backend.server:app", host="127.0.0.1", port=8000, reload=True)
