"""
InsightFlow pipeline: Scout → Extractor → Cluster → Opportunity.
Uses Nemotron for each agent step. Person 3 can tune prompts in PROMPTS below.
"""
import json
import os
import re
from typing import Any, Dict, List, Optional

from agent.nemotron_client import chat_completion

# -----------------------------------------------------------------------------
# Data: complaint dataset path (Person 3 adds more in data/complaints.json)
# -----------------------------------------------------------------------------
DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
COMPLAINTS_PATH = os.path.join(DATA_DIR, "complaints.json")

# Topic normalization: frontend "college students" -> "college_students"
TOPIC_MAP = {
    "college students": "college_students",
    "college": "college_students",
    "students": "college_students",
    "commuters": "commuters",
    "commuter": "commuters",
    "healthcare": "healthcare_paperwork",
    "healthcare paperwork": "healthcare_paperwork",
    "medicaid": "healthcare_paperwork",
    "medi-cal": "healthcare_paperwork",
}


def _load_complaints() -> List[Dict[str, str]]:
    if not os.path.isfile(COMPLAINTS_PATH):
        return []
    with open(COMPLAINTS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def _normalize_topic(topic: str) -> str:
    t = topic.strip().lower()
    return TOPIC_MAP.get(t, t.replace(" ", "_"))


# -----------------------------------------------------------------------------
# Prompts (Person 3: tune these for better output)
# -----------------------------------------------------------------------------
EXTRACTOR_SYSTEM = """You extract the main user pain point from each complaint in one short phrase (3-8 words).
Output a numbered list only. One pain point per line. No extra explanation."""

CLUSTER_SYSTEM = """You group pain points into exactly 3 themes. For each theme:
- Label: short theme name (2-5 words)
- Pain points: list the relevant pain point numbers or phrases from the input
- Evidence: 1-2 example complaint phrases that fit this theme
Output in this exact format for each cluster:
Cluster 1: [Label]
Pain points: [list]
Evidence: [examples]

Cluster 2: ...
Cluster 3: ..."""

OPPORTUNITY_SYSTEM = """You propose product opportunities from complaint clusters. For each cluster:
- Opportunity: one concrete product/solution idea (one sentence)
- Target users: who benefits most
- Why it matters: one sentence impact

Then pick the TOP opportunity overall and say:
TOP RECOMMENDATION: [product name or one-line idea]
Reason: [one sentence]

Keep each part brief. Use the exact labels "Cluster 1", "Cluster 2", "Cluster 3", "TOP RECOMMENDATION", "Reason"."""


def run_scout(topic: str) -> List[str]:
    """Scout Agent: select complaints from dataset that match the topic."""
    key = _normalize_topic(topic)
    all_complaints = _load_complaints()
    # Match topic key or substring in topic
    selected = [
        c["text"] for c in all_complaints
        if c.get("topic", "").lower() == key or key in c.get("topic", "").lower()
    ]
    if not selected:
        # Fallback: return all and let model handle
        selected = [c["text"] for c in all_complaints[:15]]
    return selected[:15]  # cap for demo


def run_extractor(complaints: List[str]) -> str:
    """Extractor Agent: Nemotron extracts pain points from complaint list."""
    blob = "\n".join("%d. %s" % (i + 1, c) for i, c in enumerate(complaints))
    out = chat_completion([
        {"role": "system", "content": EXTRACTOR_SYSTEM},
        {"role": "user", "content": "Extract pain points from these complaints:\n\n" + blob},
    ], max_tokens=512)
    return out


def run_cluster(pain_points_text: str) -> str:
    """Cluster Agent: Nemotron groups pain points into 3 themes."""
    out = chat_completion([
        {"role": "system", "content": CLUSTER_SYSTEM},
        {"role": "user", "content": "Group these pain points into 3 themes:\n\n" + pain_points_text},
    ], max_tokens=1024)
    return out


def run_opportunity(cluster_text: str) -> str:
    """Opportunity Agent: Nemotron proposes solutions and top recommendation."""
    out = chat_completion([
        {"role": "system", "content": OPPORTUNITY_SYSTEM},
        {"role": "user", "content": "Propose product opportunities and a top recommendation:\n\n" + cluster_text},
    ], max_tokens=1024)
    return out


def _parse_clusters(raw: str) -> List[Dict[str, Any]]:
    """Light parse of cluster output into list of dicts for frontend."""
    clusters = []
    block = re.split(r"\n*Cluster \d+:", raw, flags=re.IGNORECASE)
    for i, b in enumerate(block[1:4]):  # up to 3
        b = b.strip()
        lines = [l.strip() for l in b.split("\n") if l.strip()]
        label = lines[0].strip(":").strip() if lines else "Theme %d" % (i + 1)
        pain_points = []
        evidence = []
        for l in lines[1:]:
            if l.lower().startswith("pain points"):
                pain_points.append(l.replace("Pain points:", "").strip())
            elif l.lower().startswith("evidence"):
                evidence.append(l.replace("Evidence:", "").strip())
        clusters.append({
            "theme": label,
            "pain_points": pain_points or [b[:200]],
            "evidence": evidence or [b[:200]],
        })
    return clusters


def _parse_opportunity(raw: str) -> Dict[str, Any]:
    """Extract TOP RECOMMENDATION and Reason for frontend."""
    top = ""
    reason = ""
    for line in raw.split("\n"):
        if "TOP RECOMMENDATION" in line.upper():
            top = line.split(":", 1)[-1].strip()
        elif line.strip().lower().startswith("reason"):
            reason = line.split(":", 1)[-1].strip()
    return {"top_opportunity": top or raw[:200], "reason": reason}


def run_insight_pipeline(topic: str) -> Dict[str, Any]:
    """
    Run full pipeline: Scout → Extractor → Cluster → Opportunity.
    Returns structured result for frontend.
    """
    # 1. Scout
    complaints = run_scout(topic)
    if not complaints:
        return {
            "topic": topic,
            "complaints_found": [],
            "clusters": [],
            "opportunities": "",
            "top_recommendation": {"top_opportunity": "No complaints found for this topic.", "reason": ""},
            "agent_steps": [{"agent": "Scout", "status": "No data"}],
        }

    # 2. Extractor
    pain_points = run_extractor(complaints)

    # 3. Cluster
    cluster_text = run_cluster(pain_points)
    clusters = _parse_clusters(cluster_text)

    # 4. Opportunity
    opportunity_text = run_opportunity(cluster_text)
    top_rec = _parse_opportunity(opportunity_text)

    return {
        "topic": topic,
        "complaints_found": complaints,
        "pain_points_raw": pain_points,
        "clusters": clusters,
        "opportunities_raw": opportunity_text,
        "top_recommendation": top_rec,
        "agent_steps": [
            {"agent": "Scout", "status": "Collected %d complaints" % len(complaints)},
            {"agent": "Extractor", "status": "Identified pain points"},
            {"agent": "Cluster", "status": "Grouped into %d themes" % len(clusters)},
            {"agent": "Opportunity", "status": "Ranked solutions"},
        ],
    }


def run_insight_pipeline_with_steps(topic: str):
    """
    Same as run_insight_pipeline but yields agent step updates for streaming UI.
    Yields: {"type": "step", "agent": "Scout", "status": "..."} then {"type": "result", "data": {...}}
    """
    complaints = run_scout(topic)
    yield {"type": "step", "agent": "Scout", "status": "Collected %d complaints" % len(complaints)}

    if not complaints:
        yield {"type": "result", "data": {
            "topic": topic,
            "complaints_found": [],
            "clusters": [],
            "opportunities_raw": "",
            "top_recommendation": {"top_opportunity": "No complaints found.", "reason": ""},
            "agent_steps": [{"agent": "Scout", "status": "No data"}],
        }}
        return

    pain_points = run_extractor(complaints)
    yield {"type": "step", "agent": "Extractor", "status": "Identified pain points"}

    cluster_text = run_cluster(pain_points)
    clusters = _parse_clusters(cluster_text)
    yield {"type": "step", "agent": "Cluster", "status": "Grouped into %d themes" % len(clusters)}

    opportunity_text = run_opportunity(cluster_text)
    top_rec = _parse_opportunity(opportunity_text)
    yield {"type": "step", "agent": "Opportunity", "status": "Ranked solutions"}

    yield {"type": "result", "data": {
        "topic": topic,
        "complaints_found": complaints,
        "pain_points_raw": pain_points,
        "clusters": clusters,
        "opportunities_raw": opportunity_text,
        "top_recommendation": top_rec,
        "agent_steps": [
            {"agent": "Scout", "status": "Collected %d complaints" % len(complaints)},
            {"agent": "Extractor", "status": "Identified pain points"},
            {"agent": "Cluster", "status": "Grouped into %d themes" % len(clusters)},
            {"agent": "Opportunity", "status": "Ranked solutions"},
        ],
    }}
