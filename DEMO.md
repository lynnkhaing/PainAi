# InsightFlow – Demo & Pitch (Person 3)

## 3-minute gist (judge presentation)

**0:00–0:25 — Hook**  
“We’re [names]. We built a **Customer Insight Agent** — a multi-agent system that turns messy customer complaints into ranked product opportunities. In three minutes we’ll show you the problem, the demo, and why it matters.”

**0:25–0:50 — Problem**  
“Teams still guess what users need. They read Reddit, support tickets, and reviews by hand. It’s slow and inconsistent. Our system automates that: you give a topic, four AI agents run in sequence, and you get complaints, pain points, themes, and a top opportunity with evidence.”

**0:50–1:35 — Live demo**  
“Here’s the UI. I type a topic — e.g. **college students** — and click **Run Analysis**.”  
[Narrate as steps appear:] “Scout Agent finds complaints… Extractor Agent pulls out pain points… Cluster Agent groups themes… Opportunity Agent ranks solutions.”  
“At the end you see complaint feed, pain points, theme tags, and our **top recommendation** — e.g. an AI that explains financial aid in plain language. All from complaint data, no guessing.”

**1:35–2:20 — Tech + Nemotron**  
“Under the hood we use **NVIDIA Nemotron** for each agent. The pipeline is Scout → Extractor → Cluster → Opportunity; each step is a Nemotron call with tuned prompts. We’re not just prompting once — we’re running a real multi-step, agentic workflow. The frontend streams agent status so you see the pipeline in real time.”

**2:20–2:55 — Who it’s for + close**  
“This is for founders validating ideas, product teams prioritizing features, and researchers spotting emerging problems. Instead of guessing what users need, you get structured, evidence-backed opportunities in one run.”  
“We’re [team name]. Thanks.”

**2:55–3:00 — Buffer**  
Leave a few seconds for “Any questions?” or a one-line reminder: “Demo is at [URL or table] if you want to try it.”

---

## One-line pitch

> We built **InsightFlow**, a multi-agent customer insight system. Instead of guessing what users need, it analyzes complaint data, extracts recurring pain points, clusters them into themes, and turns them into ranked product opportunities.

---

## 45-second pitch script (use almost verbatim)

“We built InsightFlow, a multi-agent customer insight system.

Instead of guessing what users need, it analyzes complaint data, extracts recurring pain points, clusters them into themes, and turns them into ranked product opportunities.

In our demo, the **Scout Agent** gathers complaints from our dataset, the **Extractor Agent** identifies pain points, the **Cluster Agent** groups them into themes, and the **Opportunity Agent** proposes solutions and picks the top recommendation.

This helps founders, product teams, and researchers discover real user needs faster.”

---

## Demo flow (live)

1. Open the app.
2. Say: “We built a multi-agent customer insight system.”
3. Type in the topic box: **college students**
4. Click **Run Analysis**.
5. Narrate as each step appears: “Scout Agent is collecting complaints… Extractor Agent is identifying pain points… Cluster Agent is grouping themes… Opportunity Agent is ranking solutions.”
6. Show the 3 cluster cards, then highlight the **Top Opportunity** card.
7. End with: “Instead of guessing what users need, this system turns messy complaints into structured opportunities.”

---

## Where to tune (Person 3)

| What | File | What to change |
|------|------|----------------|
| Complaint snippets | `data/complaints.json` | Add more `{"topic": "college_students", "text": "..."}` (or `commuters`, `healthcare_paperwork`). |
| Extractor prompt | `agent/pipeline.py` | `EXTRACTOR_SYSTEM` – how pain points are phrased. |
| Cluster prompt | `agent/pipeline.py` | `CLUSTER_SYSTEM` – number of clusters, format. |
| Opportunity prompt | `agent/pipeline.py` | `OPPORTUNITY_SYSTEM` – how solutions and TOP RECOMMENDATION are written. |

---

## Suggested cluster card format (frontend)

For each cluster, display:

- **Theme:** [cluster.theme]
- **Evidence:** [cluster.evidence joined or first item]
- **Affected users:** (optional – can be in opportunity text)
- **Opportunity:** (from opportunities_raw or parsed – see `top_recommendation` for the top one)

Final card:

- **Top Opportunity:** [top_recommendation.top_opportunity]
- **Why:** [top_recommendation.reason]

---

## Fallback if backend is slow or down

Use **mocked output** for one topic:

- User enters “college students”.
- UI shows the 4 agent steps (animated or timed).
- Then show hardcoded clusters and a single “StudentAid Clear – AI that explains financial aid in plain language” as top opportunity.

That still demonstrates the workflow and is better than a broken live call.
