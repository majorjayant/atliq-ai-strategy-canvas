# Strategy Canvas Generator - PRD

## Problem Statement
Build a "Strategy Canvas Generator" SaaS platform that intelligently parses raw text inputs (from highly structured to completely unstructured) and converts them into interactive React forms with real-time collaborative editing.

## Core Requirements
1. **Advanced Multi-Format Parser** — Handle 10+ text formats: Gold Standard structured, Shorthand, Hybrid, OBJ Manifest, Formal Email, Zoom Transcript, Agile Sprint, Brainstorm/Whiteboard, Executive Summary, and more.
2. **Component Type Detection** — Correctly identify: radio-card, multi-select, tagify, slider, likert, date-range, dropdown, textarea from explicit annotations AND natural language cues.
3. **Real-time Collaboration** — Google Docs-style live editing via WebSocket with field-level sync, debouncing, typing indicators, and online user counts.
4. **Self-Learning** — System stores corrections and applies learned rules to improve future parsing.

## Architecture
- **Frontend**: React + Tailwind CSS + Shadcn/UI
- **Backend**: FastAPI + MongoDB (pymongo)
- **Real-time**: WebSocket (native FastAPI WebSocket + custom React hook)
- **Parser**: Rule-based block architecture in `backend/parser.py` (StrategyCanvasParser v7.0)

## Key Files
| File | Purpose |
|------|---------|
| `backend/parser.py` | Core parser v7.0 — block-based, multi-format |
| `backend/server.py` | FastAPI app + WebSocket endpoint |
| `backend/ws_manager.py` | WebSocket connection manager |
| `frontend/src/hooks/useCollaborativeCanvas.js` | Client-side WS logic with debounce + field locking |
| `frontend/src/pages/CanvasBuilder.jsx` | Text input → parse → preview → deploy |
| `frontend/src/pages/CanvasEngine.jsx` | Interactive canvas with all component types |
| `frontend/src/components/canvas/DynamicInput.jsx` | Renders all 8 component types |

## What's Been Implemented
- [x] Parser v7.0 with _merge_options_blocks preprocessing
- [x] All 8 component types rendering (radio-card, multi-select, tagify, slider, likert, date-range, dropdown, textarea)
- [x] WebSocket collaborative editing with 600ms debounce + field-level locking
- [x] Canvas CRUD (create, list, view, delete)
- [x] Shareable canvas links
- [x] Progress tracking per canvas
- [x] Dashboard with stats
- [x] Comprehensive documentation (README, ARCHITECTURE, DEPLOYMENT_GUIDE)

## Backlog
- [ ] P1: Add collaboration explanation tooltip/help icon
- [ ] P2: User authentication (login/signup)
- [ ] P2: Refine documentation post-parser v7
- [ ] P3: AI-powered parsing (LLM integration for unstructured text)
