# System Architecture — Strategy Canvas Generator v3.0

## High-Level Architecture

```
┌──────────────────────────────────────────────────────────────────────────────┐
│                           CLIENT LAYER                                       │
│                                                                              │
│  ┌────────────┐  ┌──────────────┐  ┌──────────────────────────────────────┐ │
│  │ Dashboard   │  │ Canvas       │  │ Canvas Engine (Real-Time)            │ │
│  │ /           │  │ Builder      │  │ /canvas/:id                         │ │
│  │             │  │ /builder     │  │                                      │ │
│  │ • List all  │  │ • Paste text │  │ • WebSocket live sync               │ │
│  │ • Search    │  │ • Parse      │  │ • 10+ dynamic input types           │ │
│  │ • Stats     │  │ • Deploy     │  │ • Typing indicators                 │ │
│  │ • Delete    │  │              │  │ • Online presence                   │ │
│  │ • Share     │  │              │  │ • Strategic snapshot                │ │
│  └────────────┘  └──────────────┘  └──────────────────────────────────────┘ │
│         │                │                        │          │               │
│      HTTP GET        HTTP POST               WebSocket    HTTP (fallback)   │
└─────────┼────────────────┼────────────────────────┼──────────┼───────────────┘
          │                │                        │          │
          ▼                ▼                        ▼          ▼
┌──────────────────────────────────────────────────────────────────────────────┐
│                        API GATEWAY LAYER                                     │
│                                                                              │
│  FastAPI Application (port 8001)                                             │
│                                                                              │
│  ┌─── REST API Router (/api) ────────────────────────────────────────────┐  │
│  │ GET  /canvases          List canvases                                 │  │
│  │ POST /canvases          Create canvas                                 │  │
│  │ GET  /canvases/:id      Get canvas                                    │  │
│  │ DEL  /canvases/:id      Delete canvas                                 │  │
│  │ POST /parse             Parse raw text                                │  │
│  │ POST /canvas/deploy     Deploy parsed canvas                          │  │
│  │ POST /canvas/save       Save answers (HTTP)                           │  │
│  │ GET  /canvas/:id        Get saved answers                             │  │
│  │ POST /parser/feedback   Submit corrections                            │  │
│  │ GET  /parser/rules      Get learned rules                             │  │
│  └───────────────────────────────────────────────────────────────────────┘  │
│                                                                              │
│  ┌─── WebSocket Endpoint ────────────────────────────────────────────────┐  │
│  │ WS /api/ws/canvas/:id                                                 │  │
│  │                                                                       │  │
│  │ ConnectionManager                                                     │  │
│  │  ├── rooms: Dict[canvas_id, Set[WebSocket]]                          │  │
│  │  ├── user_info: Dict[canvas_id, Dict[ws, {user_id, connected_at}]]  │  │
│  │  ├── connect(ws, canvas_id, user_id)                                 │  │
│  │  ├── disconnect(ws, canvas_id)                                       │  │
│  │  ├── broadcast_field_update(canvas_id, sender, field, value, uid)    │  │
│  │  ├── broadcast_typing(canvas_id, sender, field_id, uid)              │  │
│  │  └── _broadcast_presence(canvas_id)                                  │  │
│  └───────────────────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────────────────┘
          │                │                        │
          ▼                ▼                        ▼
┌──────────────────────────────────────────────────────────────────────────────┐
│                       BUSINESS LOGIC LAYER                                   │
│                                                                              │
│  ┌─── Self-Learning Parser ──────────────────────────────────────────────┐  │
│  │ parser.py — StrategyCanvasParser                                      │  │
│  │                                                                       │  │
│  │ 1. Phase Detection (regex: "Phase N: Title")                         │  │
│  │ 2. Question Extraction (regex: "N. Label: Description")              │  │
│  │ 3. Component Inference (keyword → component type)                    │  │
│  │    ├── textarea (default)                                            │  │
│  │    ├── radio-card (options detected)                                 │  │
│  │    ├── multi-select ("select all", "multiple")                       │  │
│  │    ├── slider (%, budget, ELO, minutes)                              │  │
│  │    ├── tagify (tags, list, specify)                                  │  │
│  │    ├── date-range (date, timeline, when)                             │  │
│  │    ├── dropdown (choose, pick one)                                   │  │
│  │    └── likert (rate, scale, 1-5)                                     │  │
│  │ 4. Slider Preset Detection                                           │  │
│  │    ├── percentage (0-100, step 5, unit %)                            │  │
│  │    ├── fee (0-30, step 0.5, unit %)                                  │  │
│  │    ├── minutes (0-120, step 5, unit min)                             │  │
│  │    ├── elo (0-3000, step 50, unit ELO)                               │  │
│  │    ├── dollar (0-1M, step 10K, unit $)                               │  │
│  │    ├── sensitivity (1-5, Conservative→Aggressive)                    │  │
│  │    └── ratio (0-10, step 0.1)                                        │  │
│  │ 5. Options Extraction (A) B) C) or comma-separated)                  │  │
│  │ 6. Icon Mapping (keyword → Lucide icon name)                        │  │
│  │ 7. Feedback Loop (corrections → updated rules)                       │  │
│  └───────────────────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────────────────┘
          │
          ▼
┌──────────────────────────────────────────────────────────────────────────────┐
│                      DATABASE LAYER (MongoDB)                                │
│                                                                              │
│  ┌── canvases ──────────┐  ┌── canvas_states ──────┐  ┌── parser_rules ──┐ │
│  │ id                    │  │ canvas_id              │  │ type: "learned"  │ │
│  │ client_name           │  │ client_name            │  │ component_       │ │
│  │ config (JSON)         │  │ answers (JSON)         │  │   overrides      │ │
│  │ section_count         │  │ updated_at             │  │ icon_overrides   │ │
│  │ question_count        │  └────────────────────────┘  └──────────────────┘ │
│  │ has_response          │                                                   │
│  │ completion_percentage │  ┌── parser_learning_log ─┐  ┌── parser_        │ │
│  │ is_online             │  │ canvas_id               │  │  feedback_log ──┐│ │
│  │ last_activity         │  │ client_name             │  │ canvas_id       ││ │
│  │ created_at            │  │ component_types_used    │  │ corrections     ││ │
│  └───────────────────────┘  │ timestamp               │  │ learned         ││ │
│                              └─────────────────────────┘  └────────────────┘│ │
└──────────────────────────────────────────────────────────────────────────────┘
```

---

## Real-Time Collaborative Editing Architecture

### WebSocket Connection Flow

```
Browser A                    FastAPI Server                    Browser B
    │                              │                               │
    │── ws://host/api/ws/          │                               │
    │   canvas/{canvas_id} ──────▶│                               │
    │                              │── Verify canvas exists        │
    │                              │── manager.connect(ws, id)     │
    │◀── {type: "presence",        │                               │
    │     online_count: 1} ────────│                               │
    │◀── {type: "connected",       │                               │
    │     user_id: "user-abc"} ────│                               │
    │                              │                               │
    │                              │◀── ws://host/api/ws/          │
    │                              │    canvas/{canvas_id} ────────│
    │                              │── manager.connect(ws, id)     │
    │◀── {type: "presence",        │                               │
    │     online_count: 2} ────────│──▶ {type: "presence",         │
    │                              │     online_count: 2} ────────▶│
    │                              │──▶ {type: "connected",        │
    │                              │     user_id: "user-def"} ────▶│
```

### Field-Level Sync Flow

```
Browser A edits Q3              Server                      Browser B
    │                              │                               │
    │── {type: "field_update",     │                               │
    │    field_id: "q3",           │                               │
    │    value: "New text"} ──────▶│                               │
    │                              │── db.canvas_states.update_one │
    │                              │   ($set: {"answers.q3": ...}) │
    │                              │── db.canvases.update_one      │
    │                              │   (completion_percentage)     │
    │                              │                               │
    │                              │──▶ {type: "field_update",     │
    │                              │     field_id: "q3",           │
    │                              │     value: "New text",        │
    │                              │     user_id: "user-abc"} ────▶│
    │                              │                               │
    │                              │     Browser B updates Q3      │
    │                              │     in local state instantly  │
```

### Design Decisions

| Decision | Choice | Why |
|----------|--------|-----|
| Sync granularity | Field-level | Minimizes data transfer, avoids full-form overwrites |
| Persistence | Server-side on every update | No data loss on disconnects |
| Conflict resolution | Last-write-wins per field | Simple, works for typical use. Fields are independent. |
| Reconnection | Auto-reconnect after 2s | Handles network blips gracefully |
| Fallback | HTTP auto-save (800ms debounce) | Works even when WebSocket fails |
| User identity | Server-assigned random ID | No auth required, anonymous collaboration |

---

## Self-Learning Parser Deep Dive

### Learning Cycle

```
┌────────────────────┐
│  1. User pastes    │
│     raw text       │──────┐
└────────────────────┘      │
                             ▼
                   ┌──────────────────┐
                   │ 2. Parser reads   │
                   │    learned rules  │◀────────────────────┐
                   │    from MongoDB   │                     │
                   └──────────────────┘                     │
                             │                               │
                             ▼                               │
                   ┌──────────────────┐                     │
                   │ 3. Parse text     │                     │
                   │    with rules +   │                     │
                   │    keyword logic   │                     │
                   └──────────────────┘                     │
                             │                               │
                             ▼                               │
                   ┌──────────────────┐                     │
                   │ 4. Generate JSON  │                     │
                   │    config         │                     │
                   └──────────────────┘                     │
                             │                               │
                             ▼                               │
                   ┌──────────────────┐                     │
                   │ 5. Deploy canvas  │                     │
                   │    & log to       │─────────────────────┘
                   │    learning_log   │    (stores raw_text +
                   └──────────────────┘     generated_config)
                             │
                             ▼
                   ┌──────────────────┐
                   │ 6. User submits   │
                   │    corrections    │───────────────────────┐
                   │    (optional)     │                       │
                   └──────────────────┘                       │
                                                               ▼
                                                    ┌──────────────────┐
                                                    │ 7. Update        │
                                                    │    parser_rules  │
                                                    │    collection    │
                                                    └──────────────────┘
```

### Slider Preset Configuration

| Preset | Min | Max | Step | Unit | Labels |
|--------|-----|-----|------|------|--------|
| percentage | 0 | 100 | 5 | % | — |
| fee | 0 | 30 | 0.5 | % | — |
| minutes | 0 | 120 | 5 | min | — |
| elo | 0 | 3000 | 50 | ELO | — |
| dollar | 0 | 1,000,000 | 10,000 | $ | — |
| sensitivity | 1 | 5 | 1 | — | 1:Conservative, 5:Aggressive |
| ratio | 0 | 10 | 0.1 | — | — |

---

## Component Hierarchy

```
App.js
├── BrowserRouter
│   ├── Route "/" → Dashboard
│   │   ├── AppHeader (centered logo)
│   │   ├── Stats Cards (total, completed, avg questions, active)
│   │   ├── Search Bar
│   │   ├── Canvas Cards (list)
│   │   │   ├── Online Status Badge
│   │   │   ├── Stats (phases, questions, completion %)
│   │   │   ├── Copy Link Button
│   │   │   ├── View Canvas Button
│   │   │   └── Delete Button + AlertDialog
│   │   └── Empty State
│   │
│   ├── Route "/builder" → CanvasBuilder
│   │   ├── AppHeader
│   │   ├── Text Input Area
│   │   ├── Parse Button → POST /api/parse
│   │   ├── Preview
│   │   └── Deploy Button → POST /api/canvas/deploy
│   │
│   └── Route "/canvas/:id" → CanvasEngine
│       ├── AppHeader
│       ├── Progress Bar (sticky)
│       │   ├── Progress component
│       │   ├── Online Count (WebSocket-powered)
│       │   └── Connection Status (Live / Saved / Saving)
│       ├── Hero Section
│       │   ├── Canvas Title
│       │   ├── Stats (questions x phases)
│       │   ├── Share Link Button
│       │   └── View/Edit Toggle
│       ├── Sections (repeated)
│       │   ├── SectionHeader (phase badge, title, description)
│       │   └── QuestionCard (repeated)
│       │       ├── Typing Indicator (WebSocket)
│       │       ├── Icon + Label
│       │       ├── Description
│       │       ├── DynamicInput (dispatches to correct component)
│       │       │   ├── Textarea
│       │       │   ├── RadioCard
│       │       │   ├── MultiSelect
│       │       │   ├── TagifyInput
│       │       │   ├── SliderInput
│       │       │   ├── LikertInput
│       │       │   ├── DateRangeInput
│       │       │   ├── DropdownInput
│       │       │   └── ReadOnlyValue (view mode)
│       │       └── Reasoning Block
│       ├── Strategic Snapshot (auto-summary)
│       └── CanvasFooter
│
├── Toaster (sonner)
└── ErrorBoundary
```

---

## Frontend State Management

### useCollaborativeCanvas Hook

```
┌─────────────────────────────────────────────────────┐
│ useCollaborativeCanvas(canvasId, clientName)          │
│                                                       │
│ State:                                                │
│  ├── state: {}           // Field answers             │
│  ├── onlineCount: 0      // Live user count           │
│  ├── typingFields: {}    // {fieldId: userId}         │
│  ├── wsConnected: false  // Connection status         │
│  └── myUserId: null      // Assigned user ID          │
│                                                       │
│ Effects:                                              │
│  ├── Load initial state from GET /api/canvas/:id     │
│  └── Open WebSocket to /api/ws/canvas/:id            │
│       ├── on "connected" → set myUserId              │
│       ├── on "presence"  → set onlineCount, users    │
│       ├── on "field_update" → merge into state       │
│       └── on "typing"   → set typingFields (2s TTL)  │
│                                                       │
│ Actions:                                              │
│  ├── updateField(id, val)  → setState + WS send      │
│  ├── sendTyping(fieldId)   → WS send typing          │
│  ├── getFieldValue(id)     → state[id]               │
│  └── getCompletionPercentage(total) → computed       │
└─────────────────────────────────────────────────────┘
```

---

## Security Considerations

| Layer | Protection |
|-------|-----------|
| Input validation | Parser uses regex patterns, never eval/exec |
| Database | MongoDB BSON storage prevents injection |
| CORS | Configurable `CORS_ORIGINS` in backend |
| WebSocket | Canvas existence verified before connection |
| File access | All file ops are server-side only |
| Serialization | `_id` excluded from all MongoDB responses |

---

## Performance Characteristics

| Operation | Time | Notes |
|-----------|------|-------|
| Parse 20 questions | ~50ms | O(n) linear, no network call |
| WebSocket message relay | <5ms | In-memory broadcast |
| Field persistence (WS) | ~10ms | Single MongoDB $set operation |
| Canvas render | ~200ms | React with 10+ component types |
| WebSocket reconnect | 2s delay | Auto-reconnect on disconnect |
| Typing indicator TTL | 2s | Auto-clears if no new typing |

---

**System Version**: 3.0 (with WebSocket collaborative editing)
**Last Updated**: February 2026
**Maintained By**: AtliQ Technologies
