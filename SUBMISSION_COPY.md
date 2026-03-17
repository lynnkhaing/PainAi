# Agents for Impact SJSU – Submission Copy (PainAi / 4 Leaf Clover)

Copy each block into the Airtable form. Replace team member names/emails with your real info.

---

## Project Description*

```
PainAi is a multi-agent Customer Insight Agent that turns customer complaints into ranked product opportunities. Instead of manually reading Reddit, support tickets, and reviews, users enter a topic (e.g., "college students" or "food delivery apps"). Four AI agents run in sequence: Scout Agent gathers complaints from our dataset, Extractor Agent identifies pain points, Cluster Agent groups them into themes, and Opportunity Agent proposes and ranks solutions. The result is a structured report with complaint feed, pain points, theme clusters, and a top recommendation with evidence—so founders, product teams, and researchers can discover real user needs faster without guessing.
```

---

## List Team Members Names and Emails*

```
[Replace with your team. Example format:]
Jane Doe – jane@example.com
John Smith – john@example.com
Alex Chen – alex@example.com
```

---

## Tools Used*

```
We used the NVIDIA AI ecosystem as follows:

• NVIDIA Nemotron: We use the nvidia/nvidia-nemotron-nano-9b-v2 model for all four agents in our pipeline (Scout → Extractor → Cluster → Opportunity). Each agent step is a Nemotron completion with custom prompts for complaint extraction, clustering, and opportunity generation.

• NVIDIA API (NIM): We call the NVIDIA API at https://integrate.api.nvidia.com/v1 for chat completions. Our backend uses the OpenAI-compatible client with base_url pointing to this endpoint and streams responses for the Extractor, Cluster, and Opportunity agents.

• Agentic workflow: The pipeline demonstrates multi-step reasoning and agent orchestration—each agent consumes the previous step’s output and produces structured results. The frontend displays agent status in real time and shows the final ranked opportunities and top recommendation, highlighting Nemotron’s use for reasoning and decision-making.
```

---

## Short version (if character limit)

**Project Description (short):**  
Multi-agent system that turns customer complaints into ranked product opportunities. User enters a topic; four Nemotron-powered agents (Scout → Extractor → Cluster → Opportunity) produce complaint feed, pain points, themes, and a top recommendation with evidence.

**Tools Used (short):**  
NVIDIA Nemotron (nvidia-nemotron-nano-9b-v2) via NVIDIA API at integrate.api.nvidia.com for all four pipeline agents. Multi-step agentic workflow with streaming and real-time status in the UI.
