# Platform Guide — Strategy Canvas Generator

## Application URLs

| Page | URL | Purpose |
|------|-----|---------|
| **Dashboard** | `/` | View all canvases, stats, search, manage |
| **Builder** | `/builder` | Create new canvas from raw text |
| **Canvas** | `/canvas/:id` | Fill out and collaborate on a canvas |

---

## Dashboard

The central hub for managing all strategy canvases.

### Stats Cards
- **Total Canvases** — Number of active canvases
- **Completed** — Canvases with at least one response
- **Avg Questions** — Average question count per canvas
- **Active Now** — Canvases being edited right now (live via WebSocket)

### Canvas Cards
Each card shows:
- Client name + status badge (Online / Completed / Pending)
- Creation date + last activity timestamp
- Phase and question counts + completion percentage
- Action buttons: Copy Link, View Canvas, Delete

### Search
- Real-time filtering by client name
- Case-insensitive, instant results

---

## Creating a New Canvas

1. Click **"Create New Canvas"** from the dashboard
2. Enter the client/canvas name
3. Paste your raw questionnaire text (see [Parser Guide](./README_PARSER.md) for format)
4. Click **"Parse"** — the parser auto-detects phases, questions, and component types
5. Preview the generated canvas
6. Click **"Deploy"** — canvas is live and accessible via its unique URL

---

## Filling Out a Canvas

### Real-Time Collaboration
- Open any canvas from the dashboard or via a shared link
- Multiple users can edit simultaneously — changes sync in real-time via WebSocket
- **Progress bar** shows completion percentage
- **Online count** shows how many users are currently viewing
- **"Live"** indicator confirms active WebSocket connection
- **Typing indicators** appear when another user is editing a field

### Input Types
| Type | How to Use |
|------|-----------|
| Text Area | Type freely |
| Radio Card | Click one option |
| Multi-Select | Click multiple chips |
| Slider | Drag the handle |
| Tag Input | Type + Enter to add, click suggestions |
| Date Range | Pick start and end dates |
| Dropdown | Select from menu |
| Likert Scale | Click a number (1-5) |

### View vs Edit Mode
- If a canvas has existing responses, it opens in **View mode**
- Click **"Edit Response"** to switch to editing
- Click **"View Response"** to see read-only summary

---

## Sharing

- **From Dashboard**: Click the link icon on any canvas card
- **From Canvas Page**: Click the **"Share Link"** button
- The URL is copied to clipboard — send it to anyone
- No login required to access a shared canvas

---

## Strategic Snapshot

At the bottom of every canvas, an **auto-generated summary** shows all answered questions in a grid format. It updates in real-time as responses are entered.

---

## Collaborative Editing Details

### How It Works
When two users open the same canvas:
1. Both connect via WebSocket to the same "room"
2. Progress bar shows "2 online"
3. User A types an answer for Q1 — User B sees it instantly
4. User B types an answer for Q3 — User A sees it appear
5. Typing indicators (animated dots) show when someone is actively editing

### Conflict Resolution
- **Field-level last-write-wins**: Each field is independent
- For free-text fields, the last keystroke batch (800ms debounce) wins
- Both users' changes are preserved if they're editing different fields

### Connection Resilience
- Auto-reconnects within 2 seconds if the connection drops
- Falls back to HTTP auto-save if WebSocket is unavailable
- No data loss — every change is persisted to MongoDB immediately

---

## Pre-Loaded Training Canvases

The platform comes pre-loaded with 5 diverse client canvases:

1. **Inditech x AtliQ** — 20 questions, 5 phases (textarea, radio-card)
2. **DesiTicketWala x AtliQ** — 10 questions, 2 phases (slider, date-range, tagify, dropdown)
3. **Wellness Empowered x AtliQ** — 10 questions, 4 phases (radio, date-range, tagify, dropdown, slider)
4. **Seabridge Sustainability x AtliQ** — 10 questions, 2 phases (date-range, radio, slider-dollar)
5. **ChessGuru x AtliQ** — 10 questions, 5 phases (slider-ELO, slider-minutes, slider-sensitivity, tagify, date-range)

These also serve as training data for the self-learning parser.

---

**Version**: 3.0
**Last Updated**: February 2026
