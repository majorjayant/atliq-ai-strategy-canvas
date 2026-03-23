# Strategy Canvas Generator

**A self-learning SaaS platform that converts raw text questionnaires into interactive, real-time collaborative strategy canvases.**

Built by AtliQ Technologies, this platform enables consulting firms to generate dynamic, shareable strategy canvases from plain text — no coding required. Canvases support real-time collaborative editing via WebSockets, ensuring multiple stakeholders can work simultaneously with live sync.

---

## Features

| Feature | Description |
|---------|-------------|
| **Multi-Format Parser (v7.0)** | Handles 10+ text formats — from structured phases to messy Zoom transcripts — with block-based preprocessing |
| **Self-Learning** | The parser improves over time by learning from every canvas created, refining component type selection |
| **8 Auto-Detected Input Types** | Sliders, date ranges, tag inputs, dropdowns, Likert scales, radio cards, multi-select, textarea — all inferred from text |
| **Real-Time Collaborative Editing** | Google Docs-style live sync — changes by User A appear instantly for User B via WebSockets |
| **Role-Based Access Control** | Super admin manages all users & canvases; regular users manage only their own; clients access via shared link without login |
| **Super Admin Portal** | Create, edit, delete platform users from `/admin/users` — no public registration |
| **Canvas Templates** | Pre-built strategy templates (SWOT, OKR, Business Model Canvas, Porter's Five Forces, Sprint Retrospective) |
| **Export (PDF & PPTX)** | Download completed canvases as PDF reports or PowerPoint presentations |
| **Debounced Field Sync** | 600ms debounce prevents partial-text broadcasts; field-level locking stops remote overwrites while you type |
| **Live Presence** | See how many users are viewing a canvas in real-time, with typing indicators |
| **WebSocket Heartbeat** | 30-second ping/pong keepalive detects and removes dead connections |
| **Shareable Links** | One-click shareable URLs for each canvas — clients answer without needing an account |
| **Toggleable Radio Cards** | Radio card selections can be deselected by clicking again |

---

## Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend** | React 19 + Tailwind CSS + Shadcn/UI | Responsive dark-themed UI |
| **Backend** | FastAPI (Python) | REST API + WebSocket server |
| **Database** | MongoDB (Motor async driver) | Canvas configs, responses, users, learning data |
| **Real-Time** | WebSockets (native FastAPI) | Debounced field-level sync, presence, typing |
| **Auth** | JWT (PyJWT) + bcrypt | Role-based login, token-based access (superadmin/user) |
| **Export** | ReportLab (PDF) + python-pptx (PPTX) | Server-side document generation |
| **Parser** | Rule-based Python v7.0 (block architecture) | Multi-format text analysis, component inference |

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

### Super Admin Defaults

| Field | Default Value | Env Var Override |
|-------|---------------|------------------|
| Email | `admin@atliq.com` | `SUPERADMIN_EMAIL` |
| Password | `AtliQ@Super2024` | `SUPERADMIN_PASSWORD` |
| Name | `Super Admin` | `SUPERADMIN_NAME` |

> **Important**: Change the default credentials in production via environment variables.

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
│   ├── auth.py                # JWT auth + role-based helpers (get_current_user, require_superadmin)
│   ├── export.py              # PDF and PPTX report generation
│   ├── ws_manager.py          # WebSocket connection manager (rooms, presence, heartbeat)
│   ├── parser.py              # Multi-format parser v7.0 (block architecture)
│   ├── templates/             # Pre-built canvas template JSON files
│   │   ├── swot_analysis.json
│   │   ├── okr_planning.json
│   │   ├── business_model_canvas.json
│   │   ├── porters_five_forces.json
│   │   └── sprint_retrospective.json
│   ├── .env.example           # Environment variable template
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── App.js             # Router + AuthProvider + route guards
│   │   ├── contexts/
│   │   │   └── AuthContext.js      # JWT auth state (login, logout, role awareness)
│   │   ├── pages/
│   │   │   ├── Dashboard.jsx       # Canvas management + stats + admin link
│   │   │   ├── CanvasBuilder.jsx   # Text-to-canvas builder
│   │   │   ├── CanvasEngine.jsx    # Real-time canvas + export buttons
│   │   │   ├── TemplateLibrary.jsx # Browse and use templates
│   │   │   ├── AdminUsers.jsx      # Super admin user management portal
│   │   │   ├── Login.jsx           # User login (no register link)
│   │   │   └── ResponsesView.jsx   # Responses viewer
│   │   ├── hooks/
│   │   │   └── useCollaborativeCanvas.js  # WebSocket + debounce + field locking + JWT
│   │   ├── components/
│   │   │   ├── AppHeader.jsx       # Centered logo header
│   │   │   ├── ProtectedRoute.jsx  # Auth guard — redirects to /login
│   │   │   ├── AdminRoute.jsx      # Superadmin guard — redirects non-admins
│   │   │   ├── ErrorBoundary.jsx   # React error boundary
│   │   │   └── canvas/
│   │   │       ├── DynamicInput.jsx    # Component dispatcher (8 types, toggleable radio)
│   │   │       ├── QuestionCard.jsx    # Question wrapper (React.memo optimized)
│   │   │       ├── SectionHeader.jsx   # Phase header
│   │   │       └── ProgressBar.jsx     # Progress tracking
│   │   └── components/ui/        # Shadcn/UI component library (40+ files)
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

### Parser & State
| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/parse` | Parse raw text into JSON config (v7.0 parser) |
| `POST` | `/api/canvas/deploy` | Deploy parsed config as canvas (requires auth) |
| `POST` | `/api/canvas/save` | Save canvas answers (HTTP fallback) |
| `GET` | `/api/canvas/:id` | Get saved answers |
| `POST` | `/api/parser/feedback` | Submit parser corrections |
| `GET` | `/api/parser/rules` | Get learned parser rules |

### WebSocket
| Endpoint | Description |
|----------|-------------|
| `ws://host/api/ws/canvas/:id` | Real-time collaborative editing (anonymous) |
| `ws://host/api/ws/canvas/:id?token=JWT` | Authenticated real-time editing |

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
```
MONGO_URL="mongodb://localhost:27017"
DB_NAME="strategy_canvas"
CORS_ORIGINS="http://localhost:3000"
JWT_SECRET="your-secret-key-change-in-production"

# Super Admin (optional — defaults shown)
SUPERADMIN_EMAIL="admin@atliq.com"
SUPERADMIN_PASSWORD="AtliQ@Super2024"
SUPERADMIN_NAME="Super Admin"
```

### Frontend (`frontend/.env`)
```
REACT_APP_BACKEND_URL=http://localhost:8001
```

---

## Security

- **Role-Based Access Control**: Superadmin and user roles enforced at API level via JWT claims
- **No Public Registration**: Users can only be created by a super admin — prevents unauthorized access
- **CORS**: Explicit origin whitelist (never defaults to `*` in production)
- **Authentication**: JWT tokens with role claim, 72-hour expiry, bcrypt password hashing
- **Input Validation**: Field IDs sanitized to prevent MongoDB injection, canvas config validated via Pydantic
- **WebSocket Security**: Optional JWT auth via query parameter, heartbeat ping/pong (30s interval)
- **Environment Safety**: Required env vars validated at startup with clear error messages
- **Admin Self-Delete Protection**: Super admins cannot delete their own account

---

## Deployment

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
