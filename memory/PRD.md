# Strategy Canvas Generator - PRD

## Problem Statement
Build a "Strategy Canvas Generator" that converts raw text questionnaires into interactive React applications. The system parses text to generate JSON configurations, which drive a dynamic React frontend. Evolved into a multi-client SaaS platform with dashboard management.

## Architecture
- **Frontend**: React + Tailwind CSS + Shadcn UI (port 3000)
- **Backend**: FastAPI + MongoDB (port 8001)
- **Database**: MongoDB (via MONGO_URL)
- **Routing**: All backend routes prefixed with `/api`

## Core Features (Implemented)
- [x] Parser script: converts raw text questionnaires to structured JSON config
- [x] Dynamic Canvas Engine: renders interactive forms from JSON config
- [x] Unified Builder UI: create/deploy canvases from web UI
- [x] Multi-Canvas Dashboard: list, create, delete, search canvases
- [x] Single response model per canvas with view/edit toggle
- [x] Live data integration (no mock data)
- [x] AtliQ branding (header logo, footer, hero section)
- [x] Real-time online status tracking (backend endpoints + frontend polling)
- [x] Enhanced view mode with distinct read-only styling
- [x] Error boundary to prevent full-app crashes
- [x] Auto-save with debounce (800ms)
- [x] Strategic Snapshot auto-generated summary
- [x] Progress bar with completion percentage
- [x] CSV export for responses

## Key API Endpoints
- `GET /api/canvases` - List all canvases
- `POST /api/canvases` - Create canvas
- `GET /api/canvases/:id` - Get canvas
- `DELETE /api/canvases/:id` - Delete canvas
- `POST /api/parse` - Parse raw text to JSON
- `POST /api/canvas/deploy` - Deploy new canvas
- `POST /api/canvas/save` - Save answers
- `GET /api/canvas/:id` - Get saved answers
- `POST /api/canvases/:id/online` - Mark online
- `POST /api/canvases/:id/offline` - Mark offline

## Database Schema (MongoDB)
### canvases collection
- `id`: string (UUID)
- `client_name`: string
- `config`: object (JSON canvas config)
- `section_count`, `question_count`: int
- `has_response`: bool
- `completion_percentage`: int
- `is_online`: bool
- `created_at`, `updated_at`: ISO datetime

### canvas_states collection
- `id`: string (UUID)
- `canvas_id`: string (FK to canvas)
- `client_name`: string
- `answers`: object (key-value)
- `updated_at`: ISO datetime

## Backlog
### P1
- User Authentication (login/signup, multi-tenant)
- WebSocket real-time updates (replace polling)

### P2
- Refine answer viewing with side-by-side question/answer layout
- Response history/versioning
- Canvas templates/presets
- Collaborative editing

### P3
- Role-based access control
- Analytics dashboard
- Custom themes per client
