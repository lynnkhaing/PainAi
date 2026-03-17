"""
Run Nemotron with /think and streaming (reasoning + content). Uses .env for API key.
Usage: python3 run_nemotron_direct.py   [run from project root]
"""
import os
from dotenv import load_dotenv
from openai import OpenAI

# Load .env from this file's directory (project root)
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

client = OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key=os.environ.get("NVIDIA_API_KEY", ""),
)

if not client.api_key:
    raise SystemExit("Set NVIDIA_API_KEY in .env or export it")

completion = client.chat.completions.create(
    model="nvidia/nvidia-nemotron-nano-9b-v2",
    messages=[{"role": "system", "content": "/think"}, {"role": "user", "content": "What time is it?"}],
    temperature=0.6,
    top_p=0.95,
    max_tokens=2048,
    frequency_penalty=0,
    presence_penalty=0,
    stream=True,
    extra_body={
        "min_thinking_tokens": 1024,
        "max_thinking_tokens": 2048,
    },
)

for chunk in completion:
    reasoning = getattr(chunk.choices[0].delta, "reasoning_content", None)
    if reasoning:
        print(reasoning, end="")
    if chunk.choices[0].delta.content is not None:
        print(chunk.choices[0].delta.content, end="")
print()
