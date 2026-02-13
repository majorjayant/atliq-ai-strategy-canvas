# Strategy Canvas Generator - PRD

## Problem Statement
Build a self-learning "Strategy Canvas Generator" that converts raw text questionnaires into interactive React applications with rich input types. Multi-client SaaS platform with dashboard management, AtliQ branding.

## Architecture
- **Frontend**: React + Tailwind CSS + Shadcn UI (port 3000)
- **Backend**: FastAPI + MongoDB (port 8001)
- **Database**: MongoDB (via MONGO_URL)
- **Parser**: Self-learning v4.0 with 8 component types

## Core Features (Implemented)
- [x] Self-learning parser v4.0: detects 8 component types from keywords, learns from feedback
- [x] 8 input types: textarea, radio-card, multi-select, tagify, slider, likert, dropdown, date-range
- [x] Dynamic Canvas Engine with view/edit toggle
- [x] Shareable link button (dashboard + canvas page)
- [x] Multi-Canvas Dashboard with stats, search, copy link
- [x] AtliQ branding (header, footer, hero)
- [x] Auto-save with debounce (800ms)
- [x] Strategic Snapshot auto-summary
- [x] Error boundary
- [x] Online status tracking
- [x] Parser feedback/learning API endpoints
- [x] Parser learning log on each canvas deploy

## Supported Component Types
| Type | Detected By | UI Component |
|------|-------------|-------------|
| textarea | Default / no specific hints | Shadcn Textarea |
| radio-card | Options present + few items | Radio button cards |
| multi-select | Options + "all that apply" | Tag chip toggles |
| tagify | "list the", "identify", "attributes" | Free-form tag input + suggestions |
| slider | "rate", "threshold", "maximum", "how many" | Shadcn Slider with value display |
| likert | "rate your", "on a scale" | Step buttons (1-5) |
| dropdown | "primary reason" + options | Shadcn Select dropdown |
| date-range | "window", "season", "period" | Start/End date inputs |

## Key API Endpoints
- `GET /api/canvases` - List all canvases
- `POST /api/canvases` - Create canvas
- `GET /api/canvases/:id` - Get canvas
- `DELETE /api/canvases/:id` - Delete canvas
- `POST /api/parse` - Parse raw text (uses learned rules)
- `POST /api/canvas/deploy` - Deploy canvas + log learning data
- `POST /api/canvas/save` - Save answers
- `GET /api/canvas/:id` - Get saved answers
- `POST /api/parser/feedback` - Submit parser corrections (self-learning)
- `GET /api/parser/rules` - Get learned parser rules

## Test Clients Used
1. **Inditech x AtliQ** - 5 phases, 20 questions (original)
2. **DesiTicketWala x AtliQ** - 2 phases, 10 questions (new - tests all input types)

## Backlog
### P1
- User Authentication (login/signup, multi-tenant)
- WebSocket real-time updates (replace polling)

### P2
- Response history/versioning
- Canvas templates/presets
- Collaborative editing

### P3
- Role-based access control
- Analytics dashboard
- Custom themes per client

## Deployment
See `/app/DEPLOYMENT_GUIDE.md` for GitHub → Netlify + Backend hosting guide.
