# Agents for Impact – Hackathon Checklist

Quick reference from [shortesthack.com](https://www.shortesthack.com) so your project stays eligible and scores well.

---

## Prize eligibility

- **Must use NVIDIA Nemotron** (e.g. `nvidia-nemotron-nano-9b-v2`, `llama-3.3-nemotron-super-49b-v1.5`).
- **Must use NVIDIA endpoints** – e.g. [build.nvidia.com/models](https://build.nvidia.com/models) (View Code → get API usage).
- **Innovation and impact required** – simple prompting is not enough.
- **Agentic workflows** – focus on RAG, code generation, or other advanced agent use cases. Judges care about **workflow and Nemotron integration**, not UI complexity.

---

## What judges score (1–5)

| Criterion | What they look for |
|-----------|----------------------|
| **Creativity** | Originality and innovative problem-solving. |
| **Functionality** | Working prototype, solid demo, stable integration of your stack. |
| **Scope of Completion** | Completeness, polish, clear and smooth workflow. |
| **Presentation** | Clear, engaging pitch: use case, technical depth, impact. |
| **Use of NVIDIA Tools** | Effective, impactful use of NVIDIA NIMs, SDKs, libraries. |
| **Use of NVIDIA Nemotron** | Strong use of Nemotron for **reasoning and agentic behavior**. |

**Pro tip:** In your demo, **show the agent’s decision-making** – let judges see it thinking, planning, and acting.

---

## What Nemotron is best for

- **Reasoning and multi-step problem-solving**
- **Function calling** (tools, APIs)
- **Autonomous decisions** inside agent workflows
- **RAG** (when and what to retrieve)
- **Multi-agent orchestration**

**Ideal project types:** Multi-agent systems, agentic RAG, ReAct (Reason → Act → Observe), tool-calling apps, multi-modal agents.

---

## Submission

- **Pencils down** at end of 2 hours → submit via the hackathon form: **Submit Your Project**.
- **~3 minutes** to present when judges come by (stay on time).
- **Top 5** get a 3-minute final presentation; winners chosen from those.

---

## Suggested next steps from your current script

You already have Nemotron (`nvidia-nemotron-nano-9b-v2`) with extended thinking. To align with judging:

1. **Add an agentic workflow** – e.g. RAG (retrieve → reason → answer), or a simple ReAct loop (reason → call a tool → observe → repeat).
2. **Use tools** – Nemotron function/tool calling with at least one external API or tool so the agent “acts,” not only chats.
3. **Show reasoning in the demo** – your script already streams `reasoning_content`; keep that visible in the UI so judges see “thinking.”
4. **Optional:** Use **LangGraph** (or similar) for multi-step orchestration – matches the “Report Generator” and “Agentic RAG” tutorials mentioned on the Nemotron tab.

Tutorials referenced on the site: **Report Generator AI Agent** (LangGraph), **Agentic RAG with NVIDIA Nemotron** – good templates for structure.
