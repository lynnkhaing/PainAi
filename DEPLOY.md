# Publish PainAi on Vercel (and optional backend)

Your app has two parts: **frontend** (static HTML/JS) and **backend** (FastAPI). Vercel is great for the frontend; the backend can stay local for demos or be deployed elsewhere.

---

## Option A: Frontend only on Vercel (recommended for hackathon)

Use Vercel to host the UI. The app will call your API at a URL you set. For a **live demo** you can run the backend on your laptop and use a tunnel (e.g. ngrok) so Vercel can reach it, or deploy the backend too (Option B).

### 1. Push your code to GitHub

If you haven’t already:

```bash
cd /Users/lynnlin/ShortestHack
git init
git add .
git commit -m "PainAi - Customer Insight Agent"
# Create a repo on GitHub, then:
git remote add origin https://github.com/YOUR_USERNAME/ShortestHack.git
git push -u origin main
```

### 2. Deploy frontend on Vercel

1. Go to [vercel.com](https://vercel.com) and sign in (GitHub).
2. Click **Add New…** → **Project**.
3. Import your **ShortestHack** repo.
4. **Configure:**
   - **Root Directory:** `frontend`  
     (so Vercel uses only the `frontend` folder)
   - **Framework Preset:** Other (or leave default).
   - **Build Command:** leave empty (no build).
   - **Output Directory:** leave empty (Vercel will serve `index.html` as static).
5. **Deploy.** Your app will be at `https://your-project.vercel.app`.

### 3. Point the frontend to your API

The frontend needs to know the backend URL.

- **Backend on your machine (demo):**  
  Use a tunnel so the internet can reach it:
  - Run backend: `./scripts/start-server.sh`
  - In another terminal: `ngrok http 8000`  
  - Copy the `https://xxxx.ngrok.io` URL.
- **Backend deployed (e.g. Railway):**  
  Use your backend’s public URL (e.g. `https://shortesthack-api.railway.app`).

Then in the Vercel project:

1. **Settings** → **Environment Variables**
2. Add: `PAINAI_API_URL` = `https://your-backend-url` (no trailing slash)
3. **Redeploy** the project.

To make the frontend actually use it, we need to inject that into the HTML. Easiest: add a tiny build step that replaces a placeholder. Create `frontend/replace-api.js` (or use a one-line script) and in **Vercel** set:

- **Build Command:**  
  `node -e "const fs=require('fs'); let h=fs.readFileSync('index.html','utf8'); h=h.replace('window.__PAINAI_API_URL__', 'window.__PAINAI_API_URL__=\''+ (process.env.PAINAI_API_URL||'') +'\''); fs.writeFileSync('index.html', h);"`  
  That’s fragile. Simpler: **don’t use env in HTML**. Instead, after deploy, **edit the deployed file once** in Vercel (if they allow) or keep a “production” version of `index.html` in the repo where you set `window.__PAINAI_API_URL__ = 'https://your-api-url';` before the main script.

**Simpler approach (no build):**  
In `frontend/index.html`, near the top of the `<script>` block, uncomment and set:

```javascript
window.__PAINAI_API_URL__ = 'https://your-backend.railway.app';
```

(Use your real backend URL: ngrok URL or Railway/Render URL.) Commit, push, and Vercel will redeploy with the correct API.

---

## Option B: Backend on Vercel (serverless)

Vercel can run Python as **serverless functions**. That means refactoring your FastAPI app into one function per route (e.g. `/api/analyze`, `/api/chat`) and putting them under `api/` in the repo. It’s doable but more work. For a 2-hour hackathon, **Option A (frontend on Vercel + backend on your laptop with ngrok, or on Railway)** is usually enough.

---

## Quick checklist

| Step | Action |
|------|--------|
| 1 | Push repo to GitHub |
| 2 | Vercel → New Project → Import repo |
| 3 | Set **Root Directory** to `frontend` |
| 4 | Deploy |
| 5 | Run backend (local + ngrok, or Railway) |
| 6 | In `frontend/index.html` set `window.__PAINAI_API_URL__ = 'https://...';` (or use env + build if you added it), push, redeploy |
| 7 | Open `https://your-project.vercel.app` and test Run Analysis |

---

## v0 by Vercel

**v0.dev** is for generating UI components with AI; you don’t “publish” to v0. You can use v0 to design or refine the Customer Insight Agent UI, then copy the code into your `frontend/index.html` and deploy that repo to **Vercel** as above.
