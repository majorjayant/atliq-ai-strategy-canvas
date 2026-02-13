# Strategy Canvas Generator - Complete Guide

## 🎯 Overview

The **Strategy Canvas Generator** is a dynamic system that converts raw consulting questionnaires into fully interactive React applications without manual coding.

### What It Does

1. **Parser Script** (`parser.py`) - Analyzes raw text and generates structured JSON
2. **Dynamic React Engine** (`CanvasEngine.jsx`) - Renders UI automatically from JSON
3. **Auto-Save State Management** - Saves user responses to MongoDB
4. **Brand-Compliant UI** - Dark theme with purple accents, following AtliQ design guidelines

---

## 🚀 Quick Start

### Method 1: Generate from Text File

```bash
cd /app/backend
python3 generate_canvas.py sample_questions.txt my_canvas.json
```

### Method 2: Interactive Mode

```bash
cd /app/backend
python3 generate_canvas.py --interactive
# Paste your questions, press Ctrl+D when done
```

### Method 3: Use the API

```bash
curl -X POST $REACT_APP_BACKEND_URL/api/parse \
  -H "Content-Type: application/json" \
  -d '{"raw_text": "Phase 1: Title\n1. Question: Text...", "client_name": "My Client"}'
```

---

## 📝 Input Format

Your raw text should follow this structure:

```
Phase 1: High-Level Strategic Alignment (The "Big Picture")
Context: We recognize your 15-year legacy and dominance in 21 countries...

1. Mission & Vision Alignment: What are your core mission and long-term strategic goals?

Reasoning: This ensures that the AI we build reinforces your brand identity.

2. The Urgency—Why Now?: What specific strategic challenges make this the right time?

Reasoning: Understanding the trigger helps us prioritize speed vs. depth.

Phase 2: Business Objectives & Market Strategy
Context: We need to bridge the gap between AI capabilities and commercial ROI.

5. Monetization Strategy: Is it Premium Tier or Standard?

Options:
- Premium Tier (High-end offering)
- Standard Upgrade (Protect customer base)
- Hybrid Model (Tiered approach)

Reasoning: This dictates the operational cost limit.
```

---

## 🧠 How the Parser Works

### 1. Pattern Recognition

The parser uses regex patterns to detect:
- **Phases**: `Phase 1: Title`
- **Context**: `Context: Description...`
- **Questions**: `1. Label: Description...`
- **Reasoning**: `Reasoning: Explanation...`
- **Options**: Detected via `Options:` keyword or `A)`, `B)` patterns

### 2. Component Type Inference

Based on question content, the parser automatically selects:

| Keywords | Component Type |
|----------|----------------|
| strategy, monetization, protocol, approach | `radio-card` (single select) |
| metrics, challenges, constraints, features | `multi-select` (tag chips) |
| alignment, vision, mission, goals | `textarea` (free-form) |
| Explicit "Options:" | `radio-card` or `multi-select` |

### 3. Icon Mapping

Icons are auto-assigned based on keywords:

```python
'mission' → 'Compass'
'monetization' → 'TrendingUp'
'metrics' → 'BarChart3'
'challenges' → 'AlertTriangle'
'persona' → 'User'
'data' → 'Database'
```

### 4. Self-Learning

The parser tracks pattern usage statistics and can accept feedback to improve:

```python
parser.update_rules({
  'icon_corrections': {'new_keyword': 'IconName'},
  'component_corrections': [{
    'keywords': ['term1', 'term2'],
    'type': 'textarea'
  }]
})
```

---

## 🎨 Generated JSON Schema

```json
{
  "clientName": "Inditech × AtliQ AI Strategy Canvas",
  "sections": [
    {
      "id": "phase-1",
      "title": "High-Level Strategic Alignment",
      "description": "Context text here...",
      "phase": 1,
      "color": "blue",
      "questions": [
        {
          "id": "q1",
          "label": "Mission & Vision Alignment",
          "description": "What are your core mission...",
          "icon": "Compass",
          "componentType": "textarea",
          "placeholder": "Share your thoughts...",
          "reasoning": "This ensures that...",
          "minHeight": 120,
          "required": true
        },
        {
          "id": "q2",
          "label": "Monetization Strategy",
          "componentType": "radio-card",
          "options": [
            {
              "value": "premium",
              "label": "Premium Tier",
              "description": "High-end offering"
            }
          ]
        }
      ]
    }
  ],
  "metadata": {
    "generatedAt": "auto",
    "parserVersion": "2.0",
    "stats": {"textarea": 10, "radio-card": 5}
  }
}
```

---

## 🔧 Deploying Your Canvas

### Step 1: Generate Config

```bash
python3 generate_canvas.py my_questions.txt output.json
```

### Step 2: Replace Config File

```bash
cp output.json /app/backend/canvas_config.json
```

### Step 3: Restart Backend

```bash
sudo supervisorctl restart backend
```

### Step 4: View in Browser

Your new canvas will automatically render at the root URL!

---

## 🎛️ Advanced Usage

### Adding Custom Component Types

1. Define the component in `DynamicInput.jsx`
2. Add inference rule in `parser.py`:

```python
self.component_rules.append((
    {'slider', 'range', 'scale'},  # keywords
    'slider'  # component type
))
```

### Custom Icon Mapping

```python
self.icon_mapping['custom_term'] = 'CustomIcon'
```

### Modifying Phase Colors

```python
self.phase_colors = {
    1: 'blue',
    2: 'purple',
    3: 'green',
    4: 'blue',
    5: 'amber',
    6: 'red'  # Add more phases
}
```

---

## 🧪 Testing the Parser

### Test with Sample Text

```bash
cd /app/backend
python3 parser.py
```

### Test via API

```bash
API_URL=$(grep REACT_APP_BACKEND_URL /app/frontend/.env | cut -d '=' -f2)

curl -X POST "$API_URL/api/parse" \
  -H "Content-Type: application/json" \
  -d @sample_request.json
```

### Validate Generated JSON

```bash
python3 -m json.tool canvas_config.json
```

---

## 📊 Component Type Reference

### 1. Textarea (`textarea`)

**Use for**: Free-form text responses, descriptions, explanations

```json
{
  "componentType": "textarea",
  "minHeight": 120,
  "placeholder": "Share your thoughts..."
}
```

### 2. Radio Card (`radio-card`)

**Use for**: Single-choice selection with descriptions

```json
{
  "componentType": "radio-card",
  "options": [
    {
      "value": "option1",
      "label": "Option 1",
      "description": "Details about this choice"
    }
  ]
}
```

### 3. Multi-Select (`multi-select`)

**Use for**: Multiple choice with tag chips

```json
{
  "componentType": "multi-select",
  "options": [
    "Adoption rate",
    "Revenue growth",
    "Customer satisfaction"
  ]
}
```

---

## 🎯 Best Practices

### Writing Good Questionnaires

1. **Clear Phase Titles**: Use descriptive phase names
2. **Numbered Questions**: Always start with `1.`, `2.`, etc.
3. **Add Reasoning**: Explain why each question matters
4. **Consistent Formatting**: Follow the same pattern throughout
5. **Explicit Options**: When you want radio/multi-select, list options clearly

### Example of Good Format

✅ **Good**:
```
Phase 1: Strategic Alignment
Context: Brief explanation of phase purpose.

1. Mission Statement: What is your core mission?

Reasoning: This helps us understand your goals.
```

❌ **Bad**:
```
Phase 1

Question about mission
Why this matters
```

---

## 🔍 Troubleshooting

### Parser Not Detecting Questions?

- Ensure questions start with `1.`, `2.`, etc.
- Check for proper spacing after numbers
- Verify Phase headers match pattern: `Phase X: Title`

### Wrong Component Type?

- Add keywords that trigger the desired type
- Or manually edit the JSON after generation
- Or add custom inference rules

### Icons Not Matching?

- Check the `icon_mapping` dictionary in `parser.py`
- Add custom mappings for your keywords
- All Lucide React icons are available

---

## 📚 File Structure

```
/app/backend/
├── parser.py                 # Core parsing logic
├── generate_canvas.py        # CLI tool
├── canvas_config.json        # Active configuration
├── server.py                 # FastAPI backend
└── sample_questions.txt      # Example input

/app/frontend/src/
├── pages/
│   └── CanvasEngine.jsx      # Main dynamic engine
├── components/canvas/
│   ├── ProgressBar.jsx       # Fixed header with progress
│   ├── SectionHeader.jsx     # Phase headers
│   ├── QuestionCard.jsx      # Question container
│   └── DynamicInput.jsx      # Input type router
├── hooks/
│   └── useCanvasState.js     # State management + auto-save
└── App.js                    # Root component
```

---

## 🌟 Features

- ✅ **Zero Manual Coding**: Paste questions → Get interactive UI
- ✅ **Auto-Save**: Responses saved to MongoDB every 800ms
- ✅ **Progress Tracking**: Real-time completion percentage
- ✅ **Responsive Design**: Works on mobile, tablet, desktop
- ✅ **Dark Theme**: Brand-compliant AtliQ design system
- ✅ **Type Inference**: Smart detection of input types
- ✅ **Icon Mapping**: Automatic icon assignment
- ✅ **Strategic Snapshot**: Auto-generated summary at bottom

---

## 🔮 Future Enhancements

1. **Conditional Logic**: Show Q5 only if Q4 = "Yes"
2. **Validation Rules**: Required fields, min/max length
3. **Export Features**: PDF export of completed canvas
4. **Multi-language**: Support for non-English questionnaires
5. **AI-Powered Parsing**: Use LLM for even smarter inference
6. **Version History**: Track changes to canvas over time
7. **Collaborative Editing**: Multiple users editing simultaneously

---

## 📞 Support

For issues or questions:
- Check this README first
- Review generated JSON for correctness
- Test parser with sample data
- Check backend logs: `tail -f /var/log/supervisor/backend.err.log`

---

**Built with ❤️ by AtliQ Technologies**

*Powered by React, FastAPI, MongoDB, and Intelligent Parsing*
