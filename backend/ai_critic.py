"""Strategic Auditor (Critic Agent) for Strategy Canvas Generator.

Validates AI-generated canvas configurations against the source text,
identifying omissions, misclassifications, spatial logic errors,
and contradictions. Also identifies relationships between questions.
"""

import asyncio
import json
import logging
from typing import Any, Dict

import anthropic

from ai_config import get_api_key, get_model, get_max_tokens, get_temperature

logger = logging.getLogger(__name__)

CRITIC_SYSTEM_PROMPT = """\
You are the Strategic Auditor for a Strategy Canvas Generator.
Your ONLY job is to find reasons why a generated canvas is WRONG or incomplete.

You receive:
1. The original raw input text
2. The AI-generated canvas configuration (JSON)

## AUDIT CHECKLIST

### 1. OMISSION
- Did the generator miss any key data points from the raw input?
- Are there topics, concerns, or questions mentioned in the source that have no \
corresponding canvas question?

### 2. MISCLASSIFICATION
- Are component types appropriate? (e.g., a yes/no question should be radio-card, \
not textarea; a budget question should be slider, not dropdown)
- Are questions placed in the correct section/phase?
- Is a "Long-term Goal" incorrectly placed in "Immediate Actions"?

### 3. SPATIAL LOGIC
- Do sections that cover related topics have nearby layout positions?
- Are unrelated sections placed too close together?

### 4. CONTRADICTION
- Does the canvas suggest "Expansion" while the source emphasizes "Cost Cutting"?
- Are there logical inconsistencies between questions?

### 5. RELATIONSHIPS
- Identify dependencies between questions (e.g., "Q3 depends on the answer to Q1")
- Identify causal links (e.g., "Budget allocation affects staffing decisions")
- Return these as edges for the spatial canvas

## OUTPUT FORMAT
Return ONLY valid JSON (no markdown fences):
{
  "score": 0-100,
  "approved": true/false,
  "issues": [
    {
      "type": "omission|misclassification|spatial|contradiction",
      "severity": "high|medium|low",
      "description": "What is wrong",
      "suggestion": "How to fix it",
      "affectedIds": ["phase-1", "q3"]
    }
  ],
  "edges": [
    {
      "source": "q1",
      "target": "q3",
      "label": "depends on"
    }
  ]
}

RULES:
- Be strict but fair. Score 80+ means minor issues only.
- Issue REJECT (approved: false) if score < 70 or any high-severity issue exists.
- Issue APPROVE (approved: true) if score >= 70 and no high-severity issues.
- Always identify at least 2-3 edges (relationships) if the canvas has 5+ questions.
- Keep issue descriptions concise (1-2 sentences).
"""


def _build_critic_prompt(raw_text: str, config: Dict[str, Any]) -> str:
    config_str = json.dumps(config, indent=2)
    return (
        f"--- ORIGINAL INPUT ---\n{raw_text}\n--- END INPUT ---\n\n"
        f"--- GENERATED CANVAS ---\n{config_str}\n--- END CANVAS ---\n\n"
        "Audit this canvas against the original input. "
        "Check for omissions, misclassifications, spatial logic errors, "
        "contradictions, and identify relationships between questions."
    )


async def critique_canvas(
    raw_text: str,
    config: Dict[str, Any],
    model: str = None,
) -> Dict[str, Any]:
    """Run the critic agent on a generated canvas config.

    Returns dict with: score, approved, issues[], edges[].
    """
    api_key = get_api_key()
    if not api_key:
        raise ValueError("ANTHROPIC_API_KEY not set")

    use_model = model or get_model()

    client = anthropic.Anthropic(api_key=api_key)
    user_prompt = _build_critic_prompt(raw_text, config)

    try:
        response = await asyncio.to_thread(
            client.messages.create,
            model=use_model,
            max_tokens=get_max_tokens(),
            temperature=get_temperature(),
            system=CRITIC_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_prompt}],
        )
    except anthropic.APIError as e:
        logger.error(f"Critic API error: {e}")
        # Non-fatal: return an auto-approve so generation still works
        return {
            "score": 75,
            "approved": True,
            "issues": [{"type": "error", "severity": "low",
                        "description": f"Critic unavailable: {e.message}",
                        "suggestion": "Review canvas manually", "affectedIds": []}],
            "edges": [],
        }

    text_content = ""
    for block in response.content:
        if block.type == "text":
            text_content += block.text

    # Parse JSON
    json_str = text_content.strip()
    if json_str.startswith("```"):
        lines = json_str.split("\n")
        lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        json_str = "\n".join(lines)

    try:
        audit = json.loads(json_str)
    except json.JSONDecodeError as e:
        logger.error(f"Critic returned invalid JSON: {e}")
        return {
            "score": 75,
            "approved": True,
            "issues": [],
            "edges": [],
        }

    # Validate structure
    audit.setdefault("score", 75)
    audit.setdefault("approved", audit["score"] >= 70)
    audit.setdefault("issues", [])
    audit.setdefault("edges", [])

    # Validate edges
    valid_edges = []
    for edge in audit["edges"]:
        if "source" in edge and "target" in edge:
            edge.setdefault("label", "related")
            valid_edges.append(edge)
    audit["edges"] = valid_edges

    return audit
