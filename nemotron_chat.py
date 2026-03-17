"""
NVIDIA Nemotron extended-thinking chat (Agents for Impact hackathon).
Uses nvidia/nvidia-nemotron-nano-9b-v2 with reasoning via /think.
"""
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()  # loads .env from current directory (run from project root)

client = OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key=os.environ.get("NVIDIA_API_KEY", ""),
)

if not client.api_key:
    raise SystemExit("Set NVIDIA_API_KEY in your environment")

# Example: ask a question that benefits from chain-of-thought
USER_PROMPT = "What is 17 * 24? Show your reasoning step by step."

completion = client.chat.completions.create(
    model="nvidia/nvidia-nemotron-nano-9b-v2",
    messages=[
        {"role": "system", "content": "/think"},
        {"role": "user", "content": USER_PROMPT},
    ],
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

print()  # newline after stream
