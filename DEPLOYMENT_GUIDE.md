# Complete Deployment Guide: GitHub + Netlify + Backend Hosting

## Step 1: Save to GitHub (from Emergent)

1. In the Emergent chat, look for the **"Save to Github"** button (in the chat input area or top bar)
2. Click it and connect your GitHub account if not already connected
3. Choose a repo name (e.g., `strategy-canvas-generator`)
4. The entire codebase is pushed to your GitHub account

> **Note**: GitHub integration requires a paid Emergent subscription.

---

## Step 2: Clone the Repo Locally (Optional)

```bash
git clone https://github.com/YOUR_USERNAME/strategy-canvas-generator.git
cd strategy-canvas-generator
```

---

## Step 3: Set Up MongoDB (Cloud Database)

Your app needs MongoDB. Use **MongoDB Atlas** (free tier):

1. Go to [mongodb.com/atlas](https://www.mongodb.com/atlas) → Create free account
2. Create a **Free Shared Cluster** (M0 tier — 512MB, free forever)
3. **Database Access** → Add a database user (username + password)
4. **Network Access** → Click "Add IP Address" → "Allow Access from Anywhere" (`0.0.0.0/0`)
5. **Connect** → "Connect your application" → Copy the connection string:
   ```
   mongodb+srv://USERNAME:PASSWORD@cluster0.xxxxx.mongodb.net/strategy_canvas?retryWrites=true&w=majority
   ```
   Replace `USERNAME` and `PASSWORD` with your actual credentials.

---

## Step 4: Deploy the Backend (FastAPI)

Netlify only hosts static sites. Your FastAPI backend needs a real server.

### Option A: Railway (Recommended — Easiest)

1. Go to [railway.app](https://railway.app) → Sign in with GitHub
2. **New Project** → **Deploy from GitHub Repo** → Select your repo
3. Set **Root Directory**: `backend`
4. Add a `Procfile` in `backend/`:
   ```
   web: uvicorn server:app --host 0.0.0.0 --port $PORT
   ```
5. Set **Environment Variables**:
   ```
   MONGO_URL=mongodb+srv://user:pass@cluster0.mongodb.net/strategy_canvas?retryWrites=true&w=majority
   DB_NAME=strategy_canvas
   CORS_ORIGINS=https://your-app-name.netlify.app
   ```
6. Railway auto-deploys. Note your backend URL:
   `https://your-app-production.up.railway.app`

### Option B: Render (Has Free Tier)

1. Go to [render.com](https://render.com) → New Web Service
2. Connect your GitHub repo
3. Settings:
   - **Root Directory**: `backend`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn server:app --host 0.0.0.0 --port $PORT`
4. Add Environment Variables (same as Railway above)
5. Note: Free tier sleeps after 15min inactivity (30s cold start)

### Option C: Fly.io

1. Install Fly CLI: `curl -L https://fly.io/install.sh | sh`
2. `cd backend && fly launch`
3. Set secrets:
   ```bash
   fly secrets set MONGO_URL="mongodb+srv://..." DB_NAME="strategy_canvas" CORS_ORIGINS="https://your-app.netlify.app"
   ```

---

## Step 5: Deploy Frontend on Netlify

### 5a. Create `netlify.toml` in repo root:

```toml
[build]
  base = "frontend"
  command = "yarn build"
  publish = "frontend/build"

[build.environment]
  REACT_APP_BACKEND_URL = "https://YOUR-BACKEND-URL.up.railway.app"

[[redirects]]
  from = "/api/*"
  to = "https://YOUR-BACKEND-URL.up.railway.app/api/:splat"
  status = 200
  force = true

[[redirects]]
  from = "/*"
  to = "/index.html"
  status = 200
```

### 5b. Create `frontend/public/_redirects`:

```
/api/*  https://YOUR-BACKEND-URL.up.railway.app/api/:splat  200
/*      /index.html   200
```

### 5c. Deploy on Netlify:

1. Go to [app.netlify.com](https://app.netlify.com) → Sign in with GitHub
2. **Add new site** → **Import an existing project** → Select your repo
3. Build settings should auto-detect from `netlify.toml`
4. Click **"Deploy site"**
5. After deploy, go to **Site settings** → **Environment variables**:
   ```
   REACT_APP_BACKEND_URL = https://YOUR-BACKEND-URL.up.railway.app
   ```
6. Trigger a **redeploy** after adding the env var

---

## Step 6: Update Backend CORS

In your backend hosting, update `CORS_ORIGINS` to include your Netlify domain:

```
CORS_ORIGINS=https://your-app-name.netlify.app
```

---

## Step 7: Verify

1. Visit `https://your-app-name.netlify.app` → Dashboard should load
2. Create a new canvas → Should save to MongoDB Atlas
3. Fill out answers → Auto-save should work
4. Test the share link → Should generate a working URL

---

## Architecture Diagram

```
┌──────────────────┐     ┌─────────────────────┐     ┌──────────────────┐
│   Netlify (CDN)  │────▷│  Railway / Render    │────▷│  MongoDB Atlas   │
│                  │     │                      │     │                  │
│  React Frontend  │ API │  FastAPI Backend     │     │  Cloud Database  │
│  Static Files    │────▷│  Parser Engine       │     │  (Free M0 Tier)  │
│  $0/month        │     │  $0-5/month          │     │  $0/month        │
└──────────────────┘     └─────────────────────┘     └──────────────────┘
```

---

## Cost Summary

| Service | Free Tier | Notes |
|---------|-----------|-------|
| **Netlify** | 100GB bandwidth/mo | More than enough for most apps |
| **Railway** | $5 free credit/mo | Always-on, auto-scale |
| **Render** | 750 hours/mo free | Sleeps after 15min inactivity |
| **MongoDB Atlas** | 512MB free forever | M0 shared cluster |

**Cheapest**: Netlify + Render + Atlas = **$0/month**
**Best performance**: Netlify + Railway + Atlas = **~$5/month**

---

## Troubleshooting

| Issue | Fix |
|-------|-----|
| Blank page on Netlify | Add `_redirects` file & `netlify.toml` |
| API calls 404 | Check `REACT_APP_BACKEND_URL` env var and `/api/*` redirect |
| CORS errors | Update `CORS_ORIGINS` in backend to match Netlify domain |
| MongoDB connection refused | Whitelist `0.0.0.0/0` in Atlas Network Access |
| Build fails on Netlify | Ensure `base = "frontend"` in `netlify.toml` |
| Render backend sleeping | Use Railway for always-on, or accept 30s cold start |

---

## Environment Variables Reference

### Backend (Railway/Render)
```
MONGO_URL=mongodb+srv://user:pass@cluster.mongodb.net/strategy_canvas
DB_NAME=strategy_canvas
CORS_ORIGINS=https://your-app.netlify.app
```

### Frontend (Netlify)
```
REACT_APP_BACKEND_URL=https://your-backend.up.railway.app
```

### Netlify Redirects
```
/api/*  →  https://your-backend.up.railway.app/api/:splat  (200 proxy)
/*      →  /index.html  (200 SPA fallback)
```
