# Complete Deployment Guide: GitHub + Netlify + Backend Hosting

> **Version 10.0** — Updated for AI templates, analytics, comparison, executive summary, and security hardening

## Step 1: Clone the Repo

```bash
git clone https://github.com/majorjayant/atliq-ai-strategy-canvas.git
cd atliq-ai-strategy-canvas
```

---

## Step 2: Set Up MongoDB (Cloud Database)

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

## Step 3: Deploy the Backend (FastAPI + WebSocket)

Netlify only hosts static sites. Your FastAPI backend (which includes the WebSocket server for real-time collaboration) needs a real server that supports persistent connections.

### Important: WebSocket Requirements

Your hosting must support **WebSocket connections** (not just HTTP). The collaborative editing feature relies on persistent WebSocket connections.

- Railway: WebSocket supported ✅
- Render: WebSocket supported ✅
- Fly.io: WebSocket supported ✅
- Heroku: WebSocket supported ✅ (with some config)
- AWS Lambda / Vercel Serverless: **NOT supported** ❌ (no persistent connections)

### Environment Variables (All Backend Hosts)

```bash
# Required — server will not start without these
MONGO_URL=mongodb+srv://user:pass@cluster.mongodb.net/strategy_canvas?retryWrites=true&w=majority
DB_NAME=strategy_canvas
JWT_SECRET=generate-a-strong-random-string-here

# Required for first-time setup — super admin seeding
SUPERADMIN_EMAIL=admin@yourcompany.com
SUPERADMIN_PASSWORD=your-strong-password

# Optional
CORS_ORIGINS=https://your-app-name.netlify.app
SUPERADMIN_NAME=Super Admin

# AI Features (optional — rule-based parser works without these)
ANTHROPIC_API_KEY=sk-ant-...
AI_ENABLED=true
AI_MODEL=claude-sonnet-4-6-20250514
AI_MAX_TOKENS=4096
AI_TEMPERATURE=0.3
```

> **Security Notes**:
> - `JWT_SECRET` is **mandatory** — the server exits immediately if not set. Generate one: `python -c "import secrets; print(secrets.token_hex(32))"`
> - Super admin credentials have **no defaults** — if not set, no admin account is created. You must configure these on first run.
> - JWT tokens expire after **24 hours** (users must re-login daily)
> - `ANTHROPIC_API_KEY` is only needed if you want AI-powered canvas generation. Without it, the rule-based parser v7.0 handles all text parsing.

### Option A: Railway (Recommended)

1. Go to [railway.app](https://railway.app) → Sign in with GitHub
2. **New Project** → **Deploy from GitHub Repo** → Select your repo
3. Set **Root Directory**: `backend`
4. Add a `Procfile` in `backend/`:
   ```
   web: uvicorn server:app --host 0.0.0.0 --port $PORT
   ```
5. Set **Environment Variables** (see list above)
6. Railway auto-deploys. Note your backend URL:
   `https://your-app-production.up.railway.app`

### Option B: Render (Has Free Tier)

1. Go to [render.com](https://render.com) → New Web Service
2. Connect your GitHub repo
3. Settings:
   - **Root Directory**: `backend`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn server:app --host 0.0.0.0 --port $PORT`
4. Add Environment Variables (see list above)
5. Note: Free tier sleeps after 15min inactivity (30s cold start, WebSocket auto-reconnects after 2s)

### Option C: Fly.io

1. Install Fly CLI: `curl -L https://fly.io/install.sh | sh`
2. `cd backend && fly launch`
3. Set secrets:
   ```bash
   fly secrets set MONGO_URL="mongodb+srv://..." DB_NAME="strategy_canvas" CORS_ORIGINS="https://your-app.netlify.app" JWT_SECRET="your-secret" SUPERADMIN_EMAIL="admin@yourcompany.com" SUPERADMIN_PASSWORD="YourStrongPassword123"
   ```

---

## Step 4: Deploy Frontend on Netlify

### 4a. Create `netlify.toml` in repo root:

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

### 4b. Create `frontend/public/_redirects`:

```
/api/*  https://YOUR-BACKEND-URL.up.railway.app/api/:splat  200
/*      /index.html   200
```

### 4c. WebSocket Proxy Note

Netlify does **not** proxy WebSocket connections. The frontend WebSocket URL is derived from `REACT_APP_BACKEND_URL` by replacing `http` with `ws` (or `https` with `wss`). The WebSocket connection goes **directly** to your backend, bypassing Netlify.

This means:
- REST API calls: `https://your-backend.railway.app/api/...` (proxied through Netlify)
- WebSocket calls: `wss://your-backend.railway.app/api/ws/canvas/...` (direct to backend)

Make sure your backend's **CORS policy** allows connections from your Netlify domain.

### 4d. Deploy on Netlify:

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

## Step 5: Update Backend CORS

In your backend hosting, update `CORS_ORIGINS` to include your Netlify domain:

```
CORS_ORIGINS=https://your-app-name.netlify.app
```

---

## Step 6: First Login & Setup

1. Visit `https://your-app-name.netlify.app` → You'll be redirected to `/login`
2. Log in with the super admin credentials:
   - **Email**: `admin@atliq.com` (or your `SUPERADMIN_EMAIL`)
   - **Password**: `AtliQ@Super2024` (or your `SUPERADMIN_PASSWORD`)
3. You're now on the Dashboard. Click **"Manage Users"** to create your team:
   - Add users with name, email, password, and role
   - Users can then log in at `/login` with their assigned credentials
4. Create a canvas (from text or template), then share the link with clients

---

## Step 7: Verify

1. Visit `https://your-app-name.netlify.app` → Should redirect to `/login`
2. Log in as super admin → Dashboard loads with "Manage Users" button visible
3. Create a user via admin portal → Log out → Log in as the new user → Should only see their own canvases
4. Create a canvas → Copy share link → Open in incognito/private window → Canvas loads without login
5. Open the same canvas in two tabs → Both should show "2 online" (WebSocket presence)
6. Type an answer in one tab → After ~600ms pause, it appears in the other tab
7. Type quickly in both tabs simultaneously → Text should NOT disappear (field-level locking)
8. Click a radio card → It selects → Click it again → It deselects
9. Test PDF and PPTX export buttons in the Canvas Engine toolbar

---

## Architecture Diagram

```
                    +------------------+
                    |  MongoDB Atlas   |
                    |  (Free M0 Tier)  |
                    +--------^---------+
                             |
+------------------+    +----+----------------------------+
|  Netlify (CDN)   |    |  Railway / Render                |
|                  |    |                                  |
|  React Frontend  |    |  FastAPI Backend                 |
|  Static Files    |    |  + WebSocket Server              |
|  $0/month        |    |  + Admin API (user management)   |
|                  |    |  + Parser v7.0                   |
|  Routes:         |    |  + Export (PDF/PPTX)             |
|  /login          |    |  + Auto-seeds super admin        |
|  / (Dashboard)   |    |                                  |
|  /builder        |    |  Roles: superadmin, user         |
|  /templates      |    |  Public: /canvas/:id, WebSocket  |
|  /admin/users    |    |                                  |
|  /canvas/:id     |    |                                  |
+--------+---------+    +----------^-----------------------+
         |                         |
         |  REST API (proxied)     |  WebSocket (direct, debounced)
         +-------------------------+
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
| WebSocket not connecting | Ensure backend host supports WebSockets. Check browser console for WS errors |
| "Live" status not showing | Verify `REACT_APP_BACKEND_URL` is correct and backend is running |
| Online count stuck at 1 | WebSocket may be blocked by firewall. Check `wss://` connectivity |
| Text disappears when 2 users type | Should not happen (600ms debounce + field locking). Check frontend is using latest `useCollaborativeCanvas.js` |
| Parser misdetects component type | Submit corrections via `/api/parser/feedback` — the self-learning system will improve |
| JWT authentication not working | Ensure `JWT_SECRET` env var is set. Check browser console for 401 errors |
| PDF export fails | Ensure `reportlab` is installed: `pip install reportlab` |
| PPTX export fails | Ensure `python-pptx` is installed: `pip install python-pptx` |
| Templates not loading | Check that `backend/templates/` directory contains JSON files |
| Super admin not created | Check backend startup logs for "Super admin seeded" message. Verify `MONGO_URL` is correct |
| "403 Super admin access required" | You're using a regular user account. Log in as super admin |
| Cannot delete own admin account | By design — admins cannot delete themselves to prevent lockout |
| Login page shows but credentials fail | Check if super admin was seeded (restart backend). Verify password matches `SUPERADMIN_PASSWORD` env var |

---

## Environment Variables Reference

### Backend (Railway/Render/Fly.io)
```
# Required
MONGO_URL=mongodb+srv://user:pass@cluster.mongodb.net/strategy_canvas
DB_NAME=strategy_canvas
CORS_ORIGINS=https://your-app.netlify.app
JWT_SECRET=your-strong-random-secret-key

# Super Admin (optional — change defaults for production)
SUPERADMIN_EMAIL=admin@atliq.com
SUPERADMIN_PASSWORD=AtliQ@Super2024
SUPERADMIN_NAME=Super Admin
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

---

## Docker Deployment (Alternative)

For self-hosted or Coolify deployment, use Docker Compose:

### Prerequisites
- Docker and Docker Compose installed
- MongoDB Atlas connection string (or local MongoDB)

### Quick Start

```bash
# 1. Clone and configure
git clone https://github.com/majorjayant/atliq-ai-strategy-canvas.git
cd atliq-ai-strategy-canvas

# 2. Create backend/.env with required variables (see above)
cp backend/.env.example backend/.env
# Edit backend/.env with your values

# 3. Build and start all services
docker-compose up --build
```

### Services

| Service | Port | Description |
|---------|------|-------------|
| `frontend` | 80 | nginx serving React build + API proxy |
| `backend` | 8001 | FastAPI + WebSocket server |
| `mongodb` | 27017 | MongoDB (with persistent volume) |

### Architecture

```
Browser → nginx (port 80)
              ├── Static files → React build
              ├── /api/* → proxy to backend:8001
              └── /api/ws/* → WebSocket proxy to backend:8001
```

### Notes
- Frontend Dockerfile uses multi-stage build (node:20 build + nginx:alpine serve)
- `REACT_APP_BACKEND_URL` is baked at build time; set as Docker build arg if needed
- MongoDB data persists in `mongo-data` Docker volume
- For Coolify: the `coolify` network is configured as external in docker-compose.yml
