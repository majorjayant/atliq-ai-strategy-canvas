# System Architecture — Strategy Canvas Generator v7.0

## High-Level Architecture

```
+------------------------------------------------------------------------------+
|                           CLIENT LAYER                                        |
|                                                                              |
|  +------------+  +--------------+  +--------------------------------------+  |
|  | Dashboard   |  | Canvas       |  | Canvas Engine (Real-Time)            |  |
|  | /           |  | Builder      |  | /canvas/:id                         |  |
|  |             |  | /builder     |  |                                      |  |
|  | * List all  |  | * Paste text |  | * WebSocket live sync (debounced)   |  |
|  | * Search    |  | * Parse v7.0 |  | * 8 dynamic input types             |  |
|  | * Stats     |  | * Deploy     |  | * Field-level locking               |  |
|  | * Delete    |  |              |  | * Typing indicators                 |  |
|  | * Share     |  |              |  | * Online presence                   |  |
|  +------------+  +--------------+  +--------------------------------------+  |
|         |                |                        |          |                |
|      HTTP GET        HTTP POST               WebSocket    HTTP (fallback)    |
+---------|----------------|------------------------|----------|---------------+
          |                |                        |          |
          v                v                        v          v
+------------------------------------------------------------------------------+
|                        API GATEWAY LAYER                                      |
|                                                                              |
|  FastAPI Application (port 8001)                                             |
|                                                                              |
|  +--- REST API Router (/api) --------------------------------------------+  |
|  | GET  /canvases          List canvases                                 |  |
|  | POST /canvases          Create canvas                                 |  |
|  | GET  /canvases/:id      Get canvas                                    |  |
|  | DEL  /canvases/:id      Delete canvas                                 |  |
|  | POST /parse             Parse raw text (v7.0 multi-format)            |  |
|  | POST /canvas/deploy     Deploy parsed canvas                          |  |
|  | POST /canvas/save       Save answers (HTTP fallback)                  |  |
|  | GET  /canvas/:id        Get saved answers                             |  |
|  | POST /parser/feedback   Submit corrections                            |  |
|  | GET  /parser/rules      Get learned rules                             |  |
|  +--------------------------------------------------------------------+  |
|                                                                              |
|  +--- WebSocket Endpoint -------------------------------------------------+  |
|  | WS /api/ws/canvas/:id                                                  |  |
|  |                                                                        |  |
|  | ConnectionManager (ws_manager.py)                                      |  |
|  |  +-- rooms: Dict[canvas_id, Set[WebSocket]]                           |  |
|  |  +-- user_info: Dict[canvas_id, Dict[ws, {user_id, connected_at}]]   |  |
|  |  +-- connect(ws, canvas_id, user_id)                                  |  |
|  |  +-- disconnect(ws, canvas_id)                                        |  |
|  |  +-- broadcast_field_update(canvas_id, sender, field, value, uid)     |  |
|  |  +-- broadcast_typing(canvas_id, sender, field_id, uid)               |  |
|  |  +-- _broadcast_presence(canvas_id)                                   |  |
|  +--------------------------------------------------------------------+  |
+------------------------------------------------------------------------------+
          |                |                        |
          v                v                        v
+------------------------------------------------------------------------------+
|                       BUSINESS LOGIC LAYER                                    |
|                                                                              |
|  +--- Multi-Format Parser v7.0 (parser.py) ------------------------------+  |
|  | StrategyCanvasParser                                                   |  |
|  |                                                                        |  |
|  | PREPROCESSING                                                          |  |
|  |  1. _preprocess: Strip markdown, normalize dashes/quotes/bullets       |  |
|  |  2. _merge_options_blocks: Reconnect "Options (type):" headers with    |  |
|  |     their bullet items when separated by blank lines                   |  |
|  |                                                                        |  |
|  | FORMAT DETECTION                                                       |  |
|  |  3. OBJ Manifest check (OBJ_N: {...}) -> _parse_manifest_format       |  |
|  |  4. Phase/section splitting:                                           |  |
|  |     a) "Phase N: Title" (numbered phases)                              |  |
|  |     b) "Phase: Title" (unnumbered phases)                              |  |
|  |     c) Header-like titles (fallback)                                   |  |
|  |     d) Flat (no phases detected)                                       |  |
|  |                                                                        |  |
|  | BLOCK-BASED EXTRACTION (per section)                                   |  |
|  |  5. _split_into_blocks: Separate questions from metadata               |  |
|  |  6. _classify_block: question | meta_type | meta_opts | meta_reason   |  |
|  |     | meta_context | meta_suggestions | meta_scale | meta_value | noise|  |
|  |  7. _group_blocks: Attach metadata blocks to their parent question     |  |
|  |  8. _build_question: For each question group:                          |  |
|  |     a) _extract_label_desc -> label + description                      |  |
|  |     b) _detect_explicit_type -> from "Type:", "Options (X):", inline   |  |
|  |     c) _extract_options_from_meta -> bullet items from Options block   |  |
|  |     d) _extract_options -> bracket arrays, parens, A) B) C), slashes   |  |
|  |     e) _extract_tagify_suggestions -> [Suggestions: ...], (Sugg: ...)  |  |
|  |     f) _extract_inline_slider -> [0: Label] -- [100: Label]           |  |
|  |     g) _extract_inline_likert -> 1 (Label) -- ... -- 5 (Label)        |  |
|  |     h) _infer_type_from_text -> NL cue matching (ordered by priority)  |  |
|  |                                                                        |  |
|  | PROSE FALLBACK                                                         |  |
|  |  9. _parse_prose: For unstructured text (emails, transcripts):         |  |
|  |     - Clean fillers (uh, um, basically)                                |  |
|  |     - Split sentences on ? and action cues                             |  |
|  |     - Split compound "and" sentences                                   |  |
|  |     - Extract inline "X or Y" options                                  |  |
|  |     - Extract tagify suggestions from "like X, Y" patterns             |  |
|  |                                                                        |  |
|  | COMPONENT TYPES (8 total)                                              |  |
|  |  textarea | radio-card | multi-select | slider | tagify               |  |
|  |  date-range | dropdown | likert                                        |  |
|  |                                                                        |  |
|  | SELF-LEARNING                                                          |  |
|  |  10. generate_feedback: corrections -> learned rules                   |  |
|  |  11. _apply_learned_rules: Load overrides from DB on next parse        |  |
|  +--------------------------------------------------------------------+  |
+------------------------------------------------------------------------------+
          |
          v
+------------------------------------------------------------------------------+
|                      DATABASE LAYER (MongoDB)                                 |
|                                                                              |
|  +-- canvases -----------+  +-- canvas_states ------+  +-- parser_rules --+  |
|  | id                    |  | canvas_id              |  | type: "learned"  |  |
|  | client_name           |  | client_name            |  | component_       |  |
|  | config (JSON)         |  | answers (JSON)         |  |   overrides      |  |
|  | section_count         |  | updated_at             |  | icon_overrides   |  |
|  | question_count        |  +------------------------+  +------------------+  |
|  | has_response          |                                                    |
|  | completion_percentage |  +-- parser_learning_log -+  +-- parser_        |  |
|  | is_online             |  | canvas_id               |  |  feedback_log --+| |
|  | last_activity         |  | client_name             |  | canvas_id       || |
|  | created_at            |  | component_types_used    |  | corrections     || |
|  +-----------------------+  | timestamp               |  | learned         || |
|                              +-------------------------+  +----------------+| |
+------------------------------------------------------------------------------+
```

---

## Parser v7.0 — Multi-Format Architecture

### Processing Pipeline

```
Raw Text Input
      |
      v
+-------------------+
| 1. _preprocess    |  Strip markdown, normalize unicode, clean bullets
+-------------------+
      |
      v
+------------------------+
| 2. _merge_options_     |  KEY INNOVATION: Reconnect "Options (type):" headers
|    blocks              |  with bullet items separated by blank lines
+------------------------+
      |
      v
+-------------------+     +--> OBJ_N format? --> _parse_manifest_format
| 3. Format detect  |-----+
+-------------------+     +--> Has phases? --> _split_into_sections
      |                        +--> "Phase N:" (numbered)
      |                        +--> "Phase:" (unnumbered)
      |                        +--> Header titles (heuristic)
      |                        +--> Flat (single section)
      v
+-------------------+
| 4. Per section:   |
|    _extract_      |
|    questions       |
+-------------------+
      |
      +---> _split_into_blocks
      |         |
      |         v
      +---> _classify_block (question | meta_* | noise)
      |         |
      |         v
      +---> _group_blocks (attach meta to parent question)
      |         |
      |         v
      +---> _build_question (for each group):
                |
                +---> _extract_label_desc
                +---> _detect_explicit_type
                +---> _extract_options_from_meta / _extract_options
                +---> _extract_tagify_suggestions
                +---> _extract_inline_slider / _extract_inline_likert
                +---> _infer_type_from_text (NL cues, ordered: likert > slider > date-range > ...)
                +---> _infer_icon (keyword -> Lucide icon)
                |
                v
           Question Object {id, label, description, componentType, options, sliderConfig, ...}
```

### NL Cue Priority Order

When no explicit type annotation is found, NL cues are checked in this order to avoid ambiguity (e.g., "from 1 to 5" matching date-range before likert):

1. **likert** — "rate your", "from 1 to 5", "maturity", "1-5"
2. **slider** — "on a scale of 0", "from 0 to", "how deep", "to what extent"
3. **date-range** — "date range", "start date", "when do you expect"
4. **tagify** — "list some tags", "throw some tags", "tag-based"
5. **dropdown** — "choose from", "select from", "engagement model"
6. **multi-select** — "select all", "all that apply", "check all"
7. **radio-card** — "pick one", "choose one", "select one"

### Options Extraction Methods (in priority order)

| Method | Pattern | Example |
|--------|---------|---------|
| Meta block bullets | `Options (type):` + `* Item` | Gold Standard format |
| Bracket array | `[Item1, Item2, Item3]` | Shorthand format |
| Parenthesized list | `(Item1, Item2, Item3)` | Hybrid format |
| A) B) C) prefix | `A) Option One B) Option Two` | Inline options |
| Slash-separated | `Managed / Staff Aug / Fixed` | Quick choices |
| Inline "or" (prose) | `X or Y` / `X, Y, or Z` | Conversational |

### Slider Preset Configuration

| Preset | Min | Max | Step | Unit | Labels |
|--------|-----|-----|------|------|--------|
| percentage | 0 | 100 | 5 | % | — |
| fee | 0 | 30 | 0.5 | % | — |
| minutes | 0 | 120 | 5 | min | — |
| elo | 0 | 3000 | 50 | ELO | — |
| dollar | 0 | 1,000,000 | 10,000 | $ | — |
| sensitivity | 1 | 5 | 1 | — | 1:Conservative, 5:Aggressive |
| ratio | 0 | 100 | 10 | % | 0%, 100% |

---

## Real-Time Collaborative Editing Architecture

### WebSocket Connection Flow

```
Browser A                    FastAPI Server                    Browser B
    |                              |                               |
    |-- ws://host/api/ws/          |                               |
    |   canvas/{canvas_id} ------>|                               |
    |                              |-- Verify canvas exists        |
    |                              |-- manager.connect(ws, id)     |
    |<-- {type: "presence",        |                               |
    |     online_count: 1} --------|                               |
    |<-- {type: "connected",       |                               |
    |     user_id: "user-abc"} ----|                               |
    |                              |                               |
    |                              |<-- ws://host/api/ws/          |
    |                              |    canvas/{canvas_id} --------|
    |                              |-- manager.connect(ws, id)     |
    |<-- {type: "presence",        |                               |
    |     online_count: 2} --------|-->  {type: "presence",        |
    |                              |     online_count: 2} -------->|
```

### Debounced Field Sync Flow (v7.0)

```
Browser A types in Q3            Server                      Browser B
    |                              |                               |
    | keystroke 1 (local update)   |                               |
    | keystroke 2 (local update)   |                               |
    | keystroke 3 (local update)   |                               |
    | ...                          |                               |
    | 600ms pause (debounce fires) |                               |
    |                              |                               |
    |-- {type: "field_update",     |                               |
    |    field_id: "q3",           |                               |
    |    value: "Complete text"} ->|                               |
    |                              |-- db.canvas_states.update_one |
    |                              |   ($set: {"answers.q3": ...}) |
    |                              |-- db.canvases.update_one      |
    |                              |   (completion_percentage)     |
    |                              |                               |
    |                              |-->  {type: "field_update",    |
    |                              |     field_id: "q3",           |
    |                              |     value: "Complete text"} ->|
    |                              |                               |
    |                              |   IF Browser B is editing Q3: |
    |                              |     -> UPDATE IGNORED (locked)|
    |                              |   ELSE:                       |
    |                              |     -> Local state updated    |
```

### Design Decisions

| Decision | Choice | Why |
|----------|--------|-----|
| Sync granularity | Field-level | Minimizes data transfer, avoids full-form overwrites |
| Broadcast debounce | **600ms per field** | Prevents partial-text artifacts when users type simultaneously |
| Field locking | **Local lock while typing** (3s auto-release) | Ignores remote updates for a field the user is actively editing |
| Persistence | Server-side on every broadcast | No data loss on disconnects |
| Conflict resolution | Last-write-wins per field | Simple, works for typical use. Fields are independent. |
| Reconnection | Auto-reconnect after 2s | Handles network blips gracefully |
| Fallback | HTTP auto-save if WS is down | Works even when WebSocket fails |
| User identity | Server-assigned random ID | No auth required, anonymous collaboration |

---

## Component Hierarchy

```
App.js
+-- BrowserRouter
|   +-- Route "/" -> Dashboard
|   |   +-- Header (centered logo)
|   |   +-- Stats Cards (total, completed, avg questions, active)
|   |   +-- Search Bar
|   |   +-- Canvas Cards (list)
|   |   |   +-- Online Status Badge
|   |   |   +-- Stats (phases, questions, completion %)
|   |   |   +-- Copy Link Button
|   |   |   +-- View Canvas Button
|   |   |   +-- Delete Button + AlertDialog
|   |   +-- Empty State
|   |
|   +-- Route "/builder" -> CanvasBuilder
|   |   +-- Header
|   |   +-- Text Input Area
|   |   +-- Parse Button -> POST /api/parse (v7.0)
|   |   +-- Preview (phases + questions + detected types)
|   |   +-- Deploy Button -> POST /api/canvas/deploy
|   |
|   +-- Route "/canvas/:id" -> CanvasEngine
|       +-- Header
|       +-- Progress Bar (sticky)
|       |   +-- Progress component
|       |   +-- Online Count (WebSocket-powered)
|       |   +-- Connection Status (Live / Saved / Saving)
|       +-- Hero Section
|       |   +-- Canvas Title
|       |   +-- Stats (questions x phases)
|       |   +-- Share Link Button
|       |   +-- View/Edit Toggle
|       +-- Sections (repeated)
|       |   +-- SectionHeader (phase badge, title, description)
|       |   +-- QuestionCard (repeated)
|       |       +-- Typing Indicator (WebSocket)
|       |       +-- Icon + Label
|       |       +-- Description
|       |       +-- DynamicInput (dispatches to correct component)
|       |       |   +-- Textarea
|       |       |   +-- RadioCard
|       |       |   +-- MultiSelect
|       |       |   +-- TagifyInput
|       |       |   +-- SliderInput
|       |       |   +-- LikertInput
|       |       |   +-- DateRangeInput
|       |       |   +-- DropdownInput
|       |       |   +-- ReadOnlyValue (view mode)
|       |       +-- Reasoning Block
|       +-- Strategic Snapshot (auto-summary)
|       +-- CanvasFooter
|
+-- Toaster (sonner)
+-- ErrorBoundary
```

---

## Frontend State Management

### useCollaborativeCanvas Hook (v7.0)

```
+---------------------------------------------------------------+
| useCollaborativeCanvas(canvasId, clientName)                    |
|                                                                |
| State:                                                         |
|  +-- state: {}             // Field answers                    |
|  +-- onlineCount: 0        // Live user count                  |
|  +-- typingFields: {}      // {fieldId: userId}                |
|  +-- wsConnected: false    // Connection status                |
|  +-- myUserId: null        // Assigned user ID                 |
|                                                                |
| Internal Refs:                                                 |
|  +-- activeFieldsRef       // Set of fields user is editing    |
|  +-- activeFieldTimersRef  // 3s auto-release timers per field |
|  +-- broadcastTimersRef    // 600ms debounce timers per field  |
|                                                                |
| Effects:                                                       |
|  +-- Load initial state from GET /api/canvas/:id              |
|  +-- Open WebSocket to /api/ws/canvas/:id                     |
|       +-- on "connected"     -> set myUserId                  |
|       +-- on "presence"      -> set onlineCount, users        |
|       +-- on "field_update"  -> IF field not locked: merge    |
|       +-- on "typing"        -> set typingFields (2s TTL)     |
|                                                                |
| Actions:                                                       |
|  +-- updateField(id, val)                                     |
|  |    1. setState immediately (optimistic)                    |
|  |    2. markFieldActive (lock for 3s)                        |
|  |    3. Debounce 600ms, then WS send field_update            |
|  +-- sendTyping(fieldId) -> markFieldActive + WS typing       |
|  +-- getFieldValue(id) -> state[id]                           |
|  +-- getCompletionPercentage(total) -> computed               |
+---------------------------------------------------------------+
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
| Parse 20 questions (structured) | ~50ms | O(n) linear, no network call |
| Parse 20 questions (prose) | ~80ms | Additional sentence splitting |
| WebSocket message relay | <5ms | In-memory broadcast |
| Field persistence (WS) | ~10ms | Single MongoDB $set operation |
| Canvas render | ~200ms | React with 8 component types |
| Field broadcast debounce | 600ms | Prevents partial-text sync |
| Field lock auto-release | 3s | After user stops typing |
| WebSocket reconnect | 2s delay | Auto-reconnect on disconnect |
| Typing indicator TTL | 2s | Auto-clears if no new typing |

---

**System Version**: 7.0 (multi-format parser + debounced collaborative editing)
**Last Updated**: February 2026
**Maintained By**: AtliQ Technologies
