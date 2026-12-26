"""Optional local manager advice. Decisions are always bounded by company rules."""
import json
from urllib.request import Request, urlopen

POLICY_SCHEMA = {
    "type": "object",
    "properties": {
        "purchasing": {"type": "string", "enum": ["cash", "balanced", "availability"]},
        "pricing": {"type": "string", "enum": ["hold", "moderate"]},
        "staffing": {"type": "string", "enum": ["lean", "balanced", "buffer"]},
        "reason": {"type": "string"},
    },
    "required": ["purchasing", "pricing", "staffing", "reason"],
    "additionalProperties": False,
}
DEFAULT_POLICY = {
    "purchasing": "balanced", "pricing": "moderate", "staffing": "balanced",
    "reason": "Balanced stock availability, margin and staffing.",
}


def validate_policy(value):
    if not isinstance(value, dict):
        return None
    if value.get("purchasing") not in ("cash", "balanced", "availability"):
        return None
    if value.get("pricing") not in ("hold", "moderate"):
        return None
    if value.get("staffing") not in ("lean", "balanced", "buffer"):
        return None
    reason = value.get("reason")
    if not isinstance(reason, str) or not reason.strip():
        return None
    return {key: value[key] for key in ("purchasing", "pricing", "staffing")} | {"reason": reason.strip()[:240]}


def manager_policy(summary, model=None):
    """Use one local Ollama request per store-day, with a deterministic fallback."""
    fallback = dict(DEFAULT_POLICY)
    if summary["cash_paise"] < summary["opening_cash_paise"] // 4:
        fallback.update(purchasing="cash", staffing="lean", reason="Preserve working capital.")
    elif summary["low_stock_products"] > 8:
        fallback.update(purchasing="availability", reason="Prioritize recurring stock shortages.")
    if not model:
        return fallback, "rules"
    body = {
        "model": model, "stream": False, "format": POLICY_SCHEMA,
        "options": {"temperature": 0},
        "messages": [
            {"role": "system", "content": "You manage a simulated supermarket. Choose only the allowed policy values. "
             "Use the supplied aggregate figures. Give a short business reason."},
            {"role": "user", "content": json.dumps(summary)},
        ],
    }
    request = Request("http://127.0.0.1:11434/api/chat", data=json.dumps(body).encode(),
                      headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urlopen(request, timeout=12) as response:
            result = json.load(response)
        policy = validate_policy(json.loads(result["message"]["content"]))
        if policy:
            return policy, "ollama"
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return fallback, "rules (local model unavailable)"
