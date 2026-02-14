# Strategy Canvas Builder - User Guide

## 🚀 Getting Started (3 Steps)

### Step 1: Open the Builder
Visit: **https://canvas-generator-1.preview.emergentagent.com/builder**

### Step 2: Write Your Questionnaire

**Format:**
```
Phase 1: Your Phase Title
Context: Brief description of this phase.

1. Question Label: What is your question?

Reasoning: Why this question matters.

2. Another Question: With options?

Options:
- Option 1
- Option 2
- Option 3

Reasoning: This helps us understand...
```

**Or click "Load Sample Questionnaire"** to see a working example!

### Step 3: Generate & Deploy
1. Click **"Generate Canvas"**
2. Review the preview
3. Click **"Deploy & View Canvas"**
4. Done! Your canvas is live.

---

## 🎨 Writing Guidelines

### ✅ Do's
- Start each phase with `Phase X: Title`
- Number your questions: `1.`, `2.`, `3.`
- Add `Reasoning:` blocks to explain why
- Use `Options:` with bullet points for choices
- Keep descriptions concise and clear

### ❌ Don'ts
- Don't skip phase numbers
- Don't forget the colon after "Phase 1:"
- Don't mix numbering (stick to 1, 2, 3...)
- Don't use special formatting (bold, italics)

---

## 🧠 Parser Intelligence

The parser automatically:
- **Detects component types**: textarea, radio buttons, or multi-select
- **Maps icons**: Based on question keywords
- **Extracts options**: From bulleted lists
- **Assigns colors**: Blue, purple, green, amber for phases

### Component Type Detection

| Keywords in Question | Component Type |
|---------------------|----------------|
| alignment, vision, mission, goals | Textarea (free-form) |
| strategy, monetization, approach | Radio buttons (single select) |
| metrics, features, challenges | Multi-select (tag chips) |

---

## 💡 Examples

### Example 1: Simple Survey

```
Phase 1: Customer Feedback
Context: Understanding your experience.

1. Overall Satisfaction: How satisfied are you?

Options:
- Very Satisfied
- Satisfied
- Neutral
- Dissatisfied

Reasoning: This helps us measure customer happiness.
```

### Example 2: Product Roadmap

```
Phase 1: Feature Planning
Context: Deciding what to build next.

1. Top Priority Features: Which features matter most?

Options:
- Mobile App
- API Access
- Advanced Analytics
- Team Collaboration
- Custom Integrations

Reasoning: This prioritizes our development roadmap.

2. Budget Range: What's your budget?

Reasoning: This helps us recommend the right tier.
```

---

## 🔧 Troubleshooting

### Parser not detecting options?
- Ensure you have `Options:` on its own line
- Use bullet points with `-` or `•`
- Leave a blank line before options

### Wrong component type?
- After generating, you can edit the JSON
- Click "Show JSON" in the preview
- Or add keywords to guide the parser

### Questions not appearing?
- Check numbering: must be `1.`, `2.`, `3.`
- Ensure there's a colon after the label
- Leave blank lines between questions

---

## 🎯 Pro Tips

1. **Start with the sample** - Click "Load Sample" to see the format
2. **Use clear labels** - Question labels become section headers
3. **Keep reasoning short** - 1-2 sentences max
4. **Group related questions** - Use phases to organize
5. **Test as you go** - Generate preview frequently

---

## 🌐 URLs

- **Builder**: `/builder` - Create canvases
- **Canvas**: `/canvas` - Fill canvases
- **Root**: `/` - Redirects to builder

---

## 📊 Preview Features

After generating, you can:
- ✅ See total phases and questions
- ✅ View component types for each question
- ✅ Check if options were detected
- ✅ Toggle between preview and JSON view
- ✅ Edit and regenerate if needed

---

## 🚀 Deployment

When you click "Deploy & View Canvas":
1. Configuration is saved to the backend
2. Canvas becomes immediately accessible
3. You're redirected to the live canvas
4. Users can start answering questions
5. Responses auto-save to database

---

## ❓ Need Help?

- Check `/app/README_PARSER.md` for detailed docs
- See `/app/ARCHITECTURE.md` for technical details
- Review sample questionnaire for format reference

---

**Built with ❤️ by AtliQ Technologies**
