"""Wan Bailian CN (DashScope) image generation adapter.

Synchronous API: POST /services/aigc/multimodal-generation/generation
Models: wan2.7-image-pro, wan2.7-image
Auth: DASHSCOPE_API_KEY (Bearer token)
"""

from __future__ import annotations

from typing import Any, Callable

import requests

from ...core.contracts import ImageResult

BASE_URL = "https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation"

MODELS = ["wan2.7-image-pro", "wan2.7-image"]

SIZE_TIERS: dict[str, list[str]] = {
    "wan2.7-image-pro": ["1K", "2K", "4K"],
    "wan2.7-image": ["1K", "2K"],
}


class WanBailianImageError(RuntimeError):
    pass


def _validate(model: str, prompt: str) -> None:
    if model not in MODELS:
        raise ValueError(f"Unsupported Wan image model: {model}")
    if not prompt.strip():
        raise ValueError("Prompt is required")


def _build_content(prompt: str, images: list[str] | None = None) -> list[dict[str, Any]]:
    content: list[dict[str, Any]] = []
    if images:
        for img in images:
            content.append({"image": img})
    content.append({"text": prompt.strip()})
    return content


def build_t2i_payload(
    *,
    model: str,
    prompt: str,
    size: str,
    n: int,
    watermark: bool,
    seed: int,
) -> dict[str, Any]:
    _validate(model, prompt)
    payload: dict[str, Any] = {
        "model": model,
        "input": {
            "messages": [
                {"role": "user", "content": _build_content(prompt)},
            ],
        },
        "parameters": {
            "size": size,
            "n": n,
            "watermark": watermark,
        },
    }
    if seed >= 0:
        payload["parameters"]["seed"] = seed
    return payload


def build_i2i_payload(
    *,
    model: str,
    prompt: str,
    size: str,
    n: int,
    watermark: bool,
    seed: int,
    images: list[str],
) -> dict[str, Any]:
    _validate(model, prompt)
    if not images:
        raise ValueError("At least one input image is required for I2I")
    payload: dict[str, Any] = {
        "model": model,
        "input": {
            "messages": [
                {"role": "user", "content": _build_content(prompt, images)},
            ],
        },
        "parameters": {
            "size": size,
            "n": n,
            "watermark": watermark,
        },
    }
    if seed >= 0:
        payload["parameters"]["seed"] = seed
    return payload


def generate_images(
    api_key: str,
    payload: dict[str, Any],
    post: Callable[..., Any] = requests.post,
) -> tuple[list[tuple[str, str]], dict[str, Any]]:
    if not api_key.strip():
        raise ValueError("Wan Bailian CN API key (DASHSCOPE_API_KEY) is required")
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
        error_msg = raw.get("message", "") if isinstance(raw.get("message"), str) else ""
        raise WanBailianImageError(
            f"Wan Bailian CN image generation failed ({response.status_code}): {error_msg or response.text}"
        )
    if raw.get("code"):
        raise WanBailianImageError(f"Wan Bailian CN error: {raw['code']} - {raw.get('message', '')}")

    output = raw.get("output", {})
    choices = output.get("choices", [])
    sources: list[tuple[str, str]] = []
    for choice in choices:
        message = choice.get("message", {})
        for item in message.get("content", []):
            if item.get("image"):
                sources.append(("url", item["image"]))
    if not sources:
        raise WanBailianImageError("Wan Bailian CN response did not contain image results")
    return sources, raw


def generate_adapter(api_key: str, payload: dict[str, Any]) -> ImageResult:
    sources, raw = generate_images(api_key, payload)
    return ImageResult(
        sources,
        [value for kind, value in sources if kind == "url"],
        raw,
    )
