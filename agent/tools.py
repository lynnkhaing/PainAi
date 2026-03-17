"""
Tools the agent can use. Data person: add knowledge in data/ and new tools here.
"""
import os
from datetime import datetime, timezone

# -----------------------------------------------------------------------------
# Data person: put your knowledge files in data/ (e.g. data/knowledge.txt).
# Each line or paragraph can be a "chunk"; we do simple keyword search for demo.
# For production RAG, replace this with vector search (e.g. embeddings + Pinecone).
# -----------------------------------------------------------------------------
DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
KNOWLEDGE_FILE = os.path.join(DATA_DIR, "knowledge.txt")


def get_current_time() -> str:
    """Return current UTC time. No arguments."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def query_knowledge(question: str) -> str:
    """
    Search the knowledge base for relevant info. Data person: edit data/knowledge.txt.
    question: natural language question or keywords.
    """
    if not os.path.isfile(KNOWLEDGE_FILE):
        return "(No knowledge file found. Data person: add data/knowledge.txt with your content.)"
    with open(KNOWLEDGE_FILE, "r", encoding="utf-8", errors="ignore") as f:
        text = f.read()
    # Simple keyword search: look for lines containing any word from the question
    words = set(w.lower() for w in question.split() if len(w) > 2)
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    if not words:
        return text[:1500] if len(text) > 1500 else text  # return first chunk
    relevant = []
    for line in lines:
        low = line.lower()
        if any(w in low for w in words):
            relevant.append(line)
    if not relevant:
        return "(No matching snippets. Data person: add more content to data/knowledge.txt or try different keywords.)"
    return "\n".join(relevant[:20])  # cap 20 lines


# Registry for the agent: name -> (function, description for the model)
TOOLS = {
    "get_current_time": (
        get_current_time,
        "Get the current date and time in UTC. No arguments.",
    ),
    "query_knowledge": (
        query_knowledge,
        "Search the knowledge base for facts. Argument: question (string). Use this when the user asks about something that might be in our docs.",
    ),
}


def run_tool(name: str, arg: str) -> str:
    """Execute a tool by name with one string argument. Returns result as string."""
    if name not in TOOLS:
        return f"(Unknown tool: {name})"
    fn, _ = TOOLS[name]
    try:
        if name == "get_current_time":
            return fn()
        return fn(arg)
    except Exception as e:
        return f"(Tool error: {e})"
