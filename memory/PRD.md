# Strategy Canvas Generator - PRD

## Problem Statement
Build a self-learning "Strategy Canvas Generator" that converts raw text questionnaires into interactive React applications with rich input types. Multi-client SaaS platform with AtliQ branding.

## Architecture
- **Frontend**: React + Tailwind CSS + Shadcn UI (port 3000)
- **Backend**: FastAPI + MongoDB (port 8001)
- **Database**: MongoDB (via MONGO_URL)
- **Parser**: Self-learning v4.0 with 8 component types

## Core Features (Implemented)
- [x] Self-learning parser v4.0: 8 component types, keyword detection, learns from feedback
- [x] 8 input types: textarea, radio-card, multi-select, tagify, slider, likert, dropdown, date-range
- [x] Slider presets: percentage, fee (0-30%), minutes, ELO (0-3000), dollar, sensitivity (Conservative-Aggressive), ratio
- [x] Dynamic Canvas Engine with view/edit toggle
- [x] Shareable link (dashboard + canvas page)
- [x] Multi-Canvas Dashboard with stats, search
- [x] AtliQ branding (header, footer, hero)
- [x] Auto-save with debounce (800ms)
- [x] Strategic Snapshot auto-summary
- [x] Error boundary
- [x] Online status tracking
- [x] Parser feedback/learning API + deploy logging

## Pre-loaded Client Canvases (Training Data)
1. **Inditech x AtliQ** — 5 phases, 20 questions (original, textarea + radio-card)
2. **DesiTicketWala x AtliQ** — 2 phases, 10 questions (slider, date-range, tagify, dropdown, radio)
3. **Wellness Empowered x AtliQ** — 4 phases, 10 questions (radio, date-range, tagify, dropdown, slider)
4. **Seabridge Sustainability x AtliQ** — 2 phases, 10 questions (date-range, radio, slider-dollar)
5. **ChessGuru x AtliQ** — 5 phases, 10 questions (slider-ELO, slider-min, slider-sensitivity, tagify, date-range)

## Backlog
### P1
- User Authentication (login/signup, multi-tenant)
- Real-time collaborative editing (WebSocket sync, cursors, conflict resolution)

### P2
- Response history/versioning
- Canvas templates/presets
- AI-powered question suggestions

### P3
- Role-based access control
- Analytics dashboard
- Custom themes per client

## Deployment
See `/app/DEPLOYMENT_GUIDE.md` for complete GitHub → Netlify + backend hosting guide.
