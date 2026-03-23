"""AI Executive Summary Generator.

Generates a 1-page executive summary from filled-out canvas responses,
highlighting key findings, risks, and recommended actions.
"""

import asyncio
import json
import logging
import time
from typing import Any, Dict

import anthropic

from ai_config import get_api_key, get_model, get_max_tokens, get_temperature

logger = logging.getLogger(__name__)

SUMMARY_SYSTEM_PROMPT = """\
You are a Senior Strategy Consultant writing an executive summary.

Given a completed strategy canvas (questions + answers), produce a concise
executive summary suitable for C-level stakeholders.

## OUTPUT FORMAT
Return ONLY valid JSON (no markdown fences):

{
  "title": "Executive Summary: [Canvas Name]",
  "overview": "2-3 sentence high-level summary of the strategy",
  "key_findings": [
    "Finding 1 — a concrete insight from the responses",
    "Finding 2",
    "Finding 3"
  ],
  "risks": [
    {
      "risk": "Risk description",
      "severity": "high|medium|low",
      "mitigation": "Suggested action"
    }
  ],
  "recommendations": [
    {
      "action": "What to do",
      "priority": "immediate|short-term|long-term",
      "rationale": "Why this matters"
    }
  ],
  "metrics_to_track": [
    "KPI or metric to monitor"
  ]
}

RULES:
- Be specific — reference actual answers, not generic advice
- Identify 3-5 key findings from the responses
- Identify 2-4 risks with severity and mitigation strategies
- Provide 3-5 actionable recommendations with priority levels
- Suggest 3-5 metrics to track progress
- Use professional, consultative tone
- Keep each finding/recommendation to 1-2 sentences
"""


def _build_summary_prompt(canvas: Dict[str, Any], answers: Dict[str, Any]) -> str:
    config = canvas.get("config", {})
    client_name = config.get("clientName", canvas.get("client_name", "Strategy Canvas"))
    sections = config.get("sections", [])

    lines = [f"Canvas: {client_name}\n"]
    for section in sections:
        lines.append(f"\n## {section.get('title', 'Section')}")
        for q in section.get("questions", []):
            qid = q.get("id", "")
            label = q.get("label", "")
            value = answers.get(qid, "")
            if isinstance(value, list):
                value = ", ".join(str(v) for v in value)
            if value:
                lines.append(f"- {label}: {value}")
            else:
                lines.append(f"- {label}: [not answered]")

    return "\n".join(lines)


async def generate_executive_summary(
    canvas: Dict[str, Any],
    answers: Dict[str, Any],
    model: str = None,
) -> Dict[str, Any]:
    """Generate an AI executive summary from canvas responses.

    Returns dict with: summary (structured JSON), ai_metadata.
    """
    api_key = get_api_key()
    if not api_key:
        raise ValueError("ANTHROPIC_API_KEY not set")

    use_model = model or get_model()
    client = anthropic.Anthropic(api_key=api_key)
    user_prompt = _build_summary_prompt(canvas, answers)

    start_time = time.time()

    try:
        response = await asyncio.to_thread(
            client.messages.create,
            model=use_model,
            max_tokens=get_max_tokens(),
            temperature=get_temperature(),
            system=SUMMARY_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_prompt}],
        )
    except anthropic.APIError as e:
        logger.error(f"Summary API error: {e}")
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
        summary = json.loads(json_str)
    except json.JSONDecodeError as e:
        logger.error(f"Summary AI returned invalid JSON: {e}")
        raise ValueError("AI generated invalid summary") from e

    # Validate structure
    summary.setdefault("title", "Executive Summary")
    summary.setdefault("overview", "")
    summary.setdefault("key_findings", [])
    summary.setdefault("risks", [])
    summary.setdefault("recommendations", [])
    summary.setdefault("metrics_to_track", [])

    ai_metadata = {
        "model": use_model,
        "latency_ms": latency_ms,
        "input_tokens": response.usage.input_tokens,
        "output_tokens": response.usage.output_tokens,
    }

    return {"summary": summary, "ai_metadata": ai_metadata}
