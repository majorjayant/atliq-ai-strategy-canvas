# CLAUDE.md — Strategy Canvas Generator

## Project Purpose

A self-learning SaaS platform (by AtliQ Technologies) that converts raw text questionnaires into interactive, real-time collaborative strategy canvases. Users paste unstructured text (emails, Zoom transcripts, shorthand notes, structured formats, etc.) and the parser (v7.0) auto-detects the format, extracts questions, infers UI component types, and generates a live canvas with WebSocket-based real-time collaboration.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 19, JavaScript/JSX (no TypeScript), Craco/Webpack (CRA-based) |
| UI | Tailwind CSS 3.4, Shadcn/UI (New York style), Radix UI primitives, Lucide icons |
| Backend | FastAPI (Python 3.10+), Uvicorn |
| Database | MongoDB (pymongo + motor for async) |
| Real-time | WebSockets (native FastAPI), 600ms debounce, field-level locking |
| Package manager | Yarn (frontend), pip (backend) |

## Project Structure

```
backend/
  server.py            # FastAPI app — REST + WebSocket + Auth + Templates + Export
  models.py            # Pydantic models (Canvas, User, Template, etc.)
  auth.py              # JWT authentication utilities
  export.py            # PDF and PPTX report generation
  parser.py            # StrategyCanvasParser v7.0 (block-based, 10+ formats)
  ws_manager.py        # WebSocket connection/room manager with heartbeat
  templates/           # Pre-built canvas template JSON files
  requirements.txt     # Python dependencies
  .env.example         # Environment variable template
  tests/               # pytest tests (parser, API, WebSocket)

frontend/
  src/
    App.js             # Router + AuthProvider
    contexts/
      AuthContext.js   # JWT auth state management
    pages/
      Dashboard.jsx    # Canvas list, stats, templates CTA, auth UI
      CanvasBuilder.jsx # Text-to-canvas builder
      CanvasEngine.jsx # Real-time canvas renderer + export buttons
      TemplateLibrary.jsx # Browse and use templates
      Login.jsx        # User login
      Register.jsx     # User registration
      ResponsesView.jsx
    hooks/
      useCollaborativeCanvas.js  # WebSocket hook (debounce, locking, reconnect, JWT)
    components/
      canvas/          # DynamicInput, QuestionCard (React.memo), SectionHeader, ProgressBar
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
yarn install          # Install dependencies
yarn start            # Dev server (port 3000, proxied to backend 8001)
yarn build            # Production build
yarn test             # Run Jest tests
```

### Backend
```bash
cd backend
pip install -r requirements.txt   # Install dependencies
uvicorn server:app --reload --port 8001  # Dev server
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

### Frontend (.env)
- `REACT_APP_BACKEND_URL` — Backend API URL

## Git Workflow

- **Main branch**: `main`
- **Commit convention**: Auto-generated commits (no strict conventional-commits pattern observed)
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
- **Self-learning**: Parser stores corrections in MongoDB and applies learned rules on subsequent parses
- **WebSocket sync**: Field-level (not form-level), with 600ms debounce and 3s auto-release locking
- **WebSocket heartbeat**: 30s ping/pong interval detects dead connections
- **Authentication**: JWT-based (optional), canvas ownership, guest access still works
- **Templates**: JSON files in backend/templates/, loaded at startup
- **Export**: ReportLab (PDF) + python-pptx (PPTX), lazy-imported at export time
- **No TypeScript** — pure JS/JSX with JSConfig path aliases

## Known Pitfalls

- `emergentintegrations` package was removed from requirements.txt — it was an unused custom package
- CORS defaults to `http://localhost:3000` if `CORS_ORIGINS` is not set (not `*`)
- Server exits immediately if `MONGO_URL` or `DB_NAME` env vars are missing
- QuestionCard uses React.memo — ensure props are stable references to avoid unnecessary re-renders
