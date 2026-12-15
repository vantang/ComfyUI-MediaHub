import json
from urllib.parse import urlsplit

import requests


class FliqError(RuntimeError):
    pass


def check_error(raw, key, status=200):
    if not isinstance(raw, dict):
        raise FliqError(f"Fliq returned an invalid response (HTTP {status})")
    error = raw.get("error")
    if error is not None or not 200 <= status < 300:
        details = error if isinstance(error, dict) else {}
        code = details.get("code", "Request failed")
        message = details.get("message", "Check the request and account in the Fliq console.")
        raise FliqError(f"Fliq HTTP {status} {code} — {message}".replace(key, "[redacted]"))


def request(api_key, path, payload=None):
    key = api_key.strip()
    if not key:
        raise ValueError("Fliq API key is required")
    url = "https://api.letsfliq.com" + path
    headers = {"Authorization": f"Bearer {key}"}
    if payload is None:
        response = requests.get(url, headers=headers, timeout=30, allow_redirects=False)
    else:
        body = json.dumps(payload, ensure_ascii=False, allow_nan=False).encode()
        if len(body) > 64 * 1024 * 1024:
            raise ValueError("Fliq request exceeds 64 MB. Use smaller files or pass URLs.")
        headers["Content-Type"] = "application/json"
        response = requests.post(url, headers=headers, data=body, timeout=300, allow_redirects=False)
    if "json" not in response.headers.get("Content-Type", "").lower():
        raise FliqError(f"Fliq returned a non-JSON response (HTTP {response.status_code})")
    raw = response.json()
    check_error(raw, key, response.status_code)
    return raw


def valid_url(value):
    if not isinstance(value, str):
        return False
    parsed = urlsplit(value)
    return parsed.scheme in ("http", "https") and bool(parsed.hostname) and not parsed.username


def urls(text):
    values = [line.strip() for line in text.splitlines() if line.strip()]
    if not all(valid_url(value) for value in values):
        raise ValueError("Pass one HTTP(S) media URL per line")
    return values


def validate_choices(choices, **values):
    for name, allowed in choices.items():
        if values[name] not in allowed:
            raise ValueError(f"Unsupported Fliq {name}. Choose from {allowed}")
