# Strategy Canvas Generator

**A self-learning SaaS platform that converts raw text questionnaires into interactive, real-time collaborative strategy canvases.**

Built by AtliQ Technologies, this platform enables consulting firms to generate dynamic, shareable strategy canvases from plain text — no coding required. Canvases support real-time collaborative editing via WebSockets, ensuring multiple stakeholders can work simultaneously with live sync.

---

## What Makes This Unique

| Feature | Description |
|---------|-------------|
| **Text-to-Canvas** | Paste raw text with phases and questions, get a fully interactive form with smart UI components |
| **Self-Learning Parser** | The parser improves over time by learning from every canvas created, refining component type selection |
| **10+ Auto-Detected Input Types** | Sliders, date ranges, tag inputs, dropdowns, Likert scales, radio cards — all detected from text keywords |
| **Real-Time Collaborative Editing** | Google Docs-style live sync — changes by User A appear instantly for User B via WebSockets |
| **Live Presence** | See how many users are viewing a canvas in real-time, with typing indicators |
| **Shareable Links** | One-click shareable URLs for each canvas |
| **Strategic Snapshot** | Auto-generated summary of all responses, updated live |

---

## Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend** | React 19 + Tailwind CSS + Shadcn/UI | Responsive dark-themed UI |
| **Backend** | FastAPI (Python) | REST API + WebSocket server |
| **Database** | MongoDB (motor async driver) | Canvas configs, responses, learning data |
| **Real-Time** | WebSockets (native FastAPI) | Field-level live sync, presence, typing |
| **Parser** | Rule-based Python (self-learning) | Text analysis, component inference |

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

## How It Works

### 1. Paste Raw Text (Builder Page)
```
Phase 1: Strategic Discovery
We need to understand your business landscape.

1. Vision & Mission: What are your company's core strategic goals?
   Are you focused on expanding markets, deepening existing ones?
   Options: A) Market Expansion B) Market Deepening C) Diversification D) Consolidation
   Reasoning: Understanding direction helps us align AI strategy.

2. Budget Allocation: What percentage of revenue goes to tech?
   Slide from 0% to 30%.
```

### 2. Parser Auto-Detects UI Components
The self-learning parser analyzes each question's text and automatically selects the best input type:

| Detected Keyword/Pattern | Component Type | Example |
|--------------------------|---------------|---------|
| Options: A) B) C) D) | `radio-card` | Single-choice cards |
| "select all", "multiple" | `multi-select` | Chip-based multi-select |
| "slide", "percentage", "%" | `slider` | Range slider with labels |
| "tags", "list of", "specify" | `tagify` | Tag input with suggestions |
| "date", "timeline", "when" | `date-range` | Start/end date picker |
| "choose", "pick one" | `dropdown` | Select dropdown |
| "rate", "scale", "1 to 5" | `likert` | Likert scale buttons |
| Everything else | `textarea` | Free-text area |

### 3. Canvas Renders with Live Collaboration
- Each question gets the correct input component
- Multiple users can edit simultaneously via WebSocket
- Changes sync in real-time across all connected browsers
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
│   ├── parser.py              # Self-learning text parser engine
│   ├── generate_canvas.py     # CLI canvas generator tool
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── App.js             # Router: Dashboard, Builder, Canvas Engine
│   │   ├── App.css
│   │   ├── pages/
│   │   │   ├── Dashboard.jsx      # Canvas management dashboard
│   │   │   ├── CanvasBuilder.jsx  # Text-to-canvas builder
│   │   │   └── CanvasEngine.jsx   # Real-time collaborative canvas
│   │   ├── hooks/
│   │   │   ├── useCanvasState.js          # HTTP-based state (legacy)
│   │   │   └── useCollaborativeCanvas.js  # WebSocket-based live state
│   │   ├── components/
│   │   │   ├── AppHeader.jsx      # Centered logo header
│   │   │   ├── CanvasFooter.jsx   # Branded footer
│   │   │   ├── ErrorBoundary.jsx  # React error boundary
│   │   │   └── canvas/
│   │   │       ├── DynamicInput.jsx    # Component dispatcher (10+ types)
│   │   │       ├── QuestionCard.jsx    # Question wrapper
│   │   │       ├── SectionHeader.jsx   # Phase header
│   │   │       └── ProgressBar.jsx     # Progress tracking
│   │   └── components/ui/        # Shadcn/UI component library
│   └── package.json
│
├── ARCHITECTURE.md       # System architecture deep-dive
├── DEPLOYMENT_GUIDE.md   # Netlify + Railway/Render deployment guide
├── USER_GUIDE.md         # End-user documentation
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
| `POST` | `/api/parse` | Parse raw text into JSON config |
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

**Client → Server:**
```json
{"type": "field_update", "field_id": "q1", "value": "My answer", "client_name": "Team A"}
{"type": "typing", "field_id": "q1"}
```

**Server → Client:**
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

## Collaborative Editing — How It Works

```
  User A (Browser)                     Server (FastAPI)                    User B (Browser)
       │                                     │                                  │
       │── WebSocket Connect ──────────────▶│◀── WebSocket Connect ────────────│
       │◀── {type: "connected"} ───────────│──▶ {type: "connected"} ─────────▶│
       │◀── {type: "presence", count: 2} ──│──▶ {type: "presence", count: 2} ▶│
       │                                     │                                  │
       │── {type: "field_update",            │                                  │
       │    field_id: "q1",                  │                                  │
       │    value: "My answer"} ───────────▶│                                  │
       │                                     │── Save to MongoDB ──────────────▶│ (DB)
       │                                     │──▶ {type: "field_update",         │
       │                                     │     field_id: "q1",              │
       │                                     │     value: "My answer"} ────────▶│
       │                                     │                                  │
       │                                     │          User B sees "My answer" │
       │                                     │          instantly — no refresh!  │
```

**Key Design Decisions:**
- **Field-level granularity**: Only the changed field syncs, not the entire form
- **Optimistic updates**: Local state updates immediately, broadcast happens async
- **Auto-reconnect**: WebSocket reconnects after 2s on disconnect
- **HTTP fallback**: If WebSocket fails, falls back to HTTP auto-save (800ms debounce)
- **Server-side persistence**: Every WebSocket field update is persisted to MongoDB immediately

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
