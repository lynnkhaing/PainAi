"""
Simple ReAct-style loop: Nemotron reasons, optionally calls a tool, we inject result and stream again.
Shows judges: reasoning -> (optional) action -> observation -> answer.
"""
import re
from typing import List, Optional, Tuple
from agent.nemotron_client import stream_chat
from agent.tools import TOOLS, run_tool

SYSTEM_PROMPT = """You are a helpful AI agent with access to tools. You can reason step by step.

When you need to use a tool, output exactly one line in this format:
USE_TOOL: tool_name|argument

Available tools:
- get_current_time: no argument (use empty after the pipe). Use when the user asks for time/date.
- query_knowledge: one argument = search question. Use when the user asks about something that might be in our knowledge base.

After receiving a tool result, use it to answer the user. Do not output USE_TOOL again unless you need another tool.
Be concise in your final answer. Show your reasoning first, then act if needed."""


def _parse_tool_use(text: str) -> Optional[Tuple[str, str]]:
    """Extract USE_TOOL: name|arg from the last line that contains it."""
    for line in reversed(text.strip().split("\n")):
        m = re.match(r"USE_TOOL:\s*(\w+)\|(.*)", line.strip())
        if m:
            return m.group(1).strip(), m.group(2).strip()
    return None


def run_agent_stream(user_message: str, history: Optional[List[dict]] = None):
    """
    Run the agent with optional tool use. Yields dicts:
      {"type": "reasoning", "text": "..."}
      {"type": "content", "text": "..."}
      {"type": "tool_use", "name": "...", "arg": "...", "result": "..."}
    """
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    if history:
        messages.extend(history)
    messages.append({"role": "user", "content": user_message})

    full_reply = ""
    for reasoning, content in stream_chat(messages):
        if reasoning:
            yield {"type": "reasoning", "text": reasoning}
        if content:
            full_reply += content
            yield {"type": "content", "text": content}

    tool_use = _parse_tool_use(full_reply)
    if not tool_use:
        return

    tool_name, tool_arg = tool_use
    result = run_tool(tool_name, tool_arg)
    yield {"type": "tool_use", "name": tool_name, "arg": tool_arg, "result": result}

    # Second round: inject tool result and stream final answer
    messages.append({"role": "assistant", "content": full_reply})
    messages.append({"role": "user", "content": f"[Tool result for {tool_name}]: {result}"})
    for reasoning, content in stream_chat(messages):
        if reasoning:
            yield {"type": "reasoning", "text": reasoning}
        if content:
            yield {"type": "content", "text": content}
