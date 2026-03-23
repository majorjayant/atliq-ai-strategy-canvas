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
| **User Authentication** | JWT-based signup/login with canvas ownership and permission-based access |
| **Canvas Templates** | Pre-built strategy templates (SWOT, OKR, Business Model Canvas, Porter's Five Forces, Sprint Retrospective) |
| **Export (PDF & PPTX)** | Download completed canvases as PDF reports or PowerPoint presentations |
| **Debounced Field Sync** | 600ms debounce prevents partial-text broadcasts; field-level locking stops remote overwrites while you type |
| **Live Presence** | See how many users are viewing a canvas in real-time, with typing indicators |
| **WebSocket Heartbeat** | 30-second ping/pong keepalive detects and removes dead connections |
| **Shareable Links** | One-click shareable URLs for each canvas |

---

## Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend** | React 19 + Tailwind CSS + Shadcn/UI | Responsive dark-themed UI |
| **Backend** | FastAPI (Python) | REST API + WebSocket server |
| **Database** | MongoDB (Motor async driver) | Canvas configs, responses, users, learning data |
| **Real-Time** | WebSockets (native FastAPI) | Debounced field-level sync, presence, typing |
| **Auth** | JWT (PyJWT) + bcrypt | User registration, login, token-based access |
| **Export** | ReportLab (PDF) + python-pptx (PPTX) | Server-side document generation |
| **Parser** | Rule-based Python v7.0 (block architecture) | Multi-format text analysis, component inference |

---

## Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+ / Yarn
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

### Frontend Setup
```bash
cd frontend
yarn install

# Create .env (see frontend/.env.example)
cp .env.example .env

yarn start
```

Open `http://localhost:3000` — you're live.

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

## Authentication

The platform supports optional JWT-based authentication:

- **Register**: `POST /api/auth/register` with email, password, name
- **Login**: `POST /api/auth/login` with email, password
- **Authenticated users**: See only their own canvases, with ownership-based delete permissions
- **Guest access**: All canvas viewing and editing works without authentication
- **WebSocket auth**: JWT token passed as query parameter for authenticated real-time editing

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
│   ├── server.py              # FastAPI app: REST + WebSocket + Auth + Templates + Export
│   ├── models.py              # Pydantic models (Canvas, User, Template, etc.)
│   ├── auth.py                # JWT authentication utilities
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
│   │   ├── App.js             # Router + AuthProvider
│   │   ├── contexts/
│   │   │   └── AuthContext.js      # JWT auth state management
│   │   ├── pages/
│   │   │   ├── Dashboard.jsx       # Canvas management + templates CTA
│   │   │   ├── CanvasBuilder.jsx   # Text-to-canvas builder
│   │   │   ├── CanvasEngine.jsx    # Real-time canvas + export buttons
│   │   │   ├── TemplateLibrary.jsx # Browse and use templates
│   │   │   ├── Login.jsx           # User login
│   │   │   ├── Register.jsx        # User registration
│   │   │   └── ResponsesView.jsx   # Responses viewer
│   │   ├── hooks/
│   │   │   └── useCollaborativeCanvas.js  # WebSocket + debounce + field locking + JWT
│   │   ├── components/
│   │   │   ├── AppHeader.jsx       # Centered logo header
│   │   │   ├── CanvasFooter.jsx    # Branded footer
│   │   │   ├── ErrorBoundary.jsx   # React error boundary
│   │   │   └── canvas/
│   │   │       ├── DynamicInput.jsx    # Component dispatcher (8 types)
│   │   │       ├── QuestionCard.jsx    # Question wrapper (React.memo optimized)
│   │   │       ├── SectionHeader.jsx   # Phase header
│   │   │       └── ProgressBar.jsx     # Progress tracking
│   │   └── components/ui/        # Shadcn/UI component library
│   ├── .env.example
│   └── package.json
│
├── ARCHITECTURE.md       # System architecture deep-dive
├── DEPLOYMENT_GUIDE.md   # Deployment guide
└── README.md             # This file
```

---

## API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/auth/register` | Register new user (email, password, name) |
| `POST` | `/api/auth/login` | Login (returns JWT token) |
| `GET` | `/api/auth/me` | Get current user (requires auth) |

### Canvas CRUD
| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/canvases` | List canvases (filtered by owner if authenticated) |
| `POST` | `/api/canvases` | Create a new canvas |
| `GET` | `/api/canvases/:id` | Get canvas by ID |
| `DELETE` | `/api/canvases/:id` | Delete canvas + responses (owner only) |

### Templates
| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/templates` | List all available templates |
| `GET` | `/api/templates/:id` | Get template details |
| `POST` | `/api/templates/:id/create` | Create canvas from template |

### Export
| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/canvases/:id/export/pdf` | Download canvas as PDF |
| `GET` | `/api/canvases/:id/export/pptx` | Download canvas as PPTX |

### Parser & State
| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/parse` | Parse raw text into JSON config (v7.0 parser) |
| `POST` | `/api/canvas/deploy` | Deploy parsed config as canvas |
| `POST` | `/api/canvas/save` | Save canvas answers (HTTP fallback) |
| `GET` | `/api/canvas/:id` | Get saved answers |
| `POST` | `/api/parser/feedback` | Submit parser corrections |
| `GET` | `/api/parser/rules` | Get learned parser rules |

### WebSocket
| Endpoint | Description |
|----------|-------------|
| `ws://host/api/ws/canvas/:id` | Real-time collaborative editing |
| `ws://host/api/ws/canvas/:id?token=JWT` | Authenticated real-time editing |

---

## Database Schema (MongoDB)

### `users` Collection
```json
{
  "id": "uuid-string",
  "email": "user@example.com",
  "name": "User Name",
  "password_hash": "bcrypt-hash",
  "created_at": "2026-03-23T00:00:00Z"
}
```

### `canvases` Collection
```json
{
  "id": "uuid-string",
  "client_name": "Inditech x AtliQ",
  "config": { "clientName": "...", "sections": [...] },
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
```

### Frontend (`frontend/.env`)
```
REACT_APP_BACKEND_URL=http://localhost:8001
```

---

## Security

- **CORS**: Explicit origin whitelist (never defaults to `*` in production)
- **Authentication**: JWT tokens with 72-hour expiry, bcrypt password hashing
- **Input Validation**: Field IDs sanitized to prevent MongoDB injection, canvas config validated via Pydantic
- **WebSocket Security**: Optional JWT auth via query parameter, heartbeat ping/pong (30s interval)
- **Environment Safety**: Required env vars validated at startup with clear error messages

---

## Deployment

See [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md) for complete instructions covering:
- MongoDB Atlas setup (free tier)
- Backend deployment (Railway, Render, Fly.io)
- Frontend deployment (Netlify)
- WebSocket proxy configuration
- JWT_SECRET and auth configuration
- Cost breakdown ($0-5/month)

---

## License

Proprietary — AtliQ Technologies. All rights reserved.
