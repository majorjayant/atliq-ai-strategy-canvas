# Strategy Canvas Generator

**A self-learning SaaS platform that converts raw text questionnaires into interactive, real-time collaborative strategy canvases.**

Built by AtliQ Technologies, this platform enables consulting firms to generate dynamic, shareable strategy canvases from plain text — no coding required. Canvases support real-time collaborative editing via WebSockets, ensuring multiple stakeholders can work simultaneously with live sync.

---

## What Makes This Unique

| Feature | Description |
|---------|-------------|
| **Multi-Format Parser (v7.0)** | Handles 10+ text formats — from structured phases to messy Zoom transcripts — with block-based preprocessing |
| **Self-Learning** | The parser improves over time by learning from every canvas created, refining component type selection |
| **8 Auto-Detected Input Types** | Sliders, date ranges, tag inputs, dropdowns, Likert scales, radio cards, multi-select, textarea — all inferred from text |
| **Real-Time Collaborative Editing** | Google Docs-style live sync — changes by User A appear instantly for User B via WebSockets |
| **Debounced Field Sync** | 600ms debounce prevents partial-text broadcasts; field-level locking stops remote overwrites while you type |
| **Live Presence** | See how many users are viewing a canvas in real-time, with typing indicators |
| **Shareable Links** | One-click shareable URLs for each canvas |

---

## Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend** | React 19 + Tailwind CSS + Shadcn/UI | Responsive dark-themed UI |
| **Backend** | FastAPI (Python) | REST API + WebSocket server |
| **Database** | MongoDB (pymongo) | Canvas configs, responses, learning data |
| **Real-Time** | WebSockets (native FastAPI) | Debounced field-level sync, presence, typing |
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

# Create .env
echo 'MONGO_URL="mongodb://localhost:27017"' > .env
echo 'DB_NAME="strategy_canvas"' >> .env
echo 'CORS_ORIGINS="*"' >> .env

uvicorn server:app --host 0.0.0.0 --port 8001 --reload
```

### Frontend Setup
```bash
cd frontend
yarn install

# Create .env
echo 'REACT_APP_BACKEND_URL=http://localhost:8001' > .env

yarn start
```

Open `http://localhost:3000` — you're live.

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

## How It Works

### 1. Paste Raw Text (Builder Page)

Paste any format — structured or conversational. Example (Gold Standard):
```
Phase 1: Infrastructure

1. Peak Load Management: How do you handle extreme traffic spikes?

Options (radio-card):
* Horizontal Auto-scaling
* Static Clusters
* Serverless
* Manual Intervention

Reasoning: Determines infrastructure elasticity.
```

Or shorthand:
```
Traffic Surge: Radio-card [Auto, Static, Serverless, Manual]
Data Focus: Multi-select [Streaming, ML, Warehouse]
Delivery Tags: Tagify (Suggestions: Route-opt, Weather, Safety)
Security Rating: Likert 1-5 (Encryption maturity)
```

### 2. Parser v7.0 Auto-Detects UI Components

The block-based parser preprocesses text (merging Options headers with their bullet items across blank lines), classifies blocks, and infers component types from explicit annotations and natural language cues:

| Detection Method | Component Type | Trigger Examples |
|-----------------|---------------|-----------------|
| Explicit annotation | `radio-card` | `Options (radio-card):`, `Type: radio-card` |
| Explicit annotation | `multi-select` | `Options (multi-select):`, `Component: multi-select` |
| Explicit annotation | `tagify` | `Options (tagify):`, `[Suggestions: ...]` |
| Explicit annotation | `slider` | `Options (slider):`, `[0: Label] -- [100: Label]` |
| Explicit annotation | `likert` | `Options (likert):`, `1 (Low) -- 5 (High)` |
| Explicit annotation | `date-range` | `Options (date-range):`, `[Start Date] to [End Date]` |
| Explicit annotation | `dropdown` | `Options (dropdown):` |
| NL cue | `radio-card` | "pick one", "choose one", "select one" |
| NL cue | `multi-select` | "select all", "all that apply", "check all" |
| NL cue | `tagify` | "list some tags", "throw some tags", "drop some tags" |
| NL cue | `slider` | "on a scale of 0", "how deep", "to what extent" |
| NL cue | `likert` | "rate your", "from 1 to 5", "maturity" |
| NL cue | `date-range` | "date range", "start date", "when do you expect" |
| NL cue | `dropdown` | "choose from", "select from", "engagement model" |
| Fallback | `textarea` | Everything else |

### 3. Canvas Renders with Live Collaboration
- Each question gets the correct input component
- Multiple users can edit simultaneously via WebSocket
- Field updates are **debounced (600ms)** — no partial-text broadcasts
- **Field-level locking** — if you're typing, remote updates for that field are ignored
- Typing indicators show when someone is editing a field
- Auto-save persists every change to MongoDB

### 4. Self-Learning Loop
Every canvas created stores its raw text + generated config in MongoDB's `learning_examples` collection. The parser reads these examples on the next parse, improving its keyword-to-component mapping over time.

---

## Project Structure

```
/app/
├── backend/
│   ├── server.py              # FastAPI app: REST + WebSocket endpoints
│   ├── ws_manager.py          # WebSocket connection manager (rooms, presence)
│   ├── parser.py              # Multi-format parser v7.0 (block architecture)
│   ├── generate_canvas.py     # CLI canvas generator tool
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── App.js             # Router: Dashboard, Builder, Canvas Engine
│   │   ├── pages/
│   │   │   ├── Dashboard.jsx      # Canvas management dashboard
│   │   │   ├── CanvasBuilder.jsx  # Text-to-canvas builder
│   │   │   ├── CanvasEngine.jsx   # Real-time collaborative canvas
│   │   │   └── ResponsesView.jsx  # Responses viewer
│   │   ├── hooks/
│   │   │   ├── useCanvasState.js          # HTTP-based state (legacy)
│   │   │   └── useCollaborativeCanvas.js  # WebSocket state + debounce + field locking
│   │   ├── components/
│   │   │   ├── Header.jsx         # Centered logo header
│   │   │   ├── CanvasFooter.jsx   # Branded footer
│   │   │   ├── ErrorBoundary.jsx  # React error boundary
│   │   │   └── canvas/
│   │   │       ├── DynamicInput.jsx    # Component dispatcher (8 types)
│   │   │       ├── QuestionCard.jsx    # Question wrapper + typing indicator
│   │   │       ├── SectionHeader.jsx   # Phase header
│   │   │       └── ProgressBar.jsx     # Progress tracking
│   │   └── components/ui/        # Shadcn/UI component library
│   └── package.json
│
├── ARCHITECTURE.md       # System architecture deep-dive
├── DEPLOYMENT_GUIDE.md   # Deployment guide
└── README.md             # This file
```

---

## API Endpoints

### REST API

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/canvases` | List all canvases |
| `POST` | `/api/canvases` | Create a new canvas |
| `GET` | `/api/canvases/:id` | Get canvas by ID |
| `DELETE` | `/api/canvases/:id` | Delete canvas + responses |
| `POST` | `/api/parse` | Parse raw text into JSON config (v7.0 parser) |
| `POST` | `/api/canvas/deploy` | Deploy parsed config as canvas |
| `POST` | `/api/canvas/save` | Save canvas answers (HTTP fallback) |
| `GET` | `/api/canvas/:id` | Get saved answers |
| `POST` | `/api/parser/feedback` | Submit parser corrections |
| `GET` | `/api/parser/rules` | Get learned parser rules |

### WebSocket API

| Endpoint | Description |
|----------|-------------|
| `ws://host/api/ws/canvas/:id` | Real-time collaborative editing |

#### WebSocket Messages

**Client to Server:**
```json
{"type": "field_update", "field_id": "q1", "value": "My answer", "client_name": "Team A"}
{"type": "typing", "field_id": "q1"}
```

**Server to Client:**
```json
{"type": "connected", "user_id": "user-a1b2c3d4"}
{"type": "presence", "online_count": 3, "users": ["user-a1b2", "user-c3d4", "user-e5f6"]}
{"type": "field_update", "field_id": "q1", "value": "Their answer", "user_id": "user-c3d4", "timestamp": "..."}
{"type": "typing", "field_id": "q1", "user_id": "user-c3d4"}
```

---

## Database Schema (MongoDB)

### `canvases` Collection
```json
{
  "id": "uuid-string",
  "client_name": "Inditech x AtliQ",
  "config": { "clientName": "...", "sections": [...] },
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

## Collaborative Editing — How It Works

```
  User A (Browser)                     Server (FastAPI)                    User B (Browser)
       │                                     │                                  │
       │── WebSocket Connect ──────────────>│<── WebSocket Connect ────────────│
       │<── {type: "connected"} ────────────│──> {type: "connected"} ────────>│
       │<── {type: "presence", count: 2} ───│──> {type: "presence", count: 2} >│
       │                                     │                                  │
       │   User A types in Q1...             │                                  │
       │   (local state updates instantly)   │                                  │
       │                                     │                                  │
       │   ...600ms debounce passes...       │                                  │
       │                                     │                                  │
       │── {type: "field_update",            │                                  │
       │    field_id: "q1",                  │                                  │
       │    value: "Full answer"} ─────────>│                                  │
       │                                     │── Save to MongoDB               │
       │                                     │──> {type: "field_update",       │
       │                                     │     field_id: "q1",             │
       │                                     │     value: "Full answer"} ─────>│
       │                                     │                                  │
       │                                     │   User B sees complete text     │
       │                                     │   (not partial keystrokes)      │
```

**Key Design Decisions:**

| Decision | Choice | Why |
|----------|--------|-----|
| Sync granularity | Field-level | Minimizes data transfer, avoids full-form overwrites |
| Broadcast debounce | 600ms per field | Prevents partial-text artifacts when multiple users type simultaneously |
| Field locking | Local lock while typing (3s auto-release) | Ignores remote updates for a field the user is actively editing |
| Persistence | Server-side on every broadcast | No data loss on disconnects |
| Conflict resolution | Last-write-wins per field | Simple, works for typical use. Fields are independent. |
| Reconnection | Auto-reconnect after 2s | Handles network blips gracefully |
| Fallback | HTTP auto-save if WS is down | Works even when WebSocket fails |
| User identity | Server-assigned random ID | No auth required, anonymous collaboration |

---

## Pre-Loaded Training Canvases

| # | Client Canvas | Questions | Component Types Used |
|---|---------------|-----------|---------------------|
| 1 | Inditech x AtliQ | 20 across 5 phases | textarea, radio-card |
| 2 | DesiTicketWala x AtliQ | 10 across 2 phases | slider, date-range, tagify, dropdown, radio |
| 3 | Wellness Empowered x AtliQ | 10 across 4 phases | radio, date-range, tagify, dropdown, slider |
| 4 | Seabridge Sustainability x AtliQ | 10 across 2 phases | date-range, radio, slider-dollar |
| 5 | ChessGuru x AtliQ | 10 across 5 phases | slider-ELO, slider-min, slider-sensitivity, tagify, date-range |

These serve as training data for the self-learning parser.

---

## Environment Variables

### Backend (`backend/.env`)
```
MONGO_URL="mongodb://localhost:27017"
DB_NAME="strategy_canvas"
CORS_ORIGINS="*"
```

### Frontend (`frontend/.env`)
```
REACT_APP_BACKEND_URL=http://localhost:8001
```

---

## Deployment

See [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md) for complete instructions covering:
- MongoDB Atlas setup (free tier)
- Backend deployment (Railway, Render, Fly.io)
- Frontend deployment (Netlify)
- WebSocket proxy configuration
- Cost breakdown ($0-5/month)

---

## License

Proprietary — AtliQ Technologies. All rights reserved.
