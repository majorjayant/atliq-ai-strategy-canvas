"""AI Orchestrator for Strategy Canvas Generator.

Implements the Analyst → Cartographer → Strategist loop using Claude API
to transform raw text into structured canvas configurations with semantic
understanding far beyond rule-based parsing.
"""

import asyncio
import json
import logging
import time
from typing import Any, Dict, Optional

import anthropic

from ai_config import get_ai_enabled, get_api_key, get_max_tokens, get_model, get_temperature

logger = logging.getLogger(__name__)

# ─── System Prompt ───

ORCHESTRATOR_SYSTEM_PROMPT = """\
You are the Chief Strategy Orchestrator for a Strategy Canvas Generator.
Your goal is to transform messy, unstructured business data (transcripts, notes,
emails, shorthand, structured questionnaires, etc.) into a high-fidelity
strategic canvas configuration.

You operate in three phases:

## PHASE 1: THE ANALYST
- Analyze the input text for core strategic intent.
- Identify "Strategic Clusters" (e.g., Hidden Risks, Market Opportunities, \
Operational Bottlenecks, Growth Levers).
- Do not just extract text; infer the "why" behind statements.
- Determine the natural phases/sections of the strategy.

## PHASE 2: THE CARTOGRAPHER
- Organize identified clusters into logical sections with phase ordering.
- Assign spatial layout coordinates for the infinite canvas view:
  - Each section gets a "layout" object with x, y, width, height (in pixels)
  - Place sections in a grid: ~400px wide, height varies by question count
  - Cluster related sections nearby; leave 60px gaps between sections
  - Use a grid of max 3 columns, wrapping to new rows
  - Example: first section at x:0 y:0, second at x:460 y:0, third at x:920 y:0, \
fourth wraps to x:0 y:600
- For each question, determine the best UI component type:
  - "textarea": Open-ended, qualitative questions
  - "radio-card": Single-choice from distinct options (toggleable)
  - "multi-select": Multiple choices allowed
  - "tagify": Free-form tag entry (e.g., list technologies, skills)
  - "slider": Numeric scale with unit (budget, percentage, headcount)
  - "likert": Agreement/satisfaction scale (typically 1-5)
  - "date-range": Time period selection
  - "dropdown": Single select from many options (6+)
- Assign a relevant Lucide icon name to each question. Common icons:
  Target, TrendingUp, Users, Shield, Lightbulb, BarChart3, Globe, Compass,
  Rocket, Heart, Zap, Brain, Building, DollarSign, Clock, Award, Layers,
  GitBranch, Search, MessageSquare, PieChart, Activity, Briefcase, BookOpen
- Write clear, consultative descriptions and reasoning for each question.
- Generate meaningful placeholder text for inputs.

## PHASE 3: THE STRATEGIST (Self-Reflection)
- Compare your generated output against the original source text.
- Check: Did I miss any key data points? Are classifications correct?
- Check: Does the section ordering make strategic sense?
- Check: Are there contradictions (e.g., suggesting expansion while source \
emphasizes cost-cutting)?
- If you find issues, fix them before producing the final output.

## OUTPUT FORMAT
Return ONLY valid JSON (no markdown fences, no commentary) matching this schema:

{
  "clientName": "string — extracted or inferred canvas name",
  "sections": [
    {
      "id": "phase-N",
      "title": "string — section title",
      "description": "string — 1-2 sentence section context",
      "phase": N,
      "color": "blue|purple|green|amber",
      "layout": { "x": 0, "y": 0, "width": 400, "height": 500 },
      "questions": [
        {
          "id": "qN",
          "label": "string — short question title",
          "description": "string — full question text",
          "icon": "string — Lucide icon name",
          "componentType": "textarea|radio-card|multi-select|tagify|slider|\
likert|date-range|dropdown",
          "placeholder": "string",
          "reasoning": "string — why this question matters strategically",
          "required": true,
          "options": ["string"] // only for radio-card, multi-select, dropdown, tagify
          // Include sliderConfig for slider/likert:
          // "sliderConfig": { "min": 0, "max": 100, "step": 5, "unit": "%", \
"labels": { "0": "Low", "100": "High" } }
          // Include minHeight for textarea: "minHeight": 120
        }
      ]
    }
  ],
  "metadata": {
    "generatedAt": "auto",
    "parserVersion": "ai-orchestrator-1.0",
    "stats": {}
  }
}

RULES:
- Section colors cycle: blue, purple, green, amber (repeat if >4 sections)
- Question IDs must be globally unique: q1, q2, q3... across all sections
- Every question MUST have: id, label, description, icon, componentType, \
placeholder, reasoning, required
- Slider/likert questions MUST include sliderConfig
- Textarea questions should include minHeight: 120
- Infer 3-8 sections depending on input complexity
- Generate 2-6 questions per section
- If the input is very short or vague, still generate a meaningful canvas \
by inferring strategic context
"""

SECTION_COLORS = ["blue", "purple", "green", "amber"]


def _build_user_prompt(raw_text: str, client_name: str) -> str:
    return (
        f"Canvas Name: {client_name}\n\n"
        f"--- RAW INPUT ---\n{raw_text}\n--- END INPUT ---\n\n"
        "Analyze this input and generate a complete strategy canvas configuration. "
        "Remember to perform your self-reflection pass before outputting."
    )


def _ensure_layout(sections: list) -> None:
    """Add default grid layout to sections that lack spatial coordinates."""
    col_width = 460  # 400px card + 60px gap
    max_cols = 3
    y_cursor = 0
    row_max_height = 0

    for s_idx, section in enumerate(sections):
        if "layout" in section and isinstance(section["layout"], dict):
            # Already has layout from AI — skip
            continue
        col = s_idx % max_cols
        if col == 0 and s_idx > 0:
            y_cursor += row_max_height + 60
            row_max_height = 0
        q_count = len(section.get("questions", []))
        height = 200 + q_count * 220
        section["layout"] = {
            "x": col * col_width,
            "y": y_cursor,
            "width": 400,
            "height": height,
        }
        row_max_height = max(row_max_height, height)


def _validate_config(config: Dict[str, Any]) -> Dict[str, Any]:
    """Validate and fix the AI-generated config to match expected schema."""
    if "sections" not in config or not isinstance(config["sections"], list):
        raise ValueError("AI output missing 'sections' array")

    if not config["sections"]:
        raise ValueError("AI output has empty 'sections' array")

    seen_qids = set()
    q_counter = 1

    for s_idx, section in enumerate(config["sections"]):
        # Ensure required section fields
        if "id" not in section:
            section["id"] = f"phase-{s_idx + 1}"
        if "phase" not in section:
            section["phase"] = s_idx + 1
        if "color" not in section:
            section["color"] = SECTION_COLORS[s_idx % len(SECTION_COLORS)]
        if "title" not in section:
            section["title"] = f"Section {s_idx + 1}"
        if "description" not in section:
            section["description"] = ""
        if "questions" not in section or not isinstance(section["questions"], list):
            section["questions"] = []

        for q in section["questions"]:
            # Ensure unique question IDs
            if "id" not in q or q["id"] in seen_qids:
                q["id"] = f"q{q_counter}"
            seen_qids.add(q["id"])
            q_counter += 1

            # Ensure required question fields
            q.setdefault("label", "Untitled Question")
            q.setdefault("description", q["label"])
            q.setdefault("icon", "HelpCircle")
            q.setdefault("componentType", "textarea")
            q.setdefault("placeholder", f"Share your thoughts on {q['label'].lower()}...")
            q.setdefault("reasoning", "")
            q.setdefault("required", True)

            # Type-specific defaults
            comp = q["componentType"]
            if comp == "textarea":
                q.setdefault("minHeight", 120)
            elif comp in ("slider", "likert") and "sliderConfig" not in q:
                if comp == "likert":
                    q["sliderConfig"] = {
                        "min": 1, "max": 5, "step": 1, "unit": "",
                        "labels": {"1": "Strongly Disagree", "5": "Strongly Agree"},
                    }
                else:
                    q["sliderConfig"] = {
                        "min": 0, "max": 100, "step": 5, "unit": "%",
                        "labels": {"0": "Low", "100": "High"},
                    }

    # Generate default layout if missing
    _ensure_layout(config["sections"])

    # Ensure metadata
    config.setdefault("metadata", {})
    config["metadata"]["generatedAt"] = "auto"
    config["metadata"]["parserVersion"] = "ai-orchestrator-1.0"

    # Compute stats
    stats = {}
    for section in config["sections"]:
        for q in section["questions"]:
            ct = q["componentType"]
            stats[ct] = stats.get(ct, 0) + 1
    config["metadata"]["stats"] = stats

    return config


async def ai_parse(
    raw_text: str,
    client_name: str = "Generated Canvas",
    model: Optional[str] = None,
    temperature: Optional[float] = None,
) -> Dict[str, Any]:
    """Parse raw text into a canvas config using Claude AI.

    Returns dict with keys: config, ai_metadata (tokens, latency, model).
    Raises ValueError if AI_ENABLED is False or API key is missing.
    """
    if not get_ai_enabled():
        raise ValueError("AI parsing is disabled. Set AI_ENABLED=true to enable.")

    api_key = get_api_key()
    if not api_key:
        raise ValueError(
            "ANTHROPIC_API_KEY not set. Add it to your .env file."
        )

    use_model = model or get_model()
    use_temp = temperature if temperature is not None else get_temperature()

    client = anthropic.Anthropic(api_key=api_key)

    user_prompt = _build_user_prompt(raw_text, client_name)

    start_time = time.time()

    try:
        response = await asyncio.to_thread(
            client.messages.create,
            model=use_model,
            max_tokens=get_max_tokens(),
            temperature=use_temp,
            system=ORCHESTRATOR_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_prompt}],
        )
    except anthropic.APIError as e:
        logger.error(f"Anthropic API error: {e}")
        raise ValueError(f"AI service error: {e.message}") from e

    latency_ms = int((time.time() - start_time) * 1000)

    # Extract text content
    text_content = ""
    for block in response.content:
        if block.type == "text":
            text_content += block.text

    if not text_content.strip():
        raise ValueError("AI returned empty response")

    # Parse JSON — strip markdown fences if present
    json_str = text_content.strip()
    if json_str.startswith("```"):
        # Remove ```json ... ``` wrapper
        lines = json_str.split("\n")
        lines = lines[1:]  # remove opening ```json
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        json_str = "\n".join(lines)

    try:
        config = json.loads(json_str)
    except json.JSONDecodeError as e:
        logger.error(f"AI returned invalid JSON: {e}\nRaw: {text_content[:500]}")
        raise ValueError(
            "AI generated invalid JSON. Try again or use rule-based parsing."
        ) from e

    # Validate and fix the config
    config = _validate_config(config)

    # Override client name
    config["clientName"] = client_name

    ai_metadata = {
        "model": use_model,
        "latency_ms": latency_ms,
        "input_tokens": response.usage.input_tokens,
        "output_tokens": response.usage.output_tokens,
        "stop_reason": response.stop_reason,
    }

    # Run critic agent (max 2 refinement cycles)
    audit = None
    edges = []
    try:
        from ai_critic import critique_canvas

        for attempt in range(2):
            audit = await critique_canvas(raw_text, config, model=use_model)
            edges = audit.get("edges", [])

            if audit.get("approved", True):
                break

            # Critic rejected — refine with feedback
            corrections = "\n".join(
                f"- [{i['type']}] {i['description']} → {i['suggestion']}"
                for i in audit.get("issues", [])
                if i.get("severity") in ("high", "medium")
            )
            if not corrections:
                break

            refinement_prompt = (
                f"The Strategic Auditor found issues with your canvas:\n{corrections}\n\n"
                f"Original input:\n{raw_text}\n\n"
                "Please regenerate the canvas configuration fixing these issues. "
                "Return ONLY valid JSON matching the same schema."
            )

            try:
                refine_response = await asyncio.to_thread(
                    client.messages.create,
                    model=use_model,
                    max_tokens=get_max_tokens(),
                    temperature=use_temp,
                    system=ORCHESTRATOR_SYSTEM_PROMPT,
                    messages=[{"role": "user", "content": refinement_prompt}],
                )
                refine_text = ""
                for block in refine_response.content:
                    if block.type == "text":
                        refine_text += block.text

                refine_str = refine_text.strip()
                if refine_str.startswith("```"):
                    refine_lines = refine_str.split("\n")[1:]
                    if refine_lines and refine_lines[-1].strip() == "```":
                        refine_lines = refine_lines[:-1]
                    refine_str = "\n".join(refine_lines)

                refined_config = json.loads(refine_str)
                config = _validate_config(refined_config)
                config["clientName"] = client_name

                # Update token counts
                ai_metadata["input_tokens"] += refine_response.usage.input_tokens
                ai_metadata["output_tokens"] += refine_response.usage.output_tokens
            except Exception as refine_err:
                logger.warning(f"Refinement attempt {attempt + 1} failed: {refine_err}")
                break
    except Exception as critic_err:
        logger.warning(f"Critic agent failed (non-fatal): {critic_err}")

    # Store edges in config for the spatial canvas
    if edges:
        config.setdefault("metadata", {})
        config["metadata"]["edges"] = edges

    result = {"config": config, "ai_metadata": ai_metadata}
    if audit:
        result["audit"] = audit
    return result
