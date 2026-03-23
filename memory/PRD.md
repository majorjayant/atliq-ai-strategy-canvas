# Strategy Canvas Generator — Product Requirements Document

> **Version**: 8.0 — Role-Based Auth + Admin Portal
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
- **Backend**: FastAPI + MongoDB (Motor async) + JWT Auth with roles + Admin API
- **Real-time**: WebSocket (native FastAPI WebSocket + custom React hook with heartbeat)
- **Parser**: Rule-based block architecture in `backend/parser.py` (StrategyCanvasParser v7.0)
- **Export**: ReportLab (PDF) + python-pptx (PPTX) in `backend/export.py`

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

## Backlog

- [ ] P1: Canvas sharing with specific users (invite-by-email with viewer/editor permissions)
- [ ] P2: AI-powered parsing (LLM integration for unstructured text)
- [ ] P3: Analytics dashboard (completion rates, response patterns, user activity)
- [ ] P4: Rate limiting middleware (protect against abuse)
- [ ] P5: Server-side field locking registry (prevent conflicts more reliably)
- [ ] P6: Audit log for admin actions (user creation, deletion, role changes)
- [ ] P7: Password reset flow (admin-initiated or email-based)
- [ ] P8: Bulk user import (CSV upload)
- [ ] P9: Canvas duplication / cloning
- [ ] P10: Custom branding per tenant (logo, colors)
