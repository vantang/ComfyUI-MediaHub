"""Seed Volcengine (ARK) Seedream image generation adapter."""

from __future__ import annotations

from typing import Any, Callable

import requests

from ...core.contracts import ImageResult

BASE_URL = "https://ark.cn-beijing.volces.com/api/v3/images/generations"

MODELS = [
    "doubao-seedream-5-0-260128",
    "doubao-seedream-4-5-251128",
    "doubao-seedream-4-0-250828",
]

SIZE_TIERS_BY_MODEL: dict[str, list[str]] = {
    "doubao-seedream-5-0-260128": ["2K", "3K", "4K"],
    "doubao-seedream-4-5-251128": ["2K", "4K"],
    "doubao-seedream-4-0-250828": ["1K", "2K", "4K"],
}


class SeedVolcengineImageError(RuntimeError):
    pass


def _validate_common(prompt: str, model: str) -> None:
    if model not in MODELS:
        raise ValueError(f"Unsupported Seedream model: {model}")
    if not prompt.strip():
        raise ValueError("Prompt is required")


def build_t2i_payload(
    *,
    model: str,
    prompt: str,
    size: str,
    response_format: str,
    watermark: bool,
    seed: int,
) -> dict[str, Any]:
    _validate_common(prompt, model)
    payload: dict[str, Any] = {
        "model": model,
        "prompt": prompt.strip(),
        "size": size,
        "response_format": response_format,
        "watermark": watermark,
    }
    if seed >= 0:
        payload["seed"] = seed
    return payload


def build_i2i_payload(
    *,
    model: str,
    prompt: str,
    size: str,
    response_format: str,
    watermark: bool,
    seed: int,
    images: list[str],
) -> dict[str, Any]:
    _validate_common(prompt, model)
    if not images:
        raise ValueError("At least one input image is required for I2I")
    payload: dict[str, Any] = {
        "model": model,
        "prompt": prompt.strip(),
        "size": size,
        "response_format": response_format,
        "watermark": watermark,
    }
    if seed >= 0:
        payload["seed"] = seed
    if len(images) == 1:
        payload["image"] = images[0]
    else:
        payload["image"] = images
    return payload


def generate_images(
    api_key: str,
    payload: dict[str, Any],
    post: Callable[..., Any] = requests.post,
) -> tuple[list[tuple[str, str]], dict[str, Any]]:
    if not api_key.strip():
        raise ValueError("Seed Volcengine API key (ARK_API_KEY) is required")
    response = post(
        url=BASE_URL,
        headers={
            "Authorization": f"Bearer {api_key.strip()}",
            "Content-Type": "application/json",
        },
        json=payload,
        timeout=180,
    )
    try:
        raw = response.json()
    except ValueError:
        raw = {}
    if not response.ok:
        error_msg = raw.get("error", {}).get("message", "") if isinstance(raw.get("error"), dict) else ""
        raise SeedVolcengineImageError(
            f"Seed Volcengine image generation failed ({response.status_code}): {error_msg or response.text}"
        )

    if isinstance(raw.get("error"), dict) and raw["error"].get("message"):
        raise SeedVolcengineImageError(raw["error"]["message"])

    data = raw.get("data") or []
    sources: list[tuple[str, str]] = []
    for item in data:
        if not isinstance(item, dict):
            continue
        if item.get("error"):
            continue
        if item.get("url"):
            sources.append(("url", item["url"]))
        elif item.get("b64_json"):
            sources.append(("base64", item["b64_json"]))
    if not sources:
        error_msg = None
        for item in data:
            if isinstance(item, dict) and isinstance(item.get("error"), dict):
                error_msg = item["error"].get("message")
                break
        raise SeedVolcengineImageError(
            error_msg or "Seed Volcengine response did not contain image results"
        )
    return sources, raw


def generate_adapter(api_key: str, payload: dict[str, Any]) -> ImageResult:
    sources, raw = generate_images(api_key, payload)
    return ImageResult(
        sources,
        [value for kind, value in sources if kind == "url"],
        raw,
    )
