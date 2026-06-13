from typing import Any, Callable

import requests

from ...core.contracts import ImageResult


URL = "https://apihub.agnes-ai.com/v1/images/generations"
MODEL = "agnes-image-2.1-flash"


class AgnesAPIError(RuntimeError):
    pass


def _base(prompt: str, width: int, height: int) -> dict[str, Any]:
    prompt = prompt.strip()
    if not prompt:
        raise ValueError("Prompt is required")
    if width <= 0 or height <= 0:
        raise ValueError("width and height must be positive")
    return {"model": MODEL, "prompt": prompt, "size": f"{width}x{height}"}


def build_t2i_payload(prompt: str, width: int, height: int, response_format: str):
    payload = _base(prompt, width, height)
    if response_format == "base64":
        payload["return_base64"] = True
    elif response_format == "url":
        payload["extra_body"] = {"response_format": "url"}
    else:
        raise ValueError(f"Unsupported response format: {response_format}")
    return payload


def build_i2i_payload(
    prompt: str, width: int, height: int, images: list[str], response_format: str
):
    if not images:
        raise ValueError("At least one input image is required")
    payload = _base(prompt, width, height)
    output = "b64_json" if response_format == "base64" else "url"
    if response_format not in ("url", "base64"):
        raise ValueError(f"Unsupported response format: {response_format}")
    payload["image"] = images
    payload["extra_body"] = {"response_format": output}
    return payload


def generate_images(
    api_key: str,
    payload: dict[str, Any],
    post: Callable[..., Any] = requests.post,
):
    if not api_key.strip():
        raise ValueError("Agnes API key is required")
    response = post(
        url=URL,
        headers={
            "Authorization": f"Bearer {api_key.strip()}",
            "Content-Type": "application/json",
        },
        json=payload,
        timeout=180,
    )
    response.raise_for_status()
    try:
        raw = response.json()
    except ValueError as exc:
        raise AgnesAPIError("Agnes returned invalid JSON") from exc
    data = raw.get("data") or []
    sources = []
    for item in data:
        if item.get("url"):
            sources.append(("url", item["url"]))
        elif item.get("b64_json"):
            sources.append(("base64", item["b64_json"]))
    if not sources:
        message = raw.get("error", {}).get("message") if isinstance(raw.get("error"), dict) else None
        raise AgnesAPIError(message or "Agnes response did not contain an image result")
    return sources, raw


def generate_adapter(api_key: str, payload: dict[str, Any]) -> ImageResult:
    sources, raw = generate_images(api_key, payload)
    return ImageResult(sources, [value for kind, value in sources if kind == "url"], raw)
