# Hosting Strategy Canvas Generator on Netlify - Complete Guide

## Architecture Overview

Your app has **two parts** that need separate hosting:

| Component | What it does | Where to host |
|-----------|-------------|---------------|
| **Frontend** (React) | UI, pages, user interaction | **Netlify** (free tier works) |
| **Backend** (FastAPI + MongoDB) | API, data storage, parser | **Railway / Render / Fly.io** |

> **Important**: Netlify only hosts static sites & serverless functions. Your FastAPI backend needs a separate server. This guide covers both.

---

## Step 1: Save to GitHub

1. In Emergent, click **"Save to Github"** in the chat input area
2. Choose your repo name (e.g., `strategy-canvas-generator`)
3. It will push the full codebase to your GitHub account

---

## Step 2: Host the Backend (FastAPI + MongoDB)

### Option A: Railway (Recommended - Easiest)

1. **Go to** [railway.app](https://railway.app) → Sign in with GitHub

2. **Add MongoDB**:
   - Click "New Project" → "Provision MongoDB"
   - Railway gives you a `MONGO_URL` automatically
   - Note the connection string from the Variables tab

3. **Deploy Backend**:
   - Click "New Service" → "GitHub Repo" → Select your repo
   - Set **Root Directory**: `backend`
   - Add environment variables:
     ```
     MONGO_URL=<your-railway-mongodb-url>
     DB_NAME=strategy_canvas
     CORS_ORIGINS=https://your-netlify-app.netlify.app
     ```
   - Create a `Procfile` in `/backend/`:
     ```
     web: uvicorn server:app --host 0.0.0.0 --port $PORT
     ```
   - Railway auto-deploys. Note your backend URL (e.g., `https://strategy-canvas-backend.up.railway.app`)

### Option B: Render (Free Tier Available)

1. Go to [render.com](https://render.com) → New Web Service
2. Connect your GitHub repo
3. Settings:
   - **Root Directory**: `backend`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn server:app --host 0.0.0.0 --port $PORT`
4. Add env vars: `MONGO_URL`, `DB_NAME`, `CORS_ORIGINS`
5. For MongoDB, use [MongoDB Atlas](https://www.mongodb.com/atlas) free tier (see Step 2C)

### Option C: MongoDB Atlas (Free Cloud Database)

If your hosting provider doesn't include MongoDB:

1. Go to [mongodb.com/atlas](https://www.mongodb.com/atlas) → Create free account
2. Create a **Free Shared Cluster** (M0 tier - 512MB free forever)
3. **Database Access**: Create a user with password
4. **Network Access**: Add `0.0.0.0/0` to allow connections from anywhere
5. **Connect**: Click "Connect" → "Connect your application"
6. Copy the connection string:
   ```
   mongodb+srv://username:password@cluster0.xxxxx.mongodb.net/strategy_canvas?retryWrites=true&w=majority
   ```
7. Use this as your `MONGO_URL` in your backend hosting

---

## Step 3: Host the Frontend on Netlify

### 3a. Prepare the Frontend

Before deploying, update the backend URL in your frontend:

1. In your GitHub repo, edit `frontend/.env`:
   ```
   REACT_APP_BACKEND_URL=https://your-backend-url.up.railway.app
   ```
   Replace with your actual backend URL from Step 2.

### 3b. Deploy to Netlify

1. Go to [netlify.com](https://app.netlify.com) → Sign in with GitHub

2. Click **"Add new site"** → **"Import an existing project"**

3. Connect to your GitHub repo

4. Configure build settings:
   - **Base directory**: `frontend`
   - **Build command**: `yarn build`
   - **Publish directory**: `frontend/build`

5. **Environment Variables** (click "Show advanced"):
   ```
   REACT_APP_BACKEND_URL=https://your-backend-url.up.railway.app
   ```

6. Click **"Deploy site"**

### 3c. Configure Netlify Redirects (Critical!)

React Router needs all routes to redirect to `index.html`. Create this file:

**File: `frontend/public/_redirects`**
```
/api/*  https://your-backend-url.up.railway.app/api/:splat  200
/*      /index.html   200
```

This does two things:
- Proxies `/api/*` calls to your backend (so frontend doesn't need CORS workarounds)
- Routes all other paths to React Router

### 3d. Alternative: `netlify.toml` (in repo root)

```toml
[build]
  base = "frontend"
  command = "yarn build"
  publish = "frontend/build"

[[redirects]]
  from = "/api/*"
  to = "https://your-backend-url.up.railway.app/api/:splat"
  status = 200
  force = true

[[redirects]]
  from = "/*"
  to = "/index.html"
  status = 200
```

---

## Step 4: Update CORS on Backend

Make sure your backend allows requests from your Netlify domain.

In `backend/.env`:
```
CORS_ORIGINS=https://your-app-name.netlify.app
```

Or for multiple origins:
```
CORS_ORIGINS=https://your-app-name.netlify.app,http://localhost:3000
```

---

## Step 5: Verify Everything Works

1. Visit your Netlify URL → Dashboard should load
2. Create a canvas → Should save to MongoDB
3. Fill out answers → Should auto-save
4. Check the backend URL directly: `https://your-backend-url/api/` → Should return JSON

---

## Cost Summary

| Service | Free Tier | Notes |
|---------|-----------|-------|
| **Netlify** | 100GB bandwidth/month | More than enough |
| **Railway** | $5 free credit/month | Enough for light usage |
| **Render** | 750 hours/month free | Spins down after 15min inactivity |
| **MongoDB Atlas** | 512MB free forever | M0 shared cluster |

**Cheapest full setup**: Netlify (free) + Render (free) + MongoDB Atlas (free) = **$0/month**

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Blank page on Netlify | Add `_redirects` file (Step 3c) |
| API calls failing | Check CORS_ORIGINS matches your Netlify domain |
| "Cannot connect to MongoDB" | Whitelist `0.0.0.0/0` in Atlas Network Access |
| Build fails on Netlify | Ensure `base = frontend` and `yarn build` works locally |
| Backend sleeping (Render free) | First request takes ~30s to wake up. Use Railway for always-on |

---

## Quick Reference - All Environment Variables

### Backend (.env)
```
MONGO_URL=mongodb+srv://user:pass@cluster.mongodb.net/strategy_canvas
DB_NAME=strategy_canvas
CORS_ORIGINS=https://your-app.netlify.app
```

### Frontend (.env)
```
REACT_APP_BACKEND_URL=https://your-backend.up.railway.app
```

### Netlify (_redirects or netlify.toml)
```
/api/*  https://your-backend.up.railway.app/api/:splat  200
/*      /index.html   200
```
