# How to Connect: Frontend & Data Person

## For the frontend

### Base URL

- **Local, same machine as backend:** `http://localhost:8000`
- **Local, frontend on another device (e.g. your laptop, backend on teammate’s):** you must be on the **same Wi‑Fi/network**. Use `http://<backend-machine-IP>:8000` (e.g. `http://192.168.1.10:8000`). Run the API with `--host 0.0.0.0` so it accepts LAN connections.
- **Deployed:** Use your backend’s public URL (e.g. `https://your-app.railway.app`). No same-network requirement.

### Endpoints

| Method | Endpoint         | Purpose |
|--------|------------------|--------|
| GET    | `/health`        | Check if the backend is up. |
| POST   | `/analyze`       | **InsightFlow:** Run 4-agent pipeline (topic → complaints, clusters, top opportunity). |
| POST   | `/analyze/stream`| Same as `/analyze` but stream agent steps then final result (NDJSON). |
| POST   | `/chat/stream`   | Send a message and stream the agent’s reply (reasoning + answer). |
| POST   | `/chat`          | Send a message and get the full reply in one JSON response (no stream). |

### Request body (for `/chat` and `/chat/stream`)

```json
{
  "message": "What time is it?",
  "history": null
}
```

- `message` (string, required): The user’s latest message.
- `history` (array or null, optional): Previous turns for context. Each item: `{"role": "user" | "assistant", "content": "..."}`. Omit or `null` for a single turn.

### Streaming response (`POST /chat/stream`)

- **Content-Type:** `application/x-ndjson` (newline-delimited JSON).
- Each line is one JSON object. Possible `type` values:
  - `reasoning` – agent “thinking” (show this in the UI for judges).
  - `content` – final answer text.
  - `tool_use` – name, arg, result of a tool call (optional; you can show “Used tool: …” in the UI).

Example lines:

```json
{"type": "reasoning", "text": "The user asked for the time. I should use get_current_time.\n"}
{"type": "content", "text": "I'll check the time for you.\n"}
{"type": "tool_use", "name": "get_current_time", "arg": "", "result": "2026-03-16 00:15:00 UTC"}
{"type": "reasoning", "text": "The tool returned the current time. I can now answer.\n"}
{"type": "content", "text": "The current time is 2026-03-16 00:15:00 UTC."}
```

### Example: fetch with streaming (browser)

```javascript
const res = await fetch("http://localhost:8000/chat/stream", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ message: "What time is it?", history: null }),
});
const reader = res.body.getReader();
const decoder = new TextDecoder();
let buffer = "";
while (true) {
  const { value, done } = await reader.read();
  if (done) break;
  buffer += decoder.decode(value, { stream: true });
  const lines = buffer.split("\n");
  buffer = lines.pop();
  for (const line of lines) {
    if (!line.trim()) continue;
    const chunk = JSON.parse(line);
    if (chunk.type === "reasoning") console.log("Thinking:", chunk.text);
    if (chunk.type === "content") console.log("Answer:", chunk.text);
    if (chunk.type === "tool_use") console.log("Tool:", chunk.name, chunk.result);
  }
}
```

### Example: non-streaming (`POST /chat`)

```javascript
const res = await fetch("http://localhost:8000/chat", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ message: "What time is it?" }),
});
const data = await res.json();
// data.reasoning, data.content
```

### InsightFlow: `POST /analyze` and `POST /analyze/stream`

**Request body:**
```json
{ "topic": "college students" }
```

Supported demo topics: `college students`, `commuters`, `healthcare paperwork` (or `healthcare`).

**Response (non-streaming `POST /analyze`):**
```json
{
  "topic": "college students",
  "complaints_found": ["I can never tell what my financial aid letter...", ...],
  "pain_points_raw": "1. Confusion about financial aid...",
  "clusters": [
    { "theme": "Financial confusion", "pain_points": [...], "evidence": [...] },
    ...
  ],
  "opportunities_raw": "Cluster 1: ... TOP RECOMMENDATION: ...",
  "top_recommendation": { "top_opportunity": "StudentAid Clear - AI explainer...", "reason": "..." },
  "agent_steps": [
    { "agent": "Scout", "status": "Collected 12 complaints" },
    { "agent": "Extractor", "status": "Identified pain points" },
    ...
  ]
}
```

**Streaming (`POST /analyze/stream`):** Each line is NDJSON. First you get `{"type":"step","agent":"Scout","status":"..."}` for each agent, then `{"type":"result","data":{...}}` with the same structure as above. Use steps to show “Scout Agent: …”, “Extractor Agent: …”, etc. in the UI.

**Example (streaming):**
```javascript
const res = await fetch("http://localhost:8000/analyze/stream", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ topic: "college students" }),
});
const reader = res.body.getReader();
const decoder = new TextDecoder();
let buffer = "";
while (true) {
  const { value, done } = await reader.read();
  if (done) break;
  buffer += decoder.decode(value, { stream: true });
  const lines = buffer.split("\n");
  buffer = lines.pop();
  for (const line of lines) {
    if (!line.trim()) continue;
    const obj = JSON.parse(line);
    if (obj.type === "step") console.log(obj.agent + ":", obj.status);
    if (obj.type === "result") console.log("Result:", obj.data);
  }
}
```

---

### CORS

The API allows all origins (`*`), so your frontend (Vercel, localhost, etc.) can call it without CORS errors during the hackathon.

---

## For the data person

Your job is to **feed the agent’s knowledge** and optionally add new **tools**.

### 1. Edit the knowledge base (no code)

- **File:** `data/knowledge.txt`
- Add one fact per line or use short paragraphs. The agent uses this when it calls the `query_knowledge` tool (e.g. when the user asks “What’s the launch date?”).
- You can replace the whole file with your own content (FAQs, product info, hackathon rules, etc.). Plain text is enough; the backend does simple keyword search. For production you’d swap this for a vector DB (e.g. embeddings + Pinecone).

### 2. Add or change tools (optional, needs code)

- **File:** `agent/tools.py`
- **Existing tools:**
  - `get_current_time()` – no args; returns current UTC time.
  - `query_knowledge(question)` – reads `data/knowledge.txt` and returns matching snippets.
- **To add a new tool:**
  1. Write a function that returns a string (e.g. `def fetch_from_sheet(query: str) -> str:`).
  2. Register it in the `TOOLS` dict at the bottom of `agent/tools.py`, e.g.  
     `"fetch_from_sheet": (fetch_from_sheet, "Description for the model.")`
  3. In `agent/react.py`, add one line to `SYSTEM_PROMPT` under “Available tools” describing the new tool and the exact format:  
     `USE_TOOL: fetch_from_sheet|user question`

### 3. Using your own data source (CSV, API, etc.)

- **Option A:** Write a script that exports your data into `data/knowledge.txt` (e.g. one line per row or per question/answer). The agent will use it via `query_knowledge`.
- **Option B:** Add a new tool in `agent/tools.py` that reads your CSV/API and returns a string. Register it in `TOOLS` and in the system prompt as above.

If you tell the team “I’ll maintain `data/knowledge.txt`” or “I’ll add a tool that calls our API,” the frontend and backend don’t need to change; the agent will use your data through the existing endpoints.
