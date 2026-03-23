# System Architecture — Strategy Canvas Generator v8.0

> **Last Updated**: March 2026
> **Maintained By**: AtliQ Technologies

## High-Level Architecture

```
+------------------------------------------------------------------------------+
|                           CLIENT LAYER                                        |
|                                                                              |
|  +------------+  +--------------+  +--------------------------------------+  |
|  | Dashboard   |  | Canvas       |  | Canvas Engine (Real-Time)            |  |
|  | /           |  | Builder      |  | /canvas/:id                         |  |
|  | (Protected) |  | /builder     |  | (Public — shared link access)       |  |
|  |             |  | (Protected)  |  |                                      |  |
|  | * List own  |  | * Paste text |  | * WebSocket live sync (debounced)   |  |
|  |   canvases  |  | * Parse v7.0 |  | * 8 dynamic input types             |  |
|  | * Admin:    |  | * Deploy     |  | * Field-level locking               |  |
|  |   all       |  |              |  | * Typing indicators                 |  |
|  | * Stats     |  |              |  | * Online presence                   |  |
|  | * Delete    |  |              |  | * Export (PDF, PPTX)                |  |
|  | * Share     |  |              |  | * Toggleable radio cards            |  |
|  +------------+  +--------------+  +--------------------------------------+  |
|                                                                              |
|  +------------------+  +------------------+  +---------------------------+   |
|  | Template Library  |  | Admin Users      |  | Login                     |   |
|  | /templates        |  | /admin/users     |  | /login                    |   |
|  | (Protected)       |  | (AdminRoute)     |  | (Public)                  |   |
|  |                   |  |                  |  |                           |   |
|  | * Browse 5 tpls   |  | * CRUD users     |  | * Email + password        |   |
|  | * One-click create |  | * Assign roles   |  | * JWT auth                |   |
|  +------------------+  | * Stats          |  | * No register link        |   |
|                         +------------------+  +---------------------------+   |
|                                                                              |
|  Route Guards:                                                               |
|    ProtectedRoute → /login (if not authenticated)                            |
|    AdminRoute → / (if not superadmin)                                        |
+---------|----------------|------------------------|----------|---------------+
          |                |                        |          |
          v                v                        v          v
+------------------------------------------------------------------------------+
|                        API GATEWAY LAYER                                      |
|                                                                              |
|  FastAPI Application (port 8001)                                             |
|                                                                              |
|  +--- Auth Endpoints -------------------------------------------------------+
|  | POST /api/auth/login         Login (returns JWT with role)                |
|  | GET  /api/auth/me            Get current user + role (requires auth)      |
|  +------------------------------------------------------------------------+  |
|                                                                              |
|  +--- Admin Endpoints (require_superadmin) ---------------------------------+
|  | GET    /api/admin/users       List all users                              |
|  | POST   /api/admin/users       Create user (name, email, pass, role)       |
|  | PUT    /api/admin/users/:id   Update user (partial)                       |
|  | DELETE /api/admin/users/:id   Delete user (no self-delete)                |
|  +------------------------------------------------------------------------+  |
|                                                                              |
|  +--- Canvas REST API (role-filtered) -------------------------------------+
|  | GET  /api/canvases           List (admin: all, user: own only)            |
|  | POST /api/canvases           Create canvas (requires auth)                |
|  | GET  /api/canvases/:id       Get canvas (public — shared link)            |
|  | DEL  /api/canvases/:id       Delete (admin: any, user: own only)          |
|  | POST /api/parse              Parse raw text (v7.0 multi-format)           |
|  | POST /api/canvas/deploy      Deploy parsed canvas (requires auth)         |
|  | POST /api/canvas/save        Save answers (public — clients)              |
|  | GET  /api/canvas/:id         Get saved answers (public)                   |
|  | POST /api/parser/feedback    Submit corrections                           |
|  | GET  /api/parser/rules       Get learned rules                            |
|  +------------------------------------------------------------------------+  |
|                                                                              |
|  +--- Template Endpoints --------------------------------------------------+
|  | GET  /api/templates          List templates (public)                       |
|  | GET  /api/templates/:id      Get template (public)                        |
|  | POST /api/templates/:id/create  Create from template (requires auth)      |
|  +------------------------------------------------------------------------+  |
|                                                                              |
|  +--- Export Endpoints (public) -------------------------------------------+
|  | GET /api/canvases/:id/export/pdf   Download PDF                           |
|  | GET /api/canvases/:id/export/pptx  Download PPTX                          |
|  +------------------------------------------------------------------------+  |
|                                                                              |
|  +--- WebSocket Endpoint -------------------------------------------------+  |
|  | WS /api/ws/canvas/:id                                                  |  |
|  |                                                                        |  |
|  | ConnectionManager (ws_manager.py)                                      |  |
|  |  +-- rooms: Dict[canvas_id, Set[WebSocket]]                           |  |
|  |  +-- user_info: Dict[canvas_id, Dict[ws, {user_id, connected_at}]]   |  |
|  |  +-- connect(ws, canvas_id, user_id, auth_user_id)                    |  |
|  |  +-- disconnect(ws, canvas_id)                                        |  |
|  |  +-- broadcast_field_update(canvas_id, sender, field, value, uid)     |  |
|  |  +-- broadcast_typing(canvas_id, sender, field_id, uid)               |  |
|  |  +-- _broadcast_presence(canvas_id)                                   |  |
|  |  +-- heartbeat: 30s ping/pong interval                                |  |
|  +--------------------------------------------------------------------+  |
+------------------------------------------------------------------------------+
          |                |                        |
          v                v                        v
+------------------------------------------------------------------------------+
|                       BUSINESS LOGIC LAYER                                    |
|                                                                              |
|  +--- Authentication (auth.py) --------------------------------------------+
|  | hash_password(password) → bcrypt hash                                    |
|  | verify_password(plain, hashed) → bool                                    |
|  | create_access_token(user_id, email, role) → JWT (72h, includes role)     |
|  | decode_token(token) → {sub, email, role, exp, iat}                       |
|  | get_current_user_optional(request) → user | None                         |
|  | get_current_user(request) → user (raises 401)                            |
|  | require_superadmin(request) → user (raises 403 if not superadmin)        |
|  +------------------------------------------------------------------------+ |
|                                                                              |
|  +--- Multi-Format Parser v7.0 (parser.py) --------------------------------+
|  | StrategyCanvasParser                                                     |
|  |                                                                          |
|  | PREPROCESSING                                                            |
|  |  1. _preprocess: Strip markdown, normalize dashes/quotes/bullets         |
|  |  2. _merge_options_blocks: Reconnect options headers with bullet items   |
|  |                                                                          |
|  | FORMAT DETECTION                                                         |
|  |  3. OBJ Manifest → Phase/section splitting → Prose fallback             |
|  |                                                                          |
|  | BLOCK-BASED EXTRACTION                                                   |
|  |  4. _split_into_blocks → _classify_block → _group_blocks                |
|  |  5. _build_question: label, type detection, options, slider config       |
|  |                                                                          |
|  | COMPONENT TYPES (8)                                                      |
|  |  textarea | radio-card | multi-select | slider | tagify                 |
|  |  date-range | dropdown | likert                                          |
|  |                                                                          |
|  | SELF-LEARNING                                                            |
|  |  generate_feedback → corrections → learned rules (capped at 500)         |
|  +------------------------------------------------------------------------+ |
|                                                                              |
|  +--- Export (export.py) --------------------------------------------------+
|  | generate_pdf_bytes(canvas, answers) → ReportLab PDF                      |
|  | generate_pptx_bytes(canvas, answers) → python-pptx PPTX                  |
|  +------------------------------------------------------------------------+ |
+------------------------------------------------------------------------------+
          |
          v
+------------------------------------------------------------------------------+
|                      DATABASE LAYER (MongoDB)                                 |
|                                                                              |
|  +-- users ----------------+  +-- canvases -----------+  +-- canvas_states-+ |
|  | id (uuid)               |  | id (uuid)             |  | canvas_id        | |
|  | email (unique index)    |  | client_name           |  | client_name      | |
|  | name                    |  | config (JSON)         |  | answers (JSON)   | |
|  | role (superadmin|user)  |  | owner_id (index)      |  | updated_at       | |
|  | password_hash (bcrypt)  |  | section_count         |  +------------------+ |
|  | created_at              |  | question_count        |                       |
|  +-------------------------+  | has_response          |  +-- parser_rules --+ |
|                               | completion_percentage |  | type: "learned"  | |
|  Auto-seeded on startup:      | is_online             |  | component_       | |
|  Super admin account with     | last_activity         |  |   overrides      | |
|  configurable credentials     | created_at            |  | icon_overrides   | |
|                               +-----------------------+  +------------------+ |
+------------------------------------------------------------------------------+
```

---

## Authentication & Authorization Flow

```
                                    +-------------------+
                                    | JWT Token         |
                                    | {                 |
                                    |   sub: user_id,   |
                                    |   email: "...",    |
                                    |   role: "user" |  |
                                    |        "superadmin"|
                                    |   exp: 72h        |
                                    | }                 |
                                    +-------------------+
                                            |
  +-------------------+    Login    +-------v-----------+
  | /login            | ----------> | POST /auth/login  |
  | (email + password)|             | → verify bcrypt   |
  +-------------------+             | → issue JWT       |
                                    +-------------------+
                                            |
        +-----------------------------------+-----------------------------------+
        |                                   |                                   |
        v                                   v                                   v
  +-----------+                     +---------------+                   +---------------+
  | Public    |                     | get_current_  |                   | require_      |
  | Endpoints |                     | user          |                   | superadmin    |
  |           |                     | (401 if no    |                   | (403 if not   |
  | No auth   |                     |  token)       |                   |  superadmin)  |
  +-----------+                     +---------------+                   +---------------+
  | GET /canvases/:id |             | GET /canvases     |               | GET/POST/PUT/ |
  | GET /canvas/:id   |             | POST /canvases    |               | DELETE         |
  | POST /canvas/save |             | DELETE /canvases   |               | /admin/users  |
  | WS /ws/canvas/:id |             | POST /canvas/deploy|               +---------------+
  | GET /templates     |             | POST /templates/   |
  | GET /export/*     |             |   :id/create       |
  +-------------------+             +--------------------+

  Access Control Matrix:
  ┌──────────────────┬───────────┬─────────┬────────────┐
  │ Resource         │ Superadmin│ User    │ Client     │
  ├──────────────────┼───────────┼─────────┼────────────┤
  │ List canvases    │ All       │ Own only│ N/A        │
  │ Create canvas    │ ✅        │ ✅      │ ❌         │
  │ View canvas      │ ✅        │ ✅      │ ✅ (link)  │
  │ Delete canvas    │ Any       │ Own only│ ❌         │
  │ Admin portal     │ ✅        │ ❌      │ ❌         │
  │ Fill canvas (WS) │ ✅        │ ✅      │ ✅         │
  │ Export PDF/PPTX  │ ✅        │ ✅      │ ✅         │
  └──────────────────┴───────────┴─────────┴────────────┘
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
| 2. _merge_options_     |  Reconnect "Options (type):" headers with
|    blocks              |  bullet items separated by blank lines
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
      +---> _split_into_blocks → _classify_block → _group_blocks
      |         |
      |         v
      +---> _build_question (for each group):
                |
                +---> _extract_label_desc
                +---> _detect_explicit_type
                +---> _extract_options_from_meta / _extract_options
                +---> _extract_tagify_suggestions
                +---> _extract_inline_slider / _extract_inline_likert
                +---> _infer_type_from_text (NL cues)
                +---> _infer_icon (keyword -> Lucide icon)
                |
                v
           Question Object {id, label, description, componentType, options, ...}
```

### NL Cue Priority Order

1. **likert** — "rate your", "from 1 to 5", "maturity", "1-5"
2. **slider** — "on a scale of 0", "from 0 to", "to what extent"
3. **date-range** — "date range", "start date", "when do you expect"
4. **tagify** — "list some tags", "throw some tags", "tag-based"
5. **dropdown** — "choose from", "select from", "engagement model"
6. **multi-select** — "select all", "all that apply", "check all"
7. **radio-card** — "pick one", "choose one", "select one"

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
    |                              |                               |
    |                              |<-- ws://host/api/ws/          |
    |                              |    canvas/{canvas_id} --------|
    |<-- {type: "presence",        |                               |
    |     online_count: 2} --------|-->  {type: "presence",        |
    |                              |     online_count: 2} -------->|
```

### Debounced Field Sync Flow

```
Browser A types in Q3            Server                      Browser B
    |                              |                               |
    | keystroke 1 (local update)   |                               |
    | keystroke 2 (local update)   |                               |
    | 600ms pause (debounce fires) |                               |
    |                              |                               |
    |-- {type: "field_update",     |                               |
    |    field_id: "q3",           |                               |
    |    value: "Complete text"} ->|                               |
    |                              |-- db.canvas_states.update_one |
    |                              |-- db.canvases.update_one      |
    |                              |   (completion_percentage)     |
    |                              |                               |
    |                              |-->  {type: "field_update",    |
    |                              |     field_id: "q3",           |
    |                              |     value: "Complete text"} ->|
    |                              |                               |
    |                              |   IF B is editing Q3: IGNORED |
    |                              |   ELSE: Local state updated   |
```

### Design Decisions

| Decision | Choice | Why |
|----------|--------|-----|
| Sync granularity | Field-level | Minimizes data transfer, avoids full-form overwrites |
| Broadcast debounce | 600ms per field | Prevents partial-text artifacts |
| Field locking | Local lock while typing (3s auto-release) | Ignores remote updates for active fields |
| Persistence | Server-side on every broadcast | No data loss on disconnects |
| Conflict resolution | Last-write-wins per field | Simple, works for typical use |
| Reconnection | Auto-reconnect after 2s | Handles network blips |
| Heartbeat | 30s ping/pong | Detects dead connections |
| Radio card toggle | Click again to deselect | Better UX for optional single-select |

---

## Component Hierarchy

```
App.js
+-- AuthProvider (JWT context: login, logout, user, isSuperAdmin)
+-- BrowserRouter
|   +-- Route "/" -> ProtectedRoute -> Dashboard
|   |   +-- AppHeader (logo)
|   |   +-- "Manage Users" button (superadmin only)
|   |   +-- Stats Cards
|   |   +-- Templates CTA
|   |   +-- Search Bar
|   |   +-- Canvas Cards (filtered by role)
|   |
|   +-- Route "/builder" -> ProtectedRoute -> CanvasBuilder
|   +-- Route "/templates" -> ProtectedRoute -> TemplateLibrary
|   +-- Route "/admin/users" -> AdminRoute -> AdminUsers
|   |   +-- User stats (total, admins, regular)
|   |   +-- Add/Edit form (name, email, password, role)
|   |   +-- User list with edit/delete buttons
|   |
|   +-- Route "/canvas/:id" -> CanvasEngine (PUBLIC)
|   |   +-- Progress Bar + Online Count
|   |   +-- Sections -> QuestionCard -> DynamicInput
|   |       +-- Textarea, RadioCard (toggleable), MultiSelect
|   |       +-- TagifyInput, SliderInput, LikertInput
|   |       +-- DateRangeInput, DropdownInput
|   |
|   +-- Route "/login" -> Login (PUBLIC)
|       +-- Centered card, logo, email+password form
|       +-- "Access is managed by your administrator"
|
+-- Toaster (sonner)
+-- ErrorBoundary
```

---

## Security Considerations

| Layer | Protection |
|-------|-----------|
| Authentication | JWT with role claim, 72h expiry, bcrypt password hashing |
| Authorization | `require_superadmin` dependency for admin endpoints |
| Role filtering | Canvases filtered by `owner_id` for regular users |
| No public registration | Users created only via admin API |
| Self-delete protection | Admin cannot delete own account |
| Input validation | Parser uses regex, no eval/exec; Pydantic model validation |
| Database | MongoDB BSON prevents injection; field_id sanitized |
| CORS | Configurable `CORS_ORIGINS`, explicit whitelist |
| WebSocket | Canvas verified before connection; optional JWT auth |
| Environment | Required env vars validated at startup |
| Parser rules | Capped at 500 entries to prevent unbounded growth |

---

## Performance Characteristics

| Operation | Time | Notes |
|-----------|------|-------|
| Parse 20 questions (structured) | ~50ms | O(n) linear |
| Parse 20 questions (prose) | ~80ms | Additional sentence splitting |
| WebSocket message relay | <5ms | In-memory broadcast |
| Field persistence (WS) | ~10ms | Single MongoDB $set |
| Canvas render | ~200ms | React with 8 component types |
| Field broadcast debounce | 600ms | Prevents partial-text sync |
| Field lock auto-release | 3s | After user stops typing |
| WebSocket reconnect | 2s delay | Auto-reconnect |
| Typing indicator TTL | 2s | Auto-clears |
| Super admin seed | ~100ms | On first startup only |

---

**System Version**: 8.0 (role-based auth + admin portal + multi-format parser + debounced collaborative editing)
**Last Updated**: March 2026
**Maintained By**: AtliQ Technologies
