# backend/llm.py
import requests
from .config import OLLAMA_URL, LLM_MODEL
from .memory import load_recent


BASE_SYSTEM_PROMPT = (
    "You are a helpful local assistant running fully offline. "
    "You can help with coding, explanation, planning and system-automation suggestions. "
    "When the user asks you to run a system command, clearly state what you intend to do; "
    "the Python backend decides whether to actually execute it."
)


def build_prompt(user_prompt: str, use_memory: bool) -> str:
    """Build a single prompt string with a bit of recent memory."""
    context = ""
    if use_memory:
        recents = load_recent(8)
        if recents:
            pieces = []
            for r in recents:
                pieces.append(f"User: {r['user']}\nAssistant: {r['assistant']}")
            context = "Here are some recent interactions for context:\n\n" + "\n\n".join(pieces) + "\n\n"

    full = (
        f"{BASE_SYSTEM_PROMPT}\n\n"
        f"{context}"
        f"User: {user_prompt}\n"
        f"Assistant:"
    )
    return full


def ask_llm(prompt: str, use_memory: bool = False) -> str:
    """
    Sends the user prompt (with optional memory context) to the local Ollama model and returns text reply.
    """
    if not prompt.strip():
        return "I didn't receive any text."

    full_prompt = build_prompt(prompt, use_memory)

    try:
        resp = requests.post(
            OLLAMA_URL,
            json={
                "model": LLM_MODEL,
                "prompt": full_prompt,
                "stream": False,
            },
            timeout=120,
        )
        resp.raise_for_status()
        data = resp.json()
        return data.get("response", "").strip() or "(No response from model.)"
    except Exception as e:
        return f"[LLM ERROR] {e}"
