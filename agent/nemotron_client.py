"""
NVIDIA Nemotron client with streaming and extended thinking (/think).
"""
import os
from typing import Optional

from dotenv import load_dotenv
from openai import OpenAI

# Absolute path to .env (project root) so it works regardless of process cwd
_load_env_path = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".env"))
load_dotenv(_load_env_path)

BASE_URL = "https://integrate.api.nvidia.com/v1"
MODEL = "nvidia/nvidia-nemotron-nano-9b-v2"


def _read_key_from_env_file(path):
    """Read NVIDIA_API_KEY from .env file directly (fallback when process env is empty)."""
    try:
        with open(path, "r") as f:
            for line in f:
                line = line.strip()
                if line.startswith("NVIDIA_API_KEY="):
                    v = line.split("=", 1)[1].strip().strip('"').strip("'")
                    if v:
                        return v
    except Exception:
        pass
    return ""


def get_client() -> OpenAI:
    key = os.environ.get("NVIDIA_API_KEY", "").strip()
    if not key and os.path.isfile(_load_env_path):
        load_dotenv(_load_env_path)
        key = os.environ.get("NVIDIA_API_KEY", "").strip()
    if not key and os.path.isfile(_load_env_path):
        key = _read_key_from_env_file(_load_env_path)
        if key:
            os.environ["NVIDIA_API_KEY"] = key
    if not key:
        raise RuntimeError("Set NVIDIA_API_KEY in your environment or in .env at " + str(_load_env_path))
    return OpenAI(base_url=BASE_URL, api_key=key)


def stream_chat(messages: list[dict], extra_body: Optional[dict] = None):
    """
    Stream chat completion; yields (reasoning_chunk, content_chunk) where either can be None.
    """
    client = get_client()
    body = {
        "model": MODEL,
        "messages": messages,
        "temperature": 0.6,
        "top_p": 0.95,
        "max_tokens": 2048,
        "stream": True,
        "extra_body": {
            "min_thinking_tokens": 256,
            "max_thinking_tokens": 2048,
        },
    }
    if extra_body:
        body["extra_body"].update(extra_body)
    stream = client.chat.completions.create(**body)
    for chunk in stream:
        reasoning = getattr(chunk.choices[0].delta, "reasoning_content", None)
        content = chunk.choices[0].delta.content if chunk.choices[0].delta.content else None
        yield (reasoning, content)


def chat_completion(messages: list[dict], max_tokens: int = 1024) -> str:
    """
    Non-streaming completion. Returns full assistant content. Use for pipeline steps.
    """
    client = get_client()
    body = {
        "model": MODEL,
        "messages": messages,
        "temperature": 0.5,
        "top_p": 0.9,
        "max_tokens": max_tokens,
        "stream": False,
        "extra_body": {
            "min_thinking_tokens": 128,
            "max_thinking_tokens": 512,
        },
    }
    r = client.chat.completions.create(**body)
    return (r.choices[0].message.content or "").strip()
