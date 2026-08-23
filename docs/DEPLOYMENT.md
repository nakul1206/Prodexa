# PRODEXA Deployment Guide

This guide covers everything needed to deploy the **Prodexa** backend and frontend to modern cloud hosting platforms (e.g., Render, Railway, Vercel, Netlify, AWS, or Docker).

---

## Quick Deployment Checklist (Follow in Order)

1. **Get Groq API Key**: Create a free API key at [console.groq.com](https://console.groq.com).
2. **Deploy Backend**: Configure environment variables (`GROQ_API_KEY`, `CORS_ORIGINS`) and deploy FastAPI service.
3. **Copy Backend URL**: Note the public URL (e.g., `https://prodexa-backend.onrender.com`).
4. **Deploy Frontend**: Set `VITE_API_BASE_URL` to your backend URL and deploy to static hosting (e.g., Vercel/Netlify).
5. **Update Backend CORS**: Ensure `CORS_ORIGINS` in your backend includes your frontend domain (e.g., `https://prodexa.vercel.app`).

---

## 1. Backend Service (FastAPI + AI Engine)

### Environment Variables

Configure these variables in your hosting dashboard:

| Variable | Required | Default | Description & Example |
|---|:---:|---|---|
| `GROQ_API_KEY` | **Yes** | `""` | Free API key from [console.groq.com](https://console.groq.com) |
| `GROQ_MODEL` | No | `openai/gpt-oss-120b` | Production LLM model |
| `GROQ_MODEL_DEMO` | No | `openai/gpt-oss-20b` | Fast demo model |
| `CORS_ORIGINS` | **Yes** | `http://localhost:5173` | Comma-separated allowed frontend domains, e.g. `https://prodexa.vercel.app,http://localhost:5173` |
| `DATABASE_URL` | No | `sqlite:///./productiq.db` | Database connection string (SQLite file, persistent volume, or PostgreSQL) |
| `DB_PATH` | No | `""` | Optional explicit path to SQLite file (e.g., `/var/data/productiq.db`) |
| `PORT` | No | `8000` | Port automatically provided by cloud host |

> [!NOTE]
> `.env` files are ignored by git for security. Set these variables directly in your host's environment settings.

### Installation & Run Commands

- **Root Directory**: `backend` (or run from root with `PYTHONPATH=.`)
- **Build Command**:
  ```bash
  pip install -r requirements.txt
  ```
- **Start Command**:
  ```bash
  uvicorn main:app --host 0.0.0.0 --port 8000
  ```
  *(If your hosting provider passes dynamic `$PORT`, use: `uvicorn main:app --host 0.0.0.0 --port $PORT`)*

---

## 2. Frontend Application (React + Vite)

### Environment Variables

| Variable | Required | Description |
|---|:---:|---|
| `VITE_API_BASE_URL` | **Yes** | Public URL of your deployed backend without trailing slash, e.g. `https://prodexa-backend.onrender.com` |

### Installation & Build Commands

- **Root Directory**: `frontend`
- **Install Command**:
  ```bash
  npm install
  ```
- **Build Command**:
  ```bash
  npm run build
  ```
- **Publish / Output Directory**: `dist`

### Recommended Free Frontend Hosts
- **Vercel**: Set Root Directory to `frontend`, Build Command to `npm run build`, Output to `dist`, and add `VITE_API_BASE_URL`.
- **Netlify**: Set Base directory to `frontend`, Build command to `npm run build`, Publish directory to `dist`.
- **Render Static Site**: Set Root Directory to `frontend`, Build command `npm run build`, Publish directory `dist`.

---

## 3. Database Persistence Note

Prodexa uses SQLAlchemy with SQLite by default (`productiq.db`).

- **Demo / Proof-of-Concept**: The local SQLite file runs out of the box with zero external dependencies.
- **Persistent Cloud Deployment**: Free tiers on many container platforms (like Render or Railway) use ephemeral filesystems that reset local files on redeploy. For long-term persistence:
  - **Option A (Persistent Disk)**: Attach a persistent disk volume to your container and set `DB_PATH=/var/data/productiq.db` or `DATABASE_URL=sqlite:////var/data/productiq.db`.
  - **Option B (Hosted PostgreSQL)**: Use any free hosted Postgres (e.g., Supabase, Neon, Railway Postgres) and set `DATABASE_URL=postgresql://user:password@host:5432/dbname`. SQLAlchemy will automatically connect and create tables on startup.

---

## 4. Local Testing Before Hand-Off

To test the production build locally:

```powershell
# 1. Start backend
cd backend
python -m uvicorn main:app --port 8000

# 2. Build & preview frontend (in a separate terminal)
cd frontend
npm run build
npm run preview
```
