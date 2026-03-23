# Strategy Canvas Generator — Product Requirements Document

> **Version**: 10.0 — AI Templates + Analytics + Comparison + Executive Summary
> **Last Updated**: March 2026
> **Maintained By**: AtliQ Technologies

## Problem Statement

Build a "Strategy Canvas Generator" SaaS platform that intelligently parses raw text inputs (from highly structured to completely unstructured) and converts them into interactive React forms with real-time collaborative editing. The platform must support role-based access control where admins manage users and canvases, regular users create and manage their own canvases, and external clients fill out canvases via shared links without needing accounts.

## Core Requirements

1. **Advanced Multi-Format Parser** — Handle 10+ text formats: Gold Standard structured, Shorthand, Hybrid, OBJ Manifest, Formal Email, Zoom Transcript, Agile Sprint, Brainstorm/Whiteboard, Executive Summary, and more.
2. **Component Type Detection** — Correctly identify: radio-card, multi-select, tagify, slider, likert, date-range, dropdown, textarea from explicit annotations AND natural language cues.
3. **Real-time Collaboration** — Google Docs-style live editing via WebSocket with field-level sync, debouncing, typing indicators, and online user counts.
4. **Self-Learning** — System stores corrections and applies learned rules to improve future parsing.
5. **Role-Based Authentication** — Admin-managed JWT login with two roles (superadmin, user). No public registration. Super admin auto-seeded on first startup.
6. **Admin User Management** — Super admin portal to create, edit, delete platform users and assign roles.
7. **Canvas Templates** — Pre-built strategy frameworks (SWOT, OKR, BMC, Porter's Five Forces, Sprint Retro) users can launch with one click.
8. **Export & Reporting** — PDF and PPTX export of completed canvases with formatted questions and answers.
9. **Security Hardening** — Proper CORS configuration, input validation, field_id sanitization, WebSocket heartbeat, env var validation, role enforcement at API level.

## User Personas

### Super Admin
- Platform owner / AtliQ administrator
- Creates and manages all platform users
- Views and manages all canvases across the platform
- Can delete any canvas or user
- Accesses admin portal at `/admin/users`

### Canvas Creator (Authenticated User)
- Consulting firms, strategists, team leads
- Created by super admin with `user` role
- Creates canvases from text or templates
- Manages only their own canvases (view, edit, delete)
- Exports results as PDF/PPTX for client presentations
- Shares canvas links with clients

### Canvas Respondent (Client — No Login)
- External clients, team members, stakeholders
- Receives shareable link to a canvas (`/canvas/:id`)
- Fills out answers collaboratively in real-time
- Does **not** need any account or login
- All real-time features (presence, typing indicators, WebSocket sync) work without authentication

## Architecture

- **Frontend**: React 19 + Tailwind CSS + Shadcn/UI + AuthContext + ProtectedRoute/AdminRoute guards
- **Spatial Canvas**: React Flow (@xyflow/react v12) infinite canvas with custom nodes, edges, heatmap
- **Backend**: FastAPI + MongoDB (Motor async) + JWT Auth (24h, no default secret) + Admin API
- **AI**: Claude API (Anthropic SDK) — Orchestrator (Analyst-Cartographer-Strategist) + Critic Agent
- **Real-time**: WebSocket (native FastAPI + custom React hook with heartbeat) + Yjs CRDT relay
- **Parser**: Rule-based v7.0 (fallback) + AI Orchestrator v1.0 (semantic, spatial coordinates)
- **Export**: ReportLab (PDF) + python-pptx (PPTX) in `backend/export.py`
- **Deploy**: Docker Compose (nginx + FastAPI + MongoDB) or manual (Railway/Render/Netlify)

## Key Files

| File | Purpose |
|------|---------|
| `backend/server.py` | FastAPI app + WebSocket + Auth + Admin CRUD + Templates + Export |
| `backend/models.py` | Pydantic models (Canvas, User, AdminUserCreate/Update, Template) |
| `backend/auth.py` | JWT auth: hash_password, create_access_token (with role), require_superadmin |
| `backend/export.py` | PDF and PPTX report generation |
| `backend/parser.py` | Core parser v7.0 — block-based, multi-format |
| `backend/ws_manager.py` | WebSocket connection manager with heartbeat |
| `backend/templates/` | Pre-built canvas template JSON files |
| `frontend/src/contexts/AuthContext.js` | JWT auth state (login, logout, isSuperAdmin) |
| `frontend/src/components/ProtectedRoute.jsx` | Route guard — redirects unauthenticated to /login |
| `frontend/src/components/AdminRoute.jsx` | Route guard — redirects non-admins to Dashboard |
| `frontend/src/hooks/useCollaborativeCanvas.js` | Client-side WS logic with debounce + field locking + JWT |
| `frontend/src/pages/Dashboard.jsx` | Canvas management + stats + admin link for superadmins |
| `frontend/src/pages/AdminUsers.jsx` | Super admin user management portal (CRUD) |
| `frontend/src/pages/CanvasBuilder.jsx` | Text input -> parse -> preview -> deploy |
| `frontend/src/pages/CanvasEngine.jsx` | Interactive canvas with export buttons |
| `frontend/src/pages/TemplateLibrary.jsx` | Browse and create from templates |
| `frontend/src/pages/Login.jsx` | Login page (no register link) |
| `frontend/src/components/canvas/DynamicInput.jsx` | Renders all 8 component types (toggleable radio cards) |

## Feature Acceptance Criteria

### Role-Based Authentication & Admin Portal
- [x] No public registration — `/api/auth/register` removed
- [x] Super admin auto-seeded on startup (configurable via env vars)
- [x] JWT tokens include `role` claim (superadmin or user)
- [x] `/api/auth/me` returns user role
- [x] Login page at `/login` — clean UI, no register link
- [x] "Access is managed by your administrator" message on login page
- [x] Redirect to Dashboard after login; redirect to /login if unauthenticated

### Admin User Management
- [x] `GET /api/admin/users` — list all users (superadmin only)
- [x] `POST /api/admin/users` — create user with role (superadmin only)
- [x] `PUT /api/admin/users/:id` — update user name/email/password/role (superadmin only)
- [x] `DELETE /api/admin/users/:id` — delete user (superadmin only, cannot self-delete)
- [x] Regular users get 403 on all admin endpoints
- [x] Admin portal UI at `/admin/users` with form, stats, user list
- [x] "Manage Users" button visible only to superadmins on Dashboard

### Canvas Access Control
- [x] Superadmin sees all canvases on Dashboard
- [x] Regular users see only their own canvases
- [x] Superadmin can delete any canvas
- [x] Regular users can only delete their own canvases
- [x] `GET /api/canvases/:id` remains public (for shared links)
- [x] Canvas state save/load remains public (clients need this)
- [x] WebSocket remains public with optional JWT auth

### Route Guards
- [x] `ProtectedRoute` — wraps `/`, `/builder`, `/templates` (requires login)
- [x] `AdminRoute` — wraps `/admin/users` (requires superadmin role)
- [x] `/canvas/:id` remains fully public (no guard)
- [x] `/login` remains fully public

### Canvas Templates
- [x] 5 pre-built templates: SWOT, OKR, Business Model Canvas, Porter's Five Forces, Sprint Retro
- [x] Templates browsable at `/templates` with category badges and descriptions
- [x] One-click canvas creation from any template (requires auth)
- [x] Template library accessible from Dashboard via "Browse Templates" CTA

### Export & Reporting
- [x] PDF export via `GET /api/canvases/:id/export/pdf`
- [x] PPTX export via `GET /api/canvases/:id/export/pptx`
- [x] PDF includes: title, stats, sections, questions with answers, footer
- [x] PPTX includes: title slide, section slides, 2-column Q&A layout
- [x] Export buttons visible in CanvasEngine toolbar

### UI/UX
- [x] Login page: centered card, visible input borders, proper contrast, logo on top
- [x] Radio cards toggle on re-click (click to select, click again to deselect)
- [x] Dark theme with CSS variables and Tailwind class strategy
- [x] Dashboard shows "Manage Users" button for superadmins

### Security Hardening
- [x] CORS configured with explicit origins (no wildcard default)
- [x] Required env vars validated at startup with clear error messages
- [x] WebSocket field_id sanitized to prevent MongoDB dot/$ injection
- [x] WebSocket heartbeat ping/pong (30s interval) for dead connection detection
- [x] Parser learned rules capped at 500 entries to prevent unbounded growth
- [x] Admin endpoints protected by `require_superadmin` dependency
- [x] Self-delete protection (admin cannot delete own account)
- [x] MongoDB indexes created on startup (users.email unique, canvases.owner_id, canvas_states.canvas_id)

### Performance
- [x] Dashboard stats wrapped in `useMemo`
- [x] QuestionCard wrapped in `React.memo` to prevent unnecessary re-renders
- [x] Canvas list paginated to 100 items with sort by created_at
- [x] Unused `useCanvasState.js` (legacy HTTP hook) removed

## What's Been Implemented (Complete List)

- [x] Parser v7.0 with _merge_options_blocks preprocessing
- [x] All 8 component types rendering (with toggleable radio cards)
- [x] WebSocket collaborative editing with 600ms debounce + field-level locking + heartbeat
- [x] Canvas CRUD (create, list, view, delete) with role-based filtering
- [x] Shareable canvas links (public access, no login required)
- [x] Progress tracking per canvas
- [x] Dashboard with stats, templates CTA, and admin link
- [x] Role-based JWT authentication (superadmin/user roles)
- [x] Admin user management portal (create, edit, delete users)
- [x] Super admin auto-seeding on startup
- [x] No public registration — admin-managed only
- [x] Route guards (ProtectedRoute, AdminRoute)
- [x] Canvas templates (5 frameworks)
- [x] Export (PDF + PPTX)
- [x] Security hardening (CORS, validation, sanitization, heartbeat, role enforcement)
- [x] Performance optimizations (useMemo, React.memo)
- [x] Login page UI redesign

## v9.0 Feature Acceptance Criteria

### AI Orchestrator (Analyst-Cartographer-Strategist)
- [x] `POST /api/parse/ai` endpoint calls Claude API with 3-phase semantic analysis
- [x] AI output matches existing JSON schema (sections, questions, component types)
- [x] Spatial layout coordinates (x, y, width, height) assigned to each section
- [x] Default grid layout generated if AI omits coordinates
- [x] CanvasBuilder has "AI Generate" / "Quick Generate" toggle
- [x] AI metadata (model, latency, tokens) displayed in preview
- [x] Rule-based `/api/parse` remains as instant fallback
- [x] Feature flag `AI_ENABLED` to disable AI parsing

### AI Critic Agent
- [x] Validates canvas for omissions, misclassifications, spatial logic errors, contradictions
- [x] Returns score (0-100), issues list, approval status, and relationship edges
- [x] Integrated into orchestrator with max 2 refinement cycles on rejection
- [x] Non-fatal — canvas generation works even if critic fails
- [x] Quality report displayed in CanvasBuilder preview step
- [x] Relationship edges stored in config metadata for spatial canvas

### Spatial Infinite Canvas
- [x] React Flow canvas at `/canvas/:id/spatial` with pan/zoom/drag
- [x] Custom SectionNode with color-coded phase badges
- [x] Custom QuestionNode wrapping existing QuestionCard (no duplication)
- [x] Heatmap coloring by completion percentage (red/yellow/green)
- [x] Canvas toolbar with zoom, minimap, heatmap toggle
- [x] Relational arrows between questions (from critic edges)
- [x] Remote typing cursor overlay
- [x] "Form View" / "Canvas View" toggle between views
- [x] Layout positions persist via `PUT /api/canvases/:id/layout`

### Security & Performance Hardening (v9.0+)
- [x] JWT_SECRET is mandatory — no default fallback; server exits if not set
- [x] JWT expiration reduced from 72h to 24h
- [x] Super admin credentials have no defaults — must be configured via env vars
- [x] Rate limiting via slowapi on public endpoints (30/min parse, 10/min AI, 60/min canvas)
- [x] All Claude API calls wrapped with `asyncio.to_thread()` — prevents event loop blocking
- [x] 5xx error responses sanitized — no internal details leaked to clients
- [x] CSV export protected against formula injection (=, +, -, @)
- [x] Radio cards keyboard accessible (Enter/Space + ARIA roles)
- [x] ExecutiveSummary modal has focus trap + Escape key dismissal + ARIA dialog role
- [x] Field locking timeout increased from 3s to 10s
- [x] HTTP fallback debounce flattened (was nested 600ms + 300ms)
- [x] Bare exception handlers replaced with logged warnings
- [x] Dead code removed (Register.jsx)
- [x] API URL extracted to shared config — all pages import from `config/api.js`
- [x] Consistent `auth_token` localStorage key across all components
- [x] Lazy loading on all page components via React.lazy + Suspense
- [x] Dashboard polling pauses when tab is hidden (visibility API)

### Docker Deployment
- [x] docker-compose.yml with frontend (nginx), backend (uvicorn), MongoDB services
- [x] Multi-stage frontend Dockerfile (node build + nginx serve)
- [x] Backend Dockerfile with Python 3.11-slim
- [x] nginx.conf with SPA routing + API proxy
- [x] Coolify-compatible network configuration

## v10.0 Feature Acceptance Criteria

### AI-Powered Canvas Templates
- [x] `POST /api/templates/generate` accepts industry description, returns complete template
- [x] AI generates 3-5 sections with domain-specific questions, benchmarks, component types
- [x] Generated templates saved to `db.ai_templates` for reuse
- [x] Template Library UI has AI generation input with "Generate Template with AI" button
- [x] Generated templates appear in the grid immediately after creation
- [x] Template validation ensures all required fields (name, description, category, config)

### Canvas Analytics Dashboard
- [x] `GET /api/canvases/:id/analytics` returns per-section completion, per-question stats
- [x] Analytics page at `/canvas/:id/analytics` with summary cards (responses, completion, sections, high skip-rate)
- [x] Completion by section with progress bars
- [x] Most skipped questions list with skip percentage
- [x] Response distributions for radio-card, multi-select, dropdown (bar charts)
- [x] Average/min/max for slider and likert questions
- [x] Analytics button accessible from CanvasEngine toolbar

### Multi-Canvas Strategy Comparison
- [x] `POST /api/canvases/compare` accepts 2-3 canvas IDs, returns aligned sections with diff
- [x] Comparison page at `/compare` with canvas selector (2-3 selection)
- [x] Side-by-side view with aligned questions across canvases
- [x] Diff highlighting: amber border for divergent answers
- [x] Diff count in header
- [x] Handles missing questions (section in one canvas but not another)
- [x] URL-shareable comparison via `?ids=` query param

### AI Executive Summary
- [x] `GET /api/canvases/:id/export/summary` generates structured executive summary
- [x] Summary includes: title, overview, key findings, risks with severity, recommendations with priority, metrics to track
- [x] Full-screen modal display with structured sections
- [x] "AI Summary" button in CanvasEngine toolbar
- [x] Loading state while Claude processes
- [x] Returns 400 if canvas has no responses
- [x] Non-fatal: graceful error if AI service unavailable

## Backlog

- [ ] P1: Canvas sharing with specific users (invite-by-email with viewer/editor permissions)
- [ ] P2: Rate limiting middleware (protect against abuse)
- [ ] P3: Full Yjs CRDT sync (replace field-level WS with conflict-free editing)
- [ ] P4: Audit log for admin actions (user creation, deletion, role changes)
- [ ] P5: Password reset flow (admin-initiated or email-based)
- [ ] P6: Webhook integrations (Slack, email, Zapier)
- [ ] P7: Custom branding per tenant (logo, colors)
