# Complete Deployment Guide: GitHub + Netlify + Backend Hosting

> **Version 3.0** — Updated for WebSocket collaborative editing support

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

1. Go to [mongodb.com/atlas](https://www.mongodb.com/atlas) -> Create free account
2. Create a **Free Shared Cluster** (M0 tier -- 512MB, free forever)
3. **Database Access** -> Add a database user (username + password)
4. **Network Access** -> Click "Add IP Address" -> "Allow Access from Anywhere" (`0.0.0.0/0`)
5. **Connect** -> "Connect your application" -> Copy the connection string:
   ```
   mongodb+srv://USERNAME:PASSWORD@cluster0.xxxxx.mongodb.net/strategy_canvas?retryWrites=true&w=majority
   ```
   Replace `USERNAME` and `PASSWORD` with your actual credentials.

---

## Step 4: Deploy the Backend (FastAPI + WebSocket)

Netlify only hosts static sites. Your FastAPI backend (which includes the WebSocket server) needs a real server that supports persistent connections.

### Important: WebSocket Requirements
Your hosting must support **WebSocket connections** (not just HTTP). Most modern platforms do, but verify:
- Railway: WebSocket supported
- Render: WebSocket supported
- Fly.io: WebSocket supported
- Heroku: WebSocket supported (with some config)
- AWS Lambda / Vercel Serverless: **NOT supported** (no persistent connections)

### Option A: Railway (Recommended)

1. Go to [railway.app](https://railway.app) -> Sign in with GitHub
2. **New Project** -> **Deploy from GitHub Repo** -> Select your repo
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

1. Go to [render.com](https://render.com) -> New Web Service
2. Connect your GitHub repo
3. Settings:
   - **Root Directory**: `backend`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn server:app --host 0.0.0.0 --port $PORT`
4. Add Environment Variables (same as Railway above)
5. Note: Free tier sleeps after 15min inactivity (30s cold start, WebSocket reconnects automatically)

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

### 5c. WebSocket Proxy Note

Netlify does **not** proxy WebSocket connections. The frontend WebSocket URL is derived from `REACT_APP_BACKEND_URL` by replacing `http` with `ws` (or `https` with `wss`). The WebSocket connection goes **directly** to your backend, bypassing Netlify.

This means:
- REST API calls: `https://your-backend.railway.app/api/...` (proxied through Netlify)
- WebSocket calls: `wss://your-backend.railway.app/api/ws/canvas/...` (direct to backend)

Make sure your backend's **CORS policy** allows connections from your Netlify domain.

### 5d. Deploy on Netlify:

1. Go to [app.netlify.com](https://app.netlify.com) -> Sign in with GitHub
2. **Add new site** -> **Import an existing project** -> Select your repo
3. Build settings should auto-detect from `netlify.toml`
4. Click **"Deploy site"**
5. After deploy, go to **Site settings** -> **Environment variables**:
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

1. Visit `https://your-app-name.netlify.app` -> Dashboard should load with 5 canvases
2. Open a canvas -> Progress bar should show "1 online" and "Live" status
3. Open the **same canvas** in a second browser tab -> Should show "2 online"
4. Type an answer in one tab -> It appears instantly in the other tab
5. Create a new canvas from the Builder -> Should save to MongoDB Atlas
6. Test the share link -> Should generate a working URL

---

## Architecture Diagram

```
                    ┌──────────────────┐
                    │  MongoDB Atlas   │
                    │  (Free M0 Tier)  │
                    └────────▲─────────┘
                             │
┌──────────────────┐    ┌────┴────────────────┐
│  Netlify (CDN)   │    │  Railway / Render    │
│                  │    │                      │
│  React Frontend  │    │  FastAPI Backend     │
│  Static Files    │    │  + WebSocket Server  │
│  $0/month        │    │  $0-5/month          │
└────────┬─────────┘    └──────────▲───────────┘
         │                         │
         │  REST API (proxied)     │  WebSocket (direct)
         └─────────────────────────┘
```

---

## Cost Summary

| Service | Free Tier | Notes |
|---------|-----------|-------|
| **Netlify** | 100GB bandwidth/mo | More than enough for most apps |
| **Railway** | $5 free credit/mo | Always-on, WebSocket support |
| **Render** | 750 hours/mo free | Sleeps after 15min (auto-reconnect handles it) |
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
| WebSocket not connecting | Ensure backend host supports WebSockets. Check browser console for WS errors. |
| "Live" status not showing | Verify `REACT_APP_BACKEND_URL` is correct and backend is running |
| Online count stuck at 1 | WebSocket may be blocked by firewall. Check `wss://` connectivity |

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
/api/*  ->  https://your-backend.up.railway.app/api/:splat  (200 proxy)
/*      ->  /index.html  (200 SPA fallback)
```
