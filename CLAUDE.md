# CLAUDE.md — Strategy Canvas Generator

## Project Purpose

A self-learning SaaS platform (by AtliQ Technologies) that converts raw text questionnaires into interactive, real-time collaborative strategy canvases. Users paste unstructured text (emails, Zoom transcripts, shorthand notes, structured formats, etc.) and the parser (v7.0) auto-detects the format, extracts questions, infers UI component types, and generates a live canvas with WebSocket-based real-time collaboration.

The platform uses **admin-managed authentication** — there is no public registration. A super admin is auto-seeded on first startup and manages all users via an admin portal.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 19, JavaScript/JSX (no TypeScript), Craco/Webpack (CRA-based) |
| UI | Tailwind CSS 3.4, Shadcn/UI (New York style), Radix UI primitives, Lucide icons |
| Backend | FastAPI (Python 3.10+), Uvicorn |
| Database | MongoDB (pymongo + motor for async) |
| Real-time | WebSockets (native FastAPI), 600ms debounce, field-level locking |
| Auth | JWT (PyJWT) + bcrypt, role-based (superadmin/user) |
| Package manager | Yarn or npm (frontend), pip (backend) |

## Project Structure

```
backend/
  server.py            # FastAPI app — REST + WebSocket + Auth + Admin + Templates + Export + Analytics
  models.py            # Pydantic models (Canvas, User, AdminUserCreate/Update, Template)
  auth.py              # JWT auth: create_access_token (with role), require_superadmin, NO default secret
  export.py            # PDF and PPTX report generation
  parser.py            # StrategyCanvasParser v7.0 (block-based, 10+ formats)
  ai_orchestrator.py   # Claude AI: Analyst-Cartographer-Strategist loop + critic feedback
  ai_critic.py         # Strategic Auditor: validates canvas for omissions/contradictions
  ai_templates.py      # AI template generation from industry descriptions
  ai_summary.py        # AI executive summary from canvas responses
  ai_config.py         # AI feature flags and model configuration (lazy env reads)
  yjs_server.py        # Yjs CRDT relay server for conflict-free collaboration
  ws_manager.py        # WebSocket connection/room manager with heartbeat
  templates/           # Pre-built canvas template JSON files
  Dockerfile           # Backend container definition
  requirements.txt     # Python dependencies
  .env.example         # Environment variable template
  tests/               # pytest tests (parser, API, WebSocket)

frontend/
  src/
    App.js             # Router + AuthProvider + ProtectedRoute/AdminRoute guards
    contexts/
      AuthContext.js   # JWT auth state (login, logout, isSuperAdmin, role)
    config/
      api.js           # Shared API URL configuration (single source of truth)
    pages/
      Dashboard.jsx    # Canvas list, stats, templates CTA, admin link (superadmin)
      CanvasBuilder.jsx # Text-to-canvas builder (AI + rule-based toggle)
      CanvasEngine.jsx # Form-view canvas + export + AI summary + analytics link
      SpatialCanvas.jsx # Infinite canvas view (React Flow)
      CanvasAnalytics.jsx # Analytics dashboard (completion, distributions, skip rates)
      CanvasCompare.jsx # Multi-canvas side-by-side comparison with diff
      TemplateLibrary.jsx # Browse templates + AI template generation
      AdminUsers.jsx   # Super admin user management portal (CRUD users)
      Login.jsx        # User login (no register link)
      ResponsesView.jsx # Responses viewer (CSV injection-safe export)
    hooks/
      useCollaborativeCanvas.js  # WebSocket hook (debounce, 10s locking, reconnect, JWT)
      useSpatialLayout.js        # Config-to-ReactFlow node converter with auto-layout
    components/
      ProtectedRoute.jsx  # Auth guard — redirects to /login if not authenticated
      AdminRoute.jsx      # Superadmin guard — redirects non-admins to Dashboard
      AppHeader.jsx       # Centered logo header
      ErrorBoundary.jsx   # React error boundary
      canvas/          # DynamicInput, QuestionCard, SectionNode, QuestionNode, RelationEdge,
                       # CanvasToolbar, CursorOverlay, QualityReport, ExecutiveSummary, ProgressBar
      ui/              # Shadcn/UI components (40+ files)
  .env.example
  package.json
  tailwind.config.js
  craco.config.js      # Webpack aliases (@/ -> src/), dev server, plugins
  components.json      # Shadcn/UI config

memory/PRD.md          # Product requirements doc
ARCHITECTURE.md        # Detailed system design
DEPLOYMENT_GUIDE.md    # Railway, Render, Fly.io, Netlify setup
```

## Coding Standards

### Frontend (JavaScript/JSX)
- ESLint with react-hooks plugin (configured in craco.config.js)
  - `react-hooks/rules-of-hooks`: error
  - `react-hooks/exhaustive-deps`: warn
- Path aliases: `@/*` maps to `src/*` (jsconfig.json + craco)
- Shadcn/UI components in `frontend/src/components/ui/`
- Tailwind for all styling; dark mode via `class` strategy with CSS variables

### Backend (Python)
- **black** for formatting
- **flake8** for linting
- **isort** for import sorting
- **mypy** for type checking
- All listed in requirements.txt but no dedicated config files (use defaults)

## Common Commands

### Frontend
```bash
cd frontend
yarn install          # Install dependencies (or: npm install --legacy-peer-deps)
yarn start            # Dev server (port 3000, proxied to backend 8001)
yarn build            # Production build
yarn test             # Run Jest tests
```

### Backend
```bash
cd backend
pip install -r requirements.txt   # Install dependencies
uvicorn server:app --reload --port 8001  # Dev server (auto-seeds super admin)
pytest tests/                     # Run all tests
pytest tests/test_parser_v7.py    # Parser tests only
```

### Python Linting/Formatting
```bash
cd backend
black .               # Format code
flake8 .              # Lint
isort .               # Sort imports
mypy .                # Type check
```

## Environment Variables

### Backend (.env)
- `MONGO_URL` — MongoDB connection string (required)
- `DB_NAME` — Database name (required)
- `CORS_ORIGINS` — Allowed origins for CORS (required for production)
- `JWT_SECRET` — Secret key for JWT authentication (change in production!)
- `SUPERADMIN_EMAIL` — Super admin email (default: `admin@atliq.com`)
- `SUPERADMIN_PASSWORD` — Super admin password (default: `AtliQ@Super2024`)
- `SUPERADMIN_NAME` — Super admin display name (default: `Super Admin`)

### Frontend (.env)
- `REACT_APP_BACKEND_URL` — Backend API URL

## Git Workflow

- **Main branch**: `main`
- **Commit convention**: Descriptive messages with scope
- **No CI/CD pipelines** — deployment is manual (see DEPLOYMENT_GUIDE.md)

## Verification

Run before committing:

```bash
# Backend
cd backend && pytest tests/ && black --check . && flake8 .

# Frontend
cd frontend && yarn test --watchAll=false
```

## Key Architecture Notes

- **Parser v7.0** supports 8 UI component types: textarea, radio-card, multi-select, slider, tagify, date-range, dropdown, likert
- **Radio cards are toggleable** — clicking a selected radio card deselects it
- **Self-learning**: Parser stores corrections in MongoDB and applies learned rules on subsequent parses
- **WebSocket sync**: Field-level (not form-level), with 600ms debounce and 10s auto-release locking
- **WebSocket heartbeat**: 30s ping/pong interval detects dead connections
- **Authentication**: JWT-based with role claim (superadmin/user), auto-seeded super admin on startup
- **No public registration**: Users are created by super admins only via `/api/admin/users`
- **Role-based canvas access**: Superadmin sees all canvases; regular users see only their own
- **Route guards**: `ProtectedRoute` (requires login), `AdminRoute` (requires superadmin)
- **Client access**: `/canvas/:id` is fully public — no login needed to fill out a shared canvas
- **Templates**: JSON files in backend/templates/, loaded at startup
- **Export**: ReportLab (PDF) + python-pptx (PPTX), lazy-imported at export time
- **No TypeScript** — pure JS/JSX with JSConfig path aliases

## Known Pitfalls

- **JWT_SECRET is mandatory** — server exits if not set (no default). Generate with `python -c "import secrets; print(secrets.token_hex(32))"`
- **Super admin has no default credentials** — set `SUPERADMIN_EMAIL` + `SUPERADMIN_PASSWORD` env vars for first-time setup, or no admin is seeded
- CORS defaults to `http://localhost:3000` if `CORS_ORIGINS` is not set (not `*`)
- Server exits immediately if `MONGO_URL` or `DB_NAME` env vars are missing
- QuestionCard uses React.memo — ensure props are stable references to avoid unnecessary re-renders
- Super admin is seeded only if the email doesn't already exist — changing password env var won't update existing account
- Admin cannot delete their own account (returns 400) — intentional lockout prevention
- JWT tokens expire after 24 hours — tokens include `role` claim, user must re-login if role changes
- AI features require `ANTHROPIC_API_KEY` — rule-based parser works as fallback without it
- 5xx error responses are sanitized — internal details logged server-side only, not exposed to clients
- `Register.jsx` was removed (dead code) — no public registration by design
- API URLs centralized in `frontend/src/config/api.js` — do not redeclare in page components
- Field locking timeout is 10 seconds — remote updates ignored while local user actively types
