# Parser Engine — Technical Reference

## Overview

The Strategy Canvas Generator uses a **rule-based, self-learning text parser** that converts raw questionnaire text into structured JSON configurations for dynamic React rendering. No AI/LLM calls required — parsing is instant and deterministic.

---

## How It Works

### Input Format

```
Phase 1: Strategic Discovery
Context: Understanding your business landscape.

1. Vision & Mission: What are your core strategic goals?
   Are you focused on expanding or deepening?
   Options: A) Market Expansion B) Market Deepening C) Diversification D) Consolidation
   Reasoning: Understanding direction aligns AI strategy.

2. Budget Range: What percentage of revenue goes to tech?
   Slide from 0% to 30%.
```

### Processing Pipeline

```
Raw Text → Phase Detection → Question Extraction → Component Inference → Options Parsing → Icon Mapping → JSON Output
```

### Component Type Detection

The parser scans each question's text for keywords and patterns:

| Pattern / Keywords | Detected Component | Output |
|-------------------|-------------------|--------|
| `Options:` with `A) B) C)` | `radio-card` | Single-choice cards |
| "select all", "multiple", "which of" | `multi-select` | Chip-based multi-select |
| "slide", "%", "percentage", "budget" | `slider` | Range slider |
| "tags", "list of", "specify", "name the" | `tagify` | Tag input with suggestions |
| "date", "timeline", "when", "deadline" | `date-range` | Start/end date picker |
| "choose one", "pick", "select a" | `dropdown` | Select dropdown |
| "rate", "scale", "1 to 5", "score" | `likert` | Likert scale buttons |
| Default (no keywords matched) | `textarea` | Free-text area |

### Slider Presets

When a slider is detected, additional keywords refine its configuration:

| Context Keywords | Preset | Range | Step | Unit |
|-----------------|--------|-------|------|------|
| "%", "percentage" | percentage | 0-100 | 5 | % |
| "fee", "commission" | fee | 0-30 | 0.5 | % |
| "minutes", "min", "duration" | minutes | 0-120 | 5 | min |
| "ELO", "rating" | elo | 0-3000 | 50 | ELO |
| "$", "dollar", "budget" | dollar | 0-1,000,000 | 10,000 | $ |
| "sensitivity", "aggressive" | sensitivity | 1-5 | 1 | (Conservative-Aggressive labels) |
| "ratio" | ratio | 0-10 | 0.1 | - |

### Icon Mapping

Keywords in question labels map to Lucide React icon names:

```python
'mission' → 'Compass'        'monetization' → 'TrendingUp'
'metrics' → 'BarChart3'      'challenges' → 'AlertTriangle'
'persona' → 'User'           'data' → 'Database'
'timeline' → 'Clock'         'budget' → 'DollarSign'
'security' → 'Shield'        'strategy' → 'Target'
```

---

## Self-Learning Mechanism

### How It Learns

1. **Every canvas deploy** logs the raw text + generated config to `parser_learning_log` collection
2. **Parser feedback** endpoint accepts corrections: `POST /api/parser/feedback`
3. **Corrections** are stored in `parser_rules` collection as `component_overrides` and `icon_overrides`
4. **On next parse**, the parser loads learned rules from MongoDB and applies them before default keyword matching

### Feedback API

```bash
curl -X POST $API_URL/api/parser/feedback \
  -H "Content-Type: application/json" \
  -d '{
    "canvas_id": "abc-123",
    "corrections": [
      {"question_id": "q3", "field": "componentType", "old_value": "textarea", "new_value": "slider"},
      {"question_id": "q5", "field": "icon", "old_value": "HelpCircle", "new_value": "Shield"}
    ]
  }'
```

### Getting Current Rules

```bash
curl $API_URL/api/parser/rules
# Returns: {"type": "learned", "component_overrides": {...}, "icon_overrides": {...}}
```

---

## Generated JSON Schema

```json
{
  "clientName": "Client x AtliQ",
  "sections": [
    {
      "id": "phase-1",
      "title": "Strategic Discovery",
      "description": "Understanding your business landscape.",
      "phase": 1,
      "color": "blue",
      "questions": [
        {
          "id": "q1",
          "label": "Vision & Mission",
          "description": "What are your core strategic goals?",
          "icon": "Compass",
          "componentType": "radio-card",
          "options": ["Market Expansion", "Market Deepening", "Diversification", "Consolidation"],
          "placeholder": "Share your thoughts...",
          "reasoning": "Understanding direction aligns AI strategy.",
          "minHeight": 120,
          "required": true
        },
        {
          "id": "q2",
          "label": "Budget Range",
          "description": "What percentage of revenue goes to tech?",
          "componentType": "slider",
          "sliderConfig": {
            "min": 0, "max": 30, "step": 0.5, "unit": "%"
          }
        }
      ]
    }
  ],
  "metadata": {
    "generatedAt": "2026-02-14T00:00:00Z",
    "parserVersion": "4.0",
    "stats": {"textarea": 5, "radio-card": 3, "slider": 2}
  }
}
```

---

## Usage Methods

### 1. Web Builder (Recommended)
Navigate to `/builder`, paste text, click Parse, then Deploy.

### 2. REST API
```bash
curl -X POST $API_URL/api/parse \
  -H "Content-Type: application/json" \
  -d '{"raw_text": "Phase 1: Title\n1. Question: Text...", "client_name": "My Client"}'
```

### 3. CLI Tool
```bash
cd /app/backend
python3 generate_canvas.py my_questions.txt output.json
python3 generate_canvas.py --interactive  # Paste text, Ctrl+D to finish
```

---

## Adding New Component Types

1. **Update parser** (`parser.py`):
```python
self.component_rules.append((
    {'file', 'upload', 'attachment'},
    'file-upload'
))
```

2. **Update DynamicInput** (`DynamicInput.jsx`):
```jsx
if (question.componentType === 'file-upload') {
  return <FileUpload question={question} value={value} onChange={handleChange} />;
}
```

---

**Parser Version**: 4.0 (self-learning)
**Last Updated**: February 2026
