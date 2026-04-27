import json
import os
from typing import Any, Dict

from openai import AsyncOpenAI


def _build_fallback_summary(payload: Dict[str, Any]) -> str:
    key_metrics = ", ".join(f"{m['label']}: {m['value']}" for m in payload["metrics"][:3])
    return (
        f"{payload['company_name']} ({payload['ticker']}) shows a stable earnings profile "
        f"as of {payload['as_of_date']}. Key metrics include {key_metrics}. "
        "Near-term performance appears constructive, while execution and macro conditions remain "
        "important watchpoints."
    )


async def generate_summary(payload: Dict[str, Any]) -> str:
    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
    if not api_key:
        return _build_fallback_summary(payload)

    client = AsyncOpenAI(api_key=api_key)
    prompt = (
        "You are an internal equity research assistant. Generate a concise earnings summary in "
        "4-6 sentences based on the structured payload. Keep it objective and decision-focused."
        "\n\nPayload:\n"
        + json.dumps(payload, default=str)
    )

    response = await client.responses.create(
        model=model,
        input=prompt,
        temperature=0.2,
    )
    text = response.output_text.strip()
    return text or _build_fallback_summary(payload)
