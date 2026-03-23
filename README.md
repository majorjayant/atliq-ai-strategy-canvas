# Strategy Canvas Generator

**A self-learning SaaS platform that converts raw text questionnaires into interactive, real-time collaborative strategy canvases.**

Built by AtliQ Technologies, this platform enables consulting firms to generate dynamic, shareable strategy canvases from plain text — no coding required. Canvases support real-time collaborative editing via WebSockets, ensuring multiple stakeholders can work simultaneously with live sync.

---

## Features

| Feature | Description |
|---------|-------------|
| **AI-Powered Canvas Generation** | Claude API orchestrator with Analyst-Cartographer-Strategist loop for semantic parsing (v9.0) |
| **AI Quality Auditor** | Critic agent validates generated canvases for omissions, misclassifications, and contradictions |
| **Spatial Infinite Canvas** | Mural-style pan/zoom canvas view (React Flow) with draggable section nodes alongside classic form view |
| **Relational Arrows** | AI-identified dependencies between questions rendered as edges on the spatial canvas |
| **Heatmap Visualization** | Color-coded section nodes by completion percentage on the spatial canvas |
| **AI-Powered Templates** | Type an industry description (e.g., "SaaS go-to-market") and AI generates a complete template with domain-specific questions |
| **Canvas Analytics Dashboard** | Per-canvas insights: completion by section, most-skipped questions, response distributions for choice types, slider averages |
| **Multi-Canvas Comparison** | Select 2-3 canvases for side-by-side diff — highlights divergent answers, added/removed sections across strategy iterations |
| **AI Executive Summary** | One-click AI synthesis of canvas responses: key findings, risks with severity, actionable recommendations, KPIs to track |
| **Multi-Format Parser (v7.0)** | Handles 10+ text formats — from structured phases to messy Zoom transcripts — with block-based preprocessing |
| **Self-Learning** | The parser improves over time by learning from every canvas created, refining component type selection |
| **8 Auto-Detected Input Types** | Sliders, date ranges, tag inputs, dropdowns, Likert scales, radio cards, multi-select, textarea — all inferred from text |
| **Real-Time Collaborative Editing** | Google Docs-style live sync — changes by User A appear instantly for User B via WebSockets |
| **Role-Based Access Control** | Super admin manages all users & canvases; regular users manage only their own; clients access via shared link without login |
| **Super Admin Portal** | Create, edit, delete platform users from `/admin/users` — no public registration |
| **Canvas Templates** | Pre-built strategy templates (SWOT, OKR, Business Model Canvas, Porter's Five Forces, Sprint Retrospective) |
| **Export (PDF & PPTX)** | Download completed canvases as PDF reports or PowerPoint presentations |
| **Debounced Field Sync** | 600ms debounce prevents partial-text broadcasts; 10s field-level locking stops remote overwrites while you type |
| **Live Presence** | See how many users are viewing a canvas in real-time, with typing indicators + remote cursor overlay |
| **WebSocket Heartbeat** | 30-second ping/pong keepalive detects and removes dead connections |
| **Shareable Links** | One-click shareable URLs for each canvas — clients answer without needing an account |
| **Toggleable Radio Cards** | Radio card selections can be deselected by clicking again (keyboard accessible) |
| **Docker Deployment** | Coolify-compatible docker-compose with nginx, FastAPI, and MongoDB services |

---

## Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend** | React 19 + Tailwind CSS + Shadcn/UI | Responsive dark-themed UI |
| **Spatial Canvas** | React Flow (@xyflow/react v12) | Infinite pan/zoom canvas with custom nodes |
| **Backend** | FastAPI (Python) | REST API + WebSocket server |
| **Database** | MongoDB (Motor async driver) | Canvas configs, responses, users, learning data |
| **Real-Time** | WebSockets (native FastAPI) + Yjs relay | Debounced field-level sync, presence, typing |
| **AI** | Claude API (Anthropic SDK) | Semantic parsing, quality auditing, relationship inference |
| **Auth** | JWT (PyJWT) + bcrypt | Role-based login, 24h token expiry (superadmin/user) |
| **Export** | ReportLab (PDF) + python-pptx (PPTX) | Server-side document generation |
| **Parser** | Rule-based Python v7.0 + AI Orchestrator v1.0 | Multi-format text analysis, semantic inference |
| **Deploy** | Docker Compose + nginx | Coolify-compatible containerized deployment |

---

## Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+ / Yarn (or npm)
- MongoDB (local or Atlas)

### Backend Setup
```bash
cd backend
pip install -r requirements.txt

# Create .env (see backend/.env.example)
cp .env.example .env
# Edit .env with your MongoDB connection string and JWT secret

uvicorn server:app --host 0.0.0.0 --port 8001 --reload
```

On first startup, a **super admin** account is automatically seeded.

### Frontend Setup
```bash
cd frontend
yarn install   # or: npm install --legacy-peer-deps

# Create .env (see frontend/.env.example)
cp .env.example .env

yarn start     # or: npm start
```

Open `http://localhost:3000` — log in with the super admin credentials.

---

## Authentication & Roles

The platform uses **admin-managed authentication** — there is no public registration. All users are created by a super admin.

### Roles

| Role | Dashboard | Create Canvas | View Canvases | Delete Canvases | Manage Users | Access Admin Portal |
|------|-----------|---------------|---------------|-----------------|--------------|---------------------|
| **Super Admin** | ✅ | ✅ | All canvases | Any canvas | ✅ | ✅ `/admin/users` |
| **User** | ✅ | ✅ | Own canvases only | Own canvases only | ❌ | ❌ |
| **Client (no login)** | ❌ | ❌ | Shared link only | ❌ | ❌ | ❌ |

### Super Admin Setup

Super admin credentials **must** be configured via environment variables. There are no defaults — the server will skip seeding if these are not set.

| Env Var | Required | Description |
|---------|----------|-------------|
| `SUPERADMIN_EMAIL` | Yes (first run) | Super admin email address |
| `SUPERADMIN_PASSWORD` | Yes (first run) | Super admin password (min 6 chars) |
| `SUPERADMIN_NAME` | No | Display name (defaults to "Super Admin") |

> The super admin is seeded on first startup only. Changing the password env var later will NOT update an existing account — use the admin portal instead.

### How It Works

1. **Super Admin** logs in at `/login` → sees Dashboard with all canvases + "Manage Users" button
2. **Super Admin** creates users at `/admin/users` → assigns role (user or superadmin)
3. **Users** log in at `/login` → see only their own canvases, can create new ones
4. **Clients** receive a shared link (`/canvas/:id`) → fill out the canvas without any login
5. All real-time collaboration features work for everyone (authenticated or not)

---

## Canvas Templates

Start instantly with pre-built strategy frameworks:

| Template | Category | Questions | Description |
|----------|----------|-----------|-------------|
| **SWOT Analysis** | Strategy | 12 | Strengths, Weaknesses, Opportunities, Threats |
| **OKR Planning** | Goals | 12 | Objectives and Key Results alignment |
| **Business Model Canvas** | Business | 12 | Osterwalder's 9 building blocks |
| **Porter's Five Forces** | Strategy | 10 | Competitive force analysis |
| **Sprint Retrospective** | Agile | 9 | What went well, what didn't, action items |

Access templates at `/templates` or via the Dashboard's "Browse Templates" button.

---

## Export & Reporting

Download completed canvases as professional documents:

- **PDF Export**: `GET /api/canvases/:id/export/pdf` — Generates a formatted PDF report with all sections, questions, and answers
- **PPTX Export**: `GET /api/canvases/:id/export/pptx` — Generates a PowerPoint presentation with section slides and 2-column Q&A layouts

Export buttons are available in the Canvas Engine toolbar.

---

## Supported Input Formats

The v7.0 parser handles all of the following with high accuracy:

| # | Format | Example Pattern | Difficulty |
|---|--------|----------------|------------|
| 1 | **Gold Standard** | `Phase N: Title` + `Options (radio-card):` + bullet items | Easy |
| 2 | **Structured** | `Phase: Title` + `Type: radio-card` + `Options: A, B, C` | Easy |
| 3 | **Shorthand** | `Traffic Surge: Radio-card [Auto, Static, Serverless]` | Medium |
| 4 | **Hybrid/Bullets** | `Pick one: (Auto-scaling, Static, Serverless)` | Medium |
| 5 | **Agile Sprint** | `Scaling: Are we looking at X or Y? (radio-card)` | Medium |
| 6 | **OBJ Manifest** | `OBJ_1: {Q: "Label", TYPE: "slider", MIN: 0, MAX: 100}` | Easy |
| 7 | **Brainstorm** | `LOAD: [__] (Options: Auto/Static/Serverless)` | Medium |
| 8 | **Executive Summary** | Sections with `The Ask:` and inline component hints | Medium |
| 9 | **Formal Email** | Clean prose: "rate your maturity from 1 to 5" | Hard |
| 10 | **Zoom Transcript** | Messy conversational text with fillers and run-on sentences | Hardest |

---

## Project Structure

```
/app/
├── backend/
│   ├── server.py              # FastAPI app: REST + WebSocket + Auth + Admin + Templates + Export
│   ├── models.py              # Pydantic models (Canvas, User, AdminUser, Template, etc.)
│   ├── auth.py                # JWT auth + role-based helpers (no default secret)
│   ├── export.py              # PDF and PPTX report generation
│   ├── ws_manager.py          # WebSocket connection manager (rooms, presence, heartbeat)
│   ├── parser.py              # Multi-format parser v7.0 (block architecture)
│   ├── ai_orchestrator.py     # Claude AI: Analyst-Cartographer-Strategist loop + critic integration
│   ├── ai_critic.py           # Strategic Auditor: validates canvas for omissions/contradictions
│   ├── ai_templates.py        # AI template generation from industry descriptions
│   ├── ai_summary.py          # AI executive summary generation from canvas responses
│   ├── ai_config.py           # AI feature flags and model configuration
│   ├── yjs_server.py          # Yjs CRDT relay server for conflict-free collaboration
│   ├── Dockerfile             # Backend container definition
│   ├── templates/             # Pre-built canvas template JSON files
│   ├── .env.example           # Environment variable template
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── App.js             # Router + AuthProvider + route guards
│   │   ├── contexts/
│   │   │   └── AuthContext.js      # JWT auth state (login, logout, role awareness)
│   │   ├── config/
│   │   │   └── api.js                 # Shared API URL configuration
│   │   ├── pages/
│   │   │   ├── Dashboard.jsx          # Canvas management + stats + admin link
│   │   │   ├── CanvasBuilder.jsx      # Text-to-canvas builder (AI + rule-based toggle)
│   │   │   ├── CanvasEngine.jsx       # Form-view canvas + export + AI summary
│   │   │   ├── SpatialCanvas.jsx      # Infinite canvas view (React Flow)
│   │   │   ├── CanvasAnalytics.jsx    # Analytics dashboard (completion, distributions)
│   │   │   ├── CanvasCompare.jsx      # Multi-canvas comparison with diff highlighting
│   │   │   ├── TemplateLibrary.jsx    # Browse templates + AI template generation
│   │   │   ├── AdminUsers.jsx         # Super admin user management portal
│   │   │   ├── Login.jsx              # User login (no register link)
│   │   │   └── ResponsesView.jsx      # Responses viewer (CSV injection-safe export)
│   │   ├── hooks/
│   │   │   ├── useCollaborativeCanvas.js  # WebSocket + debounce + 10s field locking
│   │   │   └── useSpatialLayout.js        # Config-to-ReactFlow node converter
│   │   ├── components/
│   │   │   ├── AppHeader.jsx          # Centered logo header
│   │   │   ├── ProtectedRoute.jsx     # Auth guard — redirects to /login
│   │   │   ├── AdminRoute.jsx         # Superadmin guard — redirects non-admins
│   │   │   ├── ErrorBoundary.jsx      # React error boundary
│   │   │   └── canvas/
│   │   │       ├── DynamicInput.jsx       # Component dispatcher (8 types, keyboard accessible)
│   │   │       ├── QuestionCard.jsx       # Question wrapper (React.memo optimized)
│   │   │       ├── SectionHeader.jsx      # Phase header
│   │   │       ├── SectionNode.jsx        # React Flow node with heatmap coloring
│   │   │       ├── QuestionNode.jsx       # React Flow question node
│   │   │       ├── RelationEdge.jsx       # Dependency arrow edge
│   │   │       ├── CanvasToolbar.jsx      # Zoom/minimap/heatmap controls
│   │   │       ├── CursorOverlay.jsx      # Remote typing indicators
│   │   │       ├── QualityReport.jsx      # AI audit score + issues panel
│   │   │       ├── ExecutiveSummary.jsx   # AI executive summary modal
│   │   │       └── ProgressBar.jsx        # Progress tracking
│   │   └── components/ui/            # Shadcn/UI component library (40+ files)
│   ├── .env.example
│   └── package.json
│
├── ARCHITECTURE.md       # System architecture deep-dive
├── DEPLOYMENT_GUIDE.md   # Deployment guide
├── CLAUDE.md             # Claude Code project context
└── README.md             # This file
```

---

## API Endpoints

### Authentication
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| `POST` | `/api/auth/login` | Public | Login (returns JWT token with role) |
| `GET` | `/api/auth/me` | Required | Get current user (includes role) |

> **Note**: There is no public `/api/auth/register` endpoint. Users are created by super admins only.

### Admin — User Management (Super Admin Only)
| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/admin/users` | List all users (excludes password hashes) |
| `POST` | `/api/admin/users` | Create user (name, email, password, role) |
| `PUT` | `/api/admin/users/:id` | Update user (partial: name, email, password, role) |
| `DELETE` | `/api/admin/users/:id` | Delete user (cannot delete yourself) |

### Canvas CRUD
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| `GET` | `/api/canvases` | Required | List canvases (superadmin: all; user: own only) |
| `POST` | `/api/canvases` | Required | Create a new canvas |
| `GET` | `/api/canvases/:id` | Public | Get canvas by ID (clients use this via shared link) |
| `DELETE` | `/api/canvases/:id` | Required | Delete canvas (superadmin: any; user: own only) |

### Templates
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| `GET` | `/api/templates` | Public | List all available templates |
| `GET` | `/api/templates/:id` | Public | Get template details |
| `POST` | `/api/templates/:id/create` | Required | Create canvas from template |

### Export
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| `GET` | `/api/canvases/:id/export/pdf` | Public | Download canvas as PDF |
| `GET` | `/api/canvases/:id/export/pptx` | Public | Download canvas as PPTX |

### Parser & AI
| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/parse` | Parse raw text into JSON config (rule-based v7.0 parser) |
| `POST` | `/api/parse/ai` | Parse raw text using AI orchestrator (Claude API, includes critic audit) |
| `POST` | `/api/templates/generate` | Generate canvas template from industry description (AI, requires auth) |
| `POST` | `/api/canvas/deploy` | Deploy parsed config as canvas (requires auth) |
| `POST` | `/api/canvas/save` | Save canvas answers (HTTP fallback) |
| `GET` | `/api/canvas/:id` | Get saved answers |
| `PUT` | `/api/canvases/:id/layout` | Update spatial layout positions (requires auth) |
| `POST` | `/api/parser/feedback` | Submit parser corrections |
| `GET` | `/api/parser/rules` | Get learned parser rules |

### Analytics & Comparison
| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/canvases/:id/analytics` | Aggregate analytics: completion by section, distributions, skip rates |
| `POST` | `/api/canvases/compare` | Compare 2-3 canvases side-by-side with diff detection |
| `GET` | `/api/canvases/:id/export/summary` | AI executive summary of canvas responses (requires AI enabled) |

### WebSocket
| Endpoint | Description |
|----------|-------------|
| `ws://host/api/ws/canvas/:id` | Real-time collaborative editing (anonymous) |
| `ws://host/api/ws/canvas/:id?token=JWT` | Authenticated real-time editing |
| `ws://host/api/ws/yjs/:id` | Yjs CRDT relay for conflict-free spatial sync |

---

## Database Schema (MongoDB)

### `users` Collection
```json
{
  "id": "uuid-string",
  "email": "user@example.com",
  "name": "User Name",
  "role": "user | superadmin",
  "password_hash": "bcrypt-hash",
  "created_at": "2026-03-23T00:00:00Z"
}
```

### `canvases` Collection
```json
{
  "id": "uuid-string",
  "client_name": "Inditech x AtliQ",
  "config": { "clientName": "...", "sections": ["..."] },
  "owner_id": "user-uuid (nullable)",
  "section_count": 5,
  "question_count": 20,
  "has_response": true,
  "completion_percentage": 65,
  "is_online": true,
  "last_activity": "2026-02-14T00:00:00Z",
  "created_at": "2026-02-13T00:00:00Z"
}
```

### `canvas_states` Collection
```json
{
  "id": "uuid-string",
  "canvas_id": "canvas-uuid",
  "client_name": "Inditech x AtliQ",
  "answers": { "q1": "Free text answer", "q2": "Option A", "q3": ["Tag1", "Tag2"] },
  "updated_at": "2026-02-14T00:10:00Z"
}
```

### `parser_rules` Collection
```json
{
  "type": "learned",
  "component_overrides": { "keyword": "component-type" },
  "icon_overrides": { "keyword": "LucideIconName" }
}
```

---

## Environment Variables

### Backend (`backend/.env`)
```bash
# Required
MONGO_URL="mongodb://localhost:27017"
DB_NAME="strategy_canvas"
JWT_SECRET="generate-with-python-c-import-secrets-print-secrets-token-hex-32"

# Required for first-time setup
SUPERADMIN_EMAIL="admin@yourcompany.com"
SUPERADMIN_PASSWORD="your-strong-password"

# Optional
CORS_ORIGINS="http://localhost:3000"
SUPERADMIN_NAME="Super Admin"

# AI Features (optional — rule-based parser works without these)
ANTHROPIC_API_KEY="sk-ant-..."
AI_ENABLED=true
AI_MODEL="claude-sonnet-4-6-20250514"
AI_MAX_TOKENS=4096
AI_TEMPERATURE=0.3
```

### Frontend (`frontend/.env`)
```bash
REACT_APP_BACKEND_URL=http://localhost:8001
```

---

## Security

- **No Default Secrets**: JWT_SECRET is required at startup — no fallback value. Super admin credentials must be explicitly configured via env vars.
- **Rate Limiting**: Public endpoints rate-limited via slowapi (30/min parse, 10/min AI, 60/min canvas read)
- **Non-Blocking AI**: All Claude API calls wrapped with `asyncio.to_thread()` to prevent event loop blocking under load
- **Role-Based Access Control**: Superadmin and user roles enforced at API level via JWT claims
- **24-Hour Token Expiry**: JWT tokens expire after 24 hours
- **No Public Registration**: Users can only be created by a super admin — prevents unauthorized access
- **CORS**: Explicit origin whitelist (never defaults to `*` in production)
- **Input Validation**: Field IDs sanitized to prevent MongoDB injection, canvas config validated via Pydantic
- **CSV Injection Prevention**: Exported CSV data sanitized against formula injection (`=`, `+`, `-`, `@`)
- **Error Sanitization**: 5xx responses return generic messages — internal error details are logged server-side only
- **WebSocket Security**: Optional JWT auth via query parameter, heartbeat ping/pong (30s interval), 10s field locking
- **Keyboard Accessibility**: Radio card inputs support Enter/Space key activation with proper ARIA roles
- **Focus Management**: Modal dialogs trap focus and support Escape key dismissal
- **Lazy Loading**: Page components loaded on demand to reduce initial bundle size
- **Admin Self-Delete Protection**: Super admins cannot delete their own account

---

## Deployment

### Docker (recommended)
```bash
docker-compose up --build
```
Frontend on port 80, backend on port 8001, MongoDB on 27017. See `docker-compose.yml` for full configuration.

### Manual
See [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md) for complete instructions covering:
- MongoDB Atlas setup (free tier)
- Backend deployment (Railway, Render, Fly.io)
- Frontend deployment (Netlify)
- Super admin credential configuration
- WebSocket proxy configuration
- Cost breakdown ($0-5/month)

---

## License

Proprietary — AtliQ Technologies. All rights reserved.
