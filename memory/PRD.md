# Strategy Canvas Generator - PRD

## Problem Statement
Build a "Strategy Canvas Generator" SaaS platform that intelligently parses raw text inputs (from highly structured to completely unstructured) and converts them into interactive React forms with real-time collaborative editing.

## Core Requirements
1. **Advanced Multi-Format Parser** — Handle 10+ text formats: Gold Standard structured, Shorthand, Hybrid, OBJ Manifest, Formal Email, Zoom Transcript, Agile Sprint, Brainstorm/Whiteboard, Executive Summary, and more.
2. **Component Type Detection** — Correctly identify: radio-card, multi-select, tagify, slider, likert, date-range, dropdown, textarea from explicit annotations AND natural language cues.
3. **Real-time Collaboration** — Google Docs-style live editing via WebSocket with field-level sync, debouncing, typing indicators, and online user counts.
4. **Self-Learning** — System stores corrections and applies learned rules to improve future parsing.
5. **User Authentication** — JWT-based signup/login with canvas ownership and permission-based access control.
6. **Canvas Templates** — Pre-built strategy frameworks (SWOT, OKR, BMC, Porter's Five Forces, Sprint Retro) users can launch with one click.
7. **Export & Reporting** — PDF and PPTX export of completed canvases with formatted questions and answers.
8. **Security Hardening** — Proper CORS configuration, input validation, field_id sanitization, WebSocket heartbeat, env var validation.

## User Personas

### Canvas Creator (Authenticated)
- Consulting firms, strategists, team leads
- Creates canvases from text or templates
- Owns canvases and controls deletion
- Exports results as PDF/PPTX for client presentations

### Canvas Respondent (Guest or Authenticated)
- Clients, team members, stakeholders
- Receives shareable link to a canvas
- Fills out answers collaboratively in real-time
- Does not need to register

### Platform Admin (Future)
- Manages users and templates
- Views analytics across all canvases

## Architecture
- **Frontend**: React 19 + Tailwind CSS + Shadcn/UI + AuthContext
- **Backend**: FastAPI + MongoDB (Motor async) + JWT Auth
- **Real-time**: WebSocket (native FastAPI WebSocket + custom React hook with heartbeat)
- **Parser**: Rule-based block architecture in `backend/parser.py` (StrategyCanvasParser v7.0)
- **Export**: ReportLab (PDF) + python-pptx (PPTX) in `backend/export.py`

## Key Files
| File | Purpose |
|------|---------|
| `backend/server.py` | FastAPI app + WebSocket + Auth + Templates + Export endpoints |
| `backend/models.py` | Pydantic models (Canvas, User, Template, etc.) |
| `backend/auth.py` | JWT authentication utilities |
| `backend/export.py` | PDF and PPTX report generation |
| `backend/parser.py` | Core parser v7.0 — block-based, multi-format |
| `backend/ws_manager.py` | WebSocket connection manager with heartbeat |
| `backend/templates/` | Pre-built canvas template JSON files |
| `frontend/src/contexts/AuthContext.js` | JWT auth state management |
| `frontend/src/hooks/useCollaborativeCanvas.js` | Client-side WS logic with debounce + field locking + JWT |
| `frontend/src/pages/CanvasBuilder.jsx` | Text input -> parse -> preview -> deploy |
| `frontend/src/pages/CanvasEngine.jsx` | Interactive canvas with export buttons |
| `frontend/src/pages/TemplateLibrary.jsx` | Browse and create from templates |
| `frontend/src/pages/Login.jsx` | User login page |
| `frontend/src/pages/Register.jsx` | User registration page |
| `frontend/src/components/canvas/DynamicInput.jsx` | Renders all 8 component types |

## Feature Acceptance Criteria

### Authentication
- [x] Users can register with email, password, and name
- [x] Users can login and receive JWT token (72-hour expiry)
- [x] Authenticated users see only their own canvases on Dashboard
- [x] Canvas deletion restricted to owner
- [x] Guest access (no login required) still works for viewing/editing canvases
- [x] WebSocket passes JWT token for authenticated real-time editing
- [x] Login/Register pages with proper validation and error handling

### Canvas Templates
- [x] 5 pre-built templates: SWOT, OKR, Business Model Canvas, Porter's Five Forces, Sprint Retro
- [x] Templates browsable at `/templates` with category badges and descriptions
- [x] One-click canvas creation from any template
- [x] Template library accessible from Dashboard via "Browse Templates" CTA
- [x] Templates use all 8 component types across different templates

### Export & Reporting
- [x] PDF export via `GET /api/canvases/:id/export/pdf`
- [x] PPTX export via `GET /api/canvases/:id/export/pptx`
- [x] PDF includes: title, stats, sections, questions with answers, footer
- [x] PPTX includes: title slide, section slides, 2-column Q&A layout
- [x] Export buttons visible in CanvasEngine toolbar

### Security Hardening
- [x] CORS configured with explicit origins (no wildcard default)
- [x] Required env vars validated at startup with clear error messages
- [x] WebSocket field_id sanitized to prevent MongoDB dot/$ injection
- [x] WebSocket heartbeat ping/pong (30s interval) for dead connection detection
- [x] Parser learned rules capped at 500 entries to prevent unbounded growth
- [x] Unused dependencies removed from requirements.txt
- [x] Deprecated `on_event` replaced with lifespan context manager
- [x] MongoDB indexes created on startup (users.email, canvases.owner_id)

### Performance
- [x] Dashboard stats wrapped in `useMemo`
- [x] QuestionCard wrapped in `React.memo` to prevent unnecessary re-renders
- [x] Canvas list paginated to 100 items with sort by created_at
- [x] Unused `useCanvasState.js` (legacy HTTP hook) removed

## What's Been Implemented
- [x] Parser v7.0 with _merge_options_blocks preprocessing
- [x] All 8 component types rendering
- [x] WebSocket collaborative editing with 600ms debounce + field-level locking + heartbeat
- [x] Canvas CRUD (create, list, view, delete)
- [x] Shareable canvas links
- [x] Progress tracking per canvas
- [x] Dashboard with stats and templates CTA
- [x] User authentication (JWT register/login)
- [x] Canvas templates (5 frameworks)
- [x] Export (PDF + PPTX)
- [x] Security hardening (CORS, validation, sanitization, heartbeat)
- [x] Performance optimizations (useMemo, React.memo)

## Backlog
- [ ] P1: Add collaboration explanation tooltip/help icon
- [ ] P2: Canvas sharing with specific users (invite-by-email)
- [ ] P3: AI-powered parsing (LLM integration for unstructured text)
- [ ] P4: Analytics dashboard (completion rates, response patterns)
- [ ] P5: Rate limiting middleware
- [ ] P6: Server-side field locking registry
