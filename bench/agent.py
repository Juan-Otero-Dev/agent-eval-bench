"""Ask Claude to sort one order and hand back its answer."""
import json

MODEL = "claude-opus-5-5"

ANSWER_SCHEMA = {
    "type": "object",
    "properties": {
        "shipping_class": {"type": "string", "enum": ["dry", "frozen", "mixed"]},
        "service": {"type": "string", "enum": ["ground", "overnight"]},
        "needs_review": {"type": "boolean"},
    },
    "required": ["shipping_class", "service", "needs_review"],
    "additionalProperties": False,
}


def triage(client, prompt, order):
    response = client.beta.messages.create(
        model=MODEL,
        # Thinking is always on for this model and counts against max_tokens, so leave it room.
        max_tokens=16000,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        system=prompt,
        messages=[{"role": "user", "content": json.dumps(order)}],
        # Sorting is a simple call, so low effort keeps each run cheap without hurting the answer.
        output_config={"effort": "low", "format": {"type": "json_schema", "schema": ANSWER_SCHEMA}},
    )
    if response.stop_reason in ("refusal", "max_tokens"):
        raise RuntimeError(f"No usable answer for order {order['id']}: {response.stop_reason}")
    return json.loads(next(block.text for block in response.content if block.type == "text"))
