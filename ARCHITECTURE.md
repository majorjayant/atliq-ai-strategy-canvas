# Strategy Canvas Generator - System Architecture

## \ud83c\udfdb\ufe0f Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                     USER INPUT                              │
│            Raw Text Questionnaire (.txt)                    │
└─────────────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                  PARSER LAYER (Python)                      │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ parser.py - StrategyCanvasParser Class              │  │
│  │                                                      │  │
│  │  • Pattern Recognition (Regex)                      │  │
│  │  • Component Type Inference (Keyword-based)         │  │
│  │  • Icon Mapping (Dictionary lookup)                 │  │
│  │  • Options Extraction (Pattern matching)            │  │
│  │  • Self-learning (Statistics tracking)              │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ generate_canvas.py - CLI Tool                       │  │
│  │                                                      │  │
│  │  • File-based input                                 │  │
│  │  • Interactive mode                                 │  │
│  │  • Output formatting                                │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│               STRUCTURED JSON CONFIG                        │
│         {sections: [{questions: [...]}]}                    │
└─────────────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│              BACKEND API (FastAPI)                          │
│                                                             │
│  GET  /api/canvas/config      → Load configuration         │
│  POST /api/parse              → Parse raw text             │
│  POST /api/canvas/save        → Save user responses        │
│  GET  /api/canvas/:id         → Get saved state            │
└─────────────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│           DATABASE (MongoDB)                                │
│                                                             │
│  Collection: canvas_states                                  │
│  {                                                          │
│    canvas_id: "unique-id",                                  │
│    client_name: "Client Name",                              │
│    answers: { q1: "...", q2: [...], ... }                   │
│  }                                                          │
└─────────────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│          FRONTEND (React)                                   │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ CanvasEngine.jsx - Main Orchestrator                │  │
│  │                                                      │  │
│  │  • Loads JSON config via API                        │  │
│  │  • Maps sections → React components                 │  │
│  │  • Manages rendering lifecycle                      │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ Components Layer                                     │  │
│  │                                                      │  │
│  │  • ProgressBar.jsx      → Fixed header              │  │
│  │  • SectionHeader.jsx    → Phase badges & titles     │  │
│  │  • QuestionCard.jsx     → Question container        │  │
│  │  • DynamicInput.jsx     → Input type router         │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ State Management                                     │  │
│  │                                                      │  │
│  │  • useCanvasState hook                              │  │
│  │  • Auto-save with 800ms debounce                    │  │
│  │  • Real-time progress calculation                   │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                  RENDERED UI                                │
│                                                             │
│  🎨 Dark theme with purple accents                          │
│  📱 Fully responsive (mobile, tablet, desktop)              │
│  💾 Auto-saving to database                                 │
│  📊 Real-time progress tracking                             │
│  ✨ Smooth animations and transitions                       │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔄 Data Flow

### 1. Canvas Generation Flow

```
Raw Text Input
      │
      ▼
  [Parser]
      │
      ├─→ Pattern Recognition
      ├─→ Component Type Inference
      ├─→ Icon Mapping
      └─→ Options Extraction
      │
      ▼
  JSON Config
      │
      ▼
  canvas_config.json
      │
      ▼
  Backend serves via API
      │
      ▼
  React loads and renders
```

### 2. User Interaction Flow

```
User types in input
      │
      ▼
  onChange event
      │
      ▼
  updateField(id, value)
      │
      ▼
  Update local state
      │
      ▼
  Trigger 800ms debounce
      │
      ▼
  POST /api/canvas/save
      │
      ▼
  Save to MongoDB
      │
      ▼
  Update progress bar
```

---

## 🧩 Component Hierarchy

```
App.js
  └── BrowserRouter
        └── CanvasEngine
              ├── ProgressBar
              │     ├── Progress (shadcn/ui)
              │     ├── Users Icon
              │     └── Save Status
              │
              ├── Hero Section
              │     ├── Logo
              │     ├── Title
              │     └── Subtitle
              │
              ├── Section (repeated)
              │     ├── SectionHeader
              │     │     ├── Badge
              │     │     ├── Title
              │     │     └── Description
              │     │
              │     └── QuestionCard (repeated)
              │           ├── Icon
              │           ├── Label
              │           ├── Description
              │           ├── DynamicInput
              │           │     ├── Textarea
              │           │     ├── RadioCard
              │           │     └── MultiSelect
              │           │
              │           └── Reasoning Block
              │
              ├── Strategic Snapshot
              │     └── Summary Cards
              │
              └── Footer
```

---

## 🎯 Parser Decision Tree

```
                    [Raw Text Input]
                          │
                          ▼
            ┌─────────────────────────┐
            │ Match "Phase X: Title"? │
            └─────────────────────────┘
                    Yes │      No
                        ▼       └─→ Skip line
            ┌─────────────────────────┐
            │  Create New Section     │
            │  - Assign color         │
            │  - Extract description  │
            └─────────────────────────┘
                          │
                          ▼
            ┌─────────────────────────┐
            │ Match "1. Label: Text"? │
            └─────────────────────────┘
                    Yes │      No
                        ▼       └─→ Continue
            ┌─────────────────────────┐
            │  Create Question        │
            └─────────────────────────┘
                          │
                          ▼
            ┌─────────────────────────────────┐
            │ Infer Component Type            │
            └─────────────────────────────────┘
                          │
        ┌─────────────────┼─────────────────┐
        ▼                 ▼                 ▼
  [Textarea]      [Radio Card]      [Multi-Select]
        │                 │                 │
  Keywords:        Keywords:         Keywords:
  - alignment      - strategy        - metrics
  - vision         - monetization    - challenges
  - mission        - protocol        - features
  - goals          - approach        - constraints
        │                 │                 │
        └─────────────────┴─────────────────┘
                          │
                          ▼
            ┌─────────────────────────┐
            │  Map Icon (keyword)     │
            │  - mission → Compass    │
            │  - metrics → BarChart3  │
            │  - data → Database      │
            └─────────────────────────┘
                          │
                          ▼
            ┌─────────────────────────┐
            │ Extract Options?        │
            │ - Look for "Options:"   │
            │ - Look for "A), B), C)" │
            └─────────────────────────┘
                          │
                          ▼
            ┌─────────────────────────┐
            │ Extract Reasoning       │
            │ - Match "Reasoning:"    │
            └─────────────────────────┘
                          │
                          ▼
                  [Question Object]
```

---

## 🔑 Key Design Decisions

### 1. Why Rule-Based Over AI?

**Chosen**: Rule-based parsing with keyword detection
**Why**:
- ✅ **Predictable**: Same input → same output
- ✅ **Fast**: No API calls, instant parsing
- ✅ **No API Keys**: Works offline
- ✅ **Self-Learning**: Can update rules based on feedback
- ✅ **Debuggable**: Clear logic, easy to fix

**Alternative**: LLM-based parsing
**Drawbacks**:
- ❌ Requires API keys
- ❌ Slower (network latency)
- ❌ Non-deterministic
- ❌ Cost per parse

### 2. Why JSON Config Over Database Schema?

**Chosen**: JSON configuration file
**Why**:
- ✅ **Flexibility**: Easy to add/remove questions
- ✅ **Version Control**: Can track changes in Git
- ✅ **Portable**: Easy to share between environments
- ✅ **Human-Readable**: Easy to review and edit

**Alternative**: Relational database with 50+ columns
**Drawbacks**:
- ❌ Schema changes require migrations
- ❌ Hard to add new questions dynamically
- ❌ Not portable

### 3. Why Dynamic Components Over Hard-Coded?

**Chosen**: Single `DynamicInput` component with type routing
**Why**:
- ✅ **Scalable**: Add new types without changing parent
- ✅ **Maintainable**: Single source of truth
- ✅ **Reusable**: Works for any canvas

**Alternative**: Hard-coded components per question
**Drawbacks**:
- ❌ Requires code changes for new questions
- ❌ Not scalable
- ❌ Defeats the purpose of the generator

---

## 🛠️ Extension Points

### Adding New Component Types

**Example**: Adding a Date Picker

1. **Update Parser** (`parser.py`):
```python
self.component_rules.append((
    {'date', 'deadline', 'schedule'},
    'date-picker'
))
```

2. **Update DynamicInput** (`DynamicInput.jsx`):
```jsx
if (question.componentType === 'date-picker') {
  return (
    <input
      type=\"date\"
      value={value || ''}
      onChange={(e) => handleChange(e.target.value)}
      className=\"input-canvas\"
    />
  );
}
```

### Adding Conditional Logic

**Example**: Show Q5 only if Q4 = \"Premium\"

1. **Add to JSON Config**:
```json
{
  \"id\": \"q5\",
  \"conditional\": {
    \"dependsOn\": \"q4\",
    \"value\": \"Premium\"
  }
}
```

2. **Update QuestionCard**:
```jsx
// In CanvasEngine.jsx
{section.questions.map((question) => {
  if (question.conditional) {
    const depValue = getFieldValue(question.conditional.dependsOn);
    if (depValue !== question.conditional.value) return null;
  }
  return <QuestionCard key={question.id} ... />;
})}
```

---

## 📊 Performance Characteristics

| Operation | Time | Scalability |
|-----------|------|-------------|
| Parse 20 questions | ~50ms | O(n) linear |
| Render canvas | ~200ms | O(n) linear |
| Auto-save (debounced) | 800ms + 50ms API | Constant |
| Progress calculation | <1ms | O(n) linear |
| Load config from API | ~100ms | Constant |

---

## 🔒 Security Considerations

1. **Input Validation**: Parser validates all regex patterns
2. **JSONB Storage**: MongoDB stores user answers in JSONB (safe from injection)
3. **No Code Execution**: Parser never uses `eval()` or `exec()`
4. **CORS Protection**: Backend enforces CORS policy
5. **No Direct File Access**: All file operations are server-side only

---

## 🧪 Testing Strategy

### Parser Testing
```bash
# Unit tests for parser
cd /app/backend
python3 -m pytest test_parser.py

# Test with various inputs
python3 parser.py < test_cases/simple.txt
python3 parser.py < test_cases/complex.txt
python3 parser.py < test_cases/edge_cases.txt
```

### Frontend Testing
- Component tests with React Testing Library
- Integration tests with Playwright
- Visual regression tests for design compliance

### API Testing
```bash
# Test parse endpoint
curl -X POST $API_URL/api/parse -d @test_request.json

# Test save endpoint
curl -X POST $API_URL/api/canvas/save -d @test_state.json

# Test load endpoint
curl $API_URL/api/canvas/test-canvas-id
```

---

## 📈 Metrics & Monitoring

### Key Metrics to Track

1. **Parser Success Rate**: % of successful parses
2. **Average Parse Time**: Time to convert text → JSON
3. **Questions Per Canvas**: Distribution of canvas sizes
4. **Component Type Distribution**: Which types are most used
5. **User Completion Rate**: % of questions answered
6. **Auto-Save Success Rate**: % of successful saves
7. **Response Time**: API latency

---

## 🔮 Roadmap

### Phase 1 (Current) ✅
- [x] Rule-based parser
- [x] Dynamic React engine
- [x] Auto-save functionality
- [x] Progress tracking
- [x] 3 component types (textarea, radio-card, multi-select)

### Phase 2 (Next)
- [ ] Conditional logic (show/hide questions)
- [ ] Validation rules (required, min/max length)
- [ ] More component types (date, slider, file upload)
- [ ] Export to PDF
- [ ] Multi-language support

### Phase 3 (Future)
- [ ] AI-powered parsing (hybrid approach)
- [ ] Collaborative editing (real-time)
- [ ] Version history & rollback
- [ ] Analytics dashboard
- [ ] Template library

---

**System Version**: 2.0  
**Last Updated**: February 2026  
**Maintained By**: AtliQ Technologies
