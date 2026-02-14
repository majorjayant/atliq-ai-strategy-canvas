# Strategy Canvas Generator - PRD

## Problem Statement
Build a self-learning "Strategy Canvas Generator" that converts raw text questionnaires into interactive React applications with rich input types. Multi-client SaaS platform with AtliQ branding and real-time collaborative editing.

## Architecture
- **Frontend**: React 19 + Tailwind CSS + Shadcn UI (port 3000)
- **Backend**: FastAPI + MongoDB (port 8001)
- **Database**: MongoDB (via MONGO_URL)
- **Parser**: Self-learning v4.0 with 10+ component types
- **Real-Time**: WebSocket collaborative editing (native FastAPI)

## Core Features (Implemented)
- [x] Self-learning parser v4.0: 10+ component types, keyword detection, learns from feedback
- [x] 10+ input types: textarea, radio-card, multi-select, tagify, slider, likert, dropdown, date-range
- [x] Slider presets: percentage, fee (0-30%), minutes, ELO (0-3000), dollar, sensitivity (Conservative-Aggressive), ratio
- [x] Dynamic Canvas Engine with view/edit toggle
- [x] **Real-time collaborative editing via WebSocket** (field-level sync, typing indicators, presence)
- [x] WebSocket ConnectionManager with rooms, broadcasting, auto-reconnect
- [x] Live online user count (WebSocket-powered)
- [x] Typing indicators ("Someone is editing...")
- [x] HTTP fallback auto-save when WebSocket is unavailable
- [x] Shareable link (dashboard + canvas page)
- [x] Multi-Canvas Dashboard with stats, search
- [x] AtliQ branding (centered logo header, footer)
- [x] Strategic Snapshot auto-summary
- [x] Error boundary
- [x] Parser feedback/learning API + deploy logging

## UI Changes (Feb 2026)
- [x] Header refactored: centered logo only, removed "AtliQ Technologies" text
- [x] Removed "Go back to dashboard" link from canvas pages
- [x] All canvases data reset (answers cleared, completion set to 0)

## Pre-loaded Client Canvases (Training Data)
1. **Inditech x AtliQ** — 5 phases, 20 questions
2. **DesiTicketWala x AtliQ** — 2 phases, 10 questions
3. **Wellness Empowered x AtliQ** — 4 phases, 10 questions
4. **Seabridge Sustainability x AtliQ** — 2 phases, 10 questions
5. **ChessGuru x AtliQ** — 5 phases, 10 questions

## Documentation (Updated Feb 2026)
- [x] README.md — Full project overview, API reference, schema, collaboration architecture
- [x] ARCHITECTURE.md — System architecture v3.0 with WebSocket diagrams
- [x] DEPLOYMENT_GUIDE.md — Netlify + Railway deployment with WebSocket considerations
- [x] USER_GUIDE.md — End-user documentation
- [x] PLATFORM_GUIDE.md — Platform management guide
- [x] README_PARSER.md — Parser technical reference

## Backlog
### P1
- User Authentication (login/signup, multi-tenant)
- Response history/versioning

### P2
- Canvas templates/presets
- AI-powered question suggestions
- Export to PDF

### P3
- Role-based access control
- Analytics dashboard
- Custom themes per client
- Conditional logic (show/hide questions based on answers)
- Multi-language support

## Deployment
See `/app/DEPLOYMENT_GUIDE.md` for complete GitHub -> Netlify + backend hosting guide.
