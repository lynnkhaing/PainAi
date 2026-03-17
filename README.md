# Shortest Hack – Agents for Impact

[Agents for Impact Hackathon](https://www.shortesthack.com/?tab=setup) – March 16, 2026.

**→ [HACKATHON.md](HACKATHON.md)** – Eligibility, judging criteria, submission.  
**→ [DEMO.md](DEMO.md)** – InsightFlow pitch script, demo flow, and where Person 3 tunes prompts/data.

## Setup

1. **Python 3.8+** and a virtualenv (recommended):

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate   # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **NVIDIA API key** (from [NVIDIA API catalog](https://build.nvidia.com)):

   We use a **`.env` file** so you don’t have to export the key every time. Copy the example and add your key:

   ```bash
   cp .env.example .env
   # Edit .env and set NVIDIA_API_KEY=nvapi-your-key-here
   ```

   `.env` is in `.gitignore` — never commit it. You can still use `export NVIDIA_API_KEY=...` if you prefer.

## Run

**Option 1 – API (for frontend + demo)**  
Start the server (it reads `NVIDIA_API_KEY` from `.env` if present). To avoid multiple processes on port 8000, use:

```bash
./scripts/start-server.sh
```

Or manually: kill anything on 8000, then run:

```bash
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

- **Customer Insight Agent UI:** open [http://localhost:8000/](http://localhost:8000/) in your browser (same server serves the frontend).
- Health: [http://localhost:8000/health](http://localhost:8000/health)  
- **InsightFlow:** `POST /analyze` or `POST /analyze/stream` with `{"topic": "college students"}` (see [INTEGRATION.md](INTEGRATION.md)).  
- **Frontend & data person:** see **[INTEGRATION.md](INTEGRATION.md)** and **[DEMO.md](DEMO.md)**.

**Same network?**  
- **Frontend on the same machine as the API:** use `http://localhost:8000` as the base URL.  
- **Frontend on another device (e.g. teammate’s laptop):** you need to be on the **same Wi‑Fi/network**. Use `http://<this-computer-IP>:8000` as the base URL (e.g. `http://192.168.1.10:8000`). The server is started with `--host 0.0.0.0` so it accepts connections from other devices on the LAN.  
- **Deployed (e.g. Vercel frontend + Railway backend):** no same-network requirement; use your backend’s public URL.

**Option 2 – CLI script**

```bash
python nemotron_chat.py
```

This runs the same model with extended thinking only (no tools). Edit `USER_PROMPT` in `nemotron_chat.py` to try other questions.

## Timeline (PT)

- 3:00 PM – Check-in / Food  
- 3:30 PM – Intro / Kickoff  
- 3:45 PM – Hackathon  
- 5:45 PM – Judging  
- 6:45 PM – Top 5 presentations  
