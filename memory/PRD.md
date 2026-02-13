# Strategy Canvas Generator - PRD

## Problem Statement
Build a "Strategy Canvas Generator" that converts raw text questionnaires into interactive React applications. Multi-client SaaS platform with dashboard management, self-learning parser, and AtliQ branding.

## Architecture
- **Frontend**: React + Tailwind CSS + Shadcn UI (port 3000)
- **Backend**: FastAPI + MongoDB (port 8001)
- **Database**: MongoDB (via MONGO_URL)
- **Routing**: All backend routes prefixed with `/api`

## Core Features (Implemented)
- [x] Self-learning parser (v3.0): converts raw text to JSON, learns from corrections, persists rules to MongoDB
- [x] Dynamic Canvas Engine: renders interactive forms from JSON config
- [x] All question types render correctly (textarea fallback when no options)
- [x] Unified Builder UI: create/deploy canvases from web UI
- [x] Multi-Canvas Dashboard: list, create, delete, search canvases
- [x] Single response model per canvas with view/edit toggle
- [x] Enhanced view mode with distinct read-only styling
- [x] Live data integration (no mock data)
- [x] AtliQ branding (header logo, footer, hero section)
- [x] Real-time online status tracking (backend + frontend polling)
- [x] Error boundary to prevent full-app crashes
- [x] Auto-save with debounce (800ms)
- [x] Strategic Snapshot auto-generated summary
- [x] Progress bar with completion percentage
- [x] CSV export for responses
- [x] Parser feedback/learning API endpoints

## Key API Endpoints
- `GET /api/canvases` - List all canvases
- `POST /api/canvases` - Create canvas
- `GET /api/canvases/:id` - Get canvas
- `DELETE /api/canvases/:id` - Delete canvas
- `POST /api/parse` - Parse raw text to JSON (uses learned rules)
- `POST /api/canvas/deploy` - Deploy new canvas
- `POST /api/canvas/save` - Save answers
- `GET /api/canvas/:id` - Get saved answers
- `POST /api/canvases/:id/online` - Mark online
- `POST /api/canvases/:id/offline` - Mark offline
- `POST /api/parser/feedback` - Submit parser corrections (self-learning)
- `GET /api/parser/rules` - Get learned parser rules

## Database Collections (MongoDB)
- `canvases` - Canvas configs, stats, online status
- `canvas_states` - User answers per canvas
- `parser_rules` - Learned parsing rules (self-learning)
- `parser_feedback_log` - History of corrections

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
See `/app/DEPLOYMENT_GUIDE.md` for complete Netlify + backend hosting instructions.
