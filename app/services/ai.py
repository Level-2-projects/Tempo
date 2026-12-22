"""Optional Gemini layer. Returns None when there is no key or the call fails."""

import json
import os
from urllib.request import Request, urlopen


def ask_json(prompt):
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        return None
    model = os.environ.get("GEMINI_MODEL", "gemini-flash-latest")
    body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json"},
    }
    req = Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        json.dumps(body).encode(),
        {"Content-Type": "application/json", "x-goog-api-key": key},
    )
    try:
        with urlopen(req, timeout=30) as r:
            return json.loads(json.load(r)["candidates"][0]["content"]["parts"][0]["text"])
    except Exception:
        return None
