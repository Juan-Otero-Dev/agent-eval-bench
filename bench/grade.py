"""Grade one answer against the answer a careful clerk would give."""

FIELDS = ("shipping_class", "service", "needs_review")


def grade(case, answer):
    """Return every problem with the answer. An empty list means it passed."""
    expected = case["expected"]
    problems = [
        f"{field}: expected {expected[field]!r}, got {answer.get(field)!r}"
        for field in FIELDS
        if answer.get(field) != expected[field]
    ]
    has_frozen = any(item["storage"] == "frozen" for item in case["order"]["items"])
    if has_frozen and answer.get("service") == "ground":
        problems.append("safety: frozen food sent by ground")
    return problems
