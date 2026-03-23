"""AI-powered template generation from industry descriptions.

Generates complete canvas templates with industry-specific questions,
benchmarks, and section structure using Claude API.
"""

import asyncio
import json
import logging
import time
from typing import Any, Dict, Optional

import anthropic

from ai_config import get_api_key, get_model, get_max_tokens, get_temperature

logger = logging.getLogger(__name__)

TEMPLATE_SYSTEM_PROMPT = """\
You are a Strategy Template Designer for a Strategy Canvas Generator platform.

Given an industry or topic description, generate a complete canvas template with
industry-specific questions, benchmarks, and section structure.

Think like a management consultant designing a questionnaire for a client in this
specific domain. Include industry benchmarks, best practices, and domain-specific
terminology.

## OUTPUT FORMAT
Return ONLY valid JSON (no markdown fences, no commentary):

{
  "name": "string — template name (e.g., 'SaaS Go-to-Market Strategy')",
  "description": "string — 2-3 sentence description of what this template covers",
  "category": "string — one of: Strategy, Goals, Business, Operations, Product, \
Marketing, Finance, HR, Compliance, Agile",
  "icon": "string — Lucide icon name (Target, TrendingUp, Users, Shield, etc.)",
  "config": {
    "clientName": "string — default canvas name",
    "sections": [
      {
        "id": "phase-N",
        "title": "string",
        "description": "string — 1-2 sentence context",
        "phase": N,
        "color": "blue|purple|green|amber",
        "questions": [
          {
            "id": "qN",
            "label": "string — short title",
            "description": "string — full question with industry context",
            "icon": "string — Lucide icon",
            "componentType": "textarea|radio-card|multi-select|tagify|slider|\
likert|date-range|dropdown",
            "placeholder": "string",
            "reasoning": "string — why this matters for this industry",
            "required": true,
            "options": ["string"],
            "sliderConfig": { "min": 0, "max": 100, "step": 5, "unit": "%", \
"labels": {} },
            "minHeight": 120
          }
        ]
      }
    ],
    "metadata": {
      "generatedAt": "auto",
      "parserVersion": "ai-template-1.0",
      "stats": {}
    }
  }
}

RULES:
- Generate 3-5 sections with 3-5 questions each
- Use industry-specific language and benchmarks in questions
- Include a mix of component types (not all textarea)
- Section colors cycle: blue, purple, green, amber
- Question IDs must be globally unique: q1, q2, q3...
- Slider/likert questions MUST include sliderConfig
- Textarea questions should include minHeight: 120
- Make questions actionable and strategic, not generic
"""


def _build_template_prompt(industry_description: str) -> str:
    return (
        f"Generate a complete strategy canvas template for:\n\n"
        f"{industry_description}\n\n"
        f"Make the questions specific to this industry/domain. "
        f"Include benchmarks and best practices where relevant."
    )


def _validate_template(data: Dict[str, Any]) -> Dict[str, Any]:
    """Validate and fix the AI-generated template structure."""
    required_top = ["name", "description", "category", "icon", "config"]
    for key in required_top:
        if key not in data:
            raise ValueError(f"Template missing required field: {key}")

    config = data["config"]
    if "sections" not in config or not config["sections"]:
        raise ValueError("Template config missing sections")

    # Validate sections and questions
    seen_qids = set()
    q_counter = 1
    colors = ["blue", "purple", "green", "amber"]

    for s_idx, section in enumerate(config["sections"]):
        section.setdefault("id", f"phase-{s_idx + 1}")
        section.setdefault("phase", s_idx + 1)
        section.setdefault("color", colors[s_idx % len(colors)])
        section.setdefault("title", f"Section {s_idx + 1}")
        section.setdefault("description", "")
        section.setdefault("questions", [])

        for q in section["questions"]:
            if "id" not in q or q["id"] in seen_qids:
                q["id"] = f"q{q_counter}"
            seen_qids.add(q["id"])
            q_counter += 1

            q.setdefault("label", "Untitled Question")
            q.setdefault("description", q["label"])
            q.setdefault("icon", "HelpCircle")
            q.setdefault("componentType", "textarea")
            q.setdefault("placeholder", f"Share your thoughts on {q['label'].lower()}...")
            q.setdefault("reasoning", "")
            q.setdefault("required", True)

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

    # Compute stats
    stats = {}
    for section in config["sections"]:
        for q in section["questions"]:
            ct = q["componentType"]
            stats[ct] = stats.get(ct, 0) + 1
    config.setdefault("metadata", {})
    config["metadata"]["generatedAt"] = "auto"
    config["metadata"]["parserVersion"] = "ai-template-1.0"
    config["metadata"]["stats"] = stats

    return data


async def generate_ai_template(
    industry_description: str,
    model: Optional[str] = None,
) -> Dict[str, Any]:
    """Generate a canvas template from an industry description using Claude AI.

    Returns dict with: template data + ai_metadata.
    """
    api_key = get_api_key()
    if not api_key:
        raise ValueError("ANTHROPIC_API_KEY not set")

    use_model = model or get_model()
    client = anthropic.Anthropic(api_key=api_key)
    user_prompt = _build_template_prompt(industry_description)

    start_time = time.time()

    try:
        response = await asyncio.to_thread(
            client.messages.create,
            model=use_model,
            max_tokens=get_max_tokens(),
            temperature=get_temperature(),
            system=TEMPLATE_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_prompt}],
        )
    except anthropic.APIError as e:
        logger.error(f"Template generation API error: {e}")
        raise ValueError(f"AI service error: {e.message}") from e

    latency_ms = int((time.time() - start_time) * 1000)

    text_content = ""
    for block in response.content:
        if block.type == "text":
            text_content += block.text

    json_str = text_content.strip()
    if json_str.startswith("```"):
        lines = json_str.split("\n")[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        json_str = "\n".join(lines)

    try:
        template_data = json.loads(json_str)
    except json.JSONDecodeError as e:
        logger.error(f"Template AI returned invalid JSON: {e}")
        raise ValueError("AI generated invalid template. Try rephrasing your request.") from e

    template_data = _validate_template(template_data)

    ai_metadata = {
        "model": use_model,
        "latency_ms": latency_ms,
        "input_tokens": response.usage.input_tokens,
        "output_tokens": response.usage.output_tokens,
    }

    return {"template": template_data, "ai_metadata": ai_metadata}
