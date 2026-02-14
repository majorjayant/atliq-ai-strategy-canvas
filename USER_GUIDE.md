# User Guide — Strategy Canvas Generator

## Overview

The Strategy Canvas Generator is a platform for creating interactive strategy questionnaires from plain text. It's designed for consulting teams who need to collect structured responses from clients across multiple strategic phases.

---

## Getting Started

### 1. Dashboard (Home Page)

When you open the app, you'll see the **Canvas Dashboard** — the central hub for all your canvases.

**What you can do here:**
- **View all canvases** with their stats (phases, questions, completion %)
- **Search** canvases by client name
- **Create a new canvas** using the "Create New Canvas" button
- **Copy a shareable link** for any canvas (chain icon)
- **Delete** canvases you no longer need
- **See who's active** — "Online" badges show which canvases have live users

**Dashboard Stats:**
- **Total Canvases**: How many canvases exist
- **Completed**: Canvases with at least one response
- **Avg Questions**: Average number of questions per canvas
- **Active Now**: Canvases being edited right now

---

### 2. Creating a Canvas (Builder Page)

Click **"Create New Canvas"** to go to the Builder.

**Steps:**
1. **Name your canvas** (e.g., "ProjectX x AtliQ")
2. **Paste your raw text** — the questionnaire text with phases and questions
3. Click **"Parse"** — the system analyzes your text and generates an interactive form
4. **Preview** the parsed result
5. Click **"Deploy"** — your canvas is now live and accessible

**Text Format Tips:**
```
Phase 1: Phase Title
Description of this phase.

1. Question Label: Full question text?
   Options: A) First option B) Second option C) Third option
   Reasoning: Why this question matters.

2. Another Question: How much budget allocated?
   Slide from 0% to 30%.
```

The parser automatically detects:
- **Radio cards** when it sees "Options: A) B) C)"
- **Sliders** when it sees "slide", "percentage", "%", "budget"
- **Date pickers** when it sees "date", "timeline", "when"
- **Tag inputs** when it sees "tags", "list of", "specify"
- **Dropdowns** when it sees "choose", "pick one"
- **Likert scales** when it sees "rate", "scale", "1 to 5"

---

### 3. Filling Out a Canvas

Open any canvas from the dashboard or via a shared link.

**Features:**
- **Progress bar** at the top shows completion %
- **Online count** shows how many people are viewing this canvas right now
- **"Live" indicator** confirms your WebSocket connection is active
- **Auto-save** — every change is saved instantly via WebSocket
- **Typing indicators** — see when another user is editing a question

**Input Types:**
| Type | How to Use |
|------|-----------|
| Text Area | Type freely |
| Radio Card | Click one option |
| Multi-Select | Click multiple chips |
| Slider | Drag the slider handle |
| Tag Input | Type + Enter to add tags, click suggestions |
| Date Range | Pick start and end dates |
| Dropdown | Select from the dropdown menu |
| Likert Scale | Click a number (e.g., 1-5) |

**View vs Edit Mode:**
- If a canvas already has responses, it opens in **View mode**
- Click **"Edit Response"** to switch to editing
- Click **"View Response"** to see the read-only summary

---

### 4. Collaborative Editing

**How it works:**
- When two people open the same canvas link, they're connected via WebSocket
- Changes appear in real-time across all connected browsers
- You'll see "X online" in the progress bar
- Typing indicators show animated dots when someone is editing a question
- No manual refresh needed

**Example:**
1. You open `https://your-app.com/canvas/abc123`
2. A colleague opens the same link in their browser
3. The progress bar shows "2 online"
4. You type an answer for Q1 — your colleague sees it instantly
5. They type an answer for Q3 — you see it appear with no delay

---

### 5. Sharing a Canvas

**From the Dashboard:**
- Click the chain/link icon next to any canvas
- The URL is copied to your clipboard

**From the Canvas Page:**
- Click the **"Share Link"** button in the hero section
- The URL is copied to your clipboard

**What the recipient sees:**
- They open the link and see the full interactive canvas
- They can fill in answers, which sync in real-time
- No account or login required

---

### 6. Strategic Snapshot

At the bottom of every canvas is the **Strategic Snapshot** — an auto-generated summary of all answers provided so far.

- Only shows questions that have been answered
- Updates in real-time as you type
- Great for a quick overview of the canvas state

---

## Frequently Asked Questions

**Q: Can two people edit the same question at the same time?**
A: Yes. The last change wins on a per-field basis. Both users will see each other's changes in real-time. For free-text fields, it's recommended to coordinate.

**Q: What happens if I lose internet?**
A: The app auto-reconnects after 2 seconds. If WebSocket fails, it falls back to HTTP auto-save (with 800ms debounce). Your data is safe.

**Q: Can I undo a change?**
A: Currently, there's no undo feature. Changes are saved immediately.

**Q: Is there a limit to canvases?**
A: No hard limit. The dashboard supports search to manage large numbers of canvases.

**Q: How do I change a question's input type after creation?**
A: Use the Parser Feedback API (`POST /api/parser/feedback`) to correct component type assignments. The parser learns from these corrections for future canvases.

---

## Keyboard Shortcuts

| Action | Shortcut |
|--------|----------|
| Add tag (Tag Input) | Type + `Enter` or `,` |
| Navigate between questions | `Tab` key |

---

**Version**: 3.0
**Last Updated**: February 2026
