from typing import Any, Callable

import requests


MINIMAX_CN_IMAGE_GENERATION_URL = "https://api.minimaxi.com/v1/image_generation"
MODELS = ("image-01", "image-01-live")
ASPECT_RATIOS = ("1:1", "16:9", "4:3", "3:2", "2:3", "3:4", "9:16", "21:9")
STYLE_TYPES = ("漫画", "元气", "中世纪", "水彩")
RESPONSE_FORMATS = ("url", "base64")


class MiniMaxCNAPIError(RuntimeError):
    """Raised when MiniMax CN returns an invalid or unsuccessful response."""


def build_payload(
    prompt: str,
    model: str,
    size_mode: str,
    aspect_ratio: str,
    width: int,
    height: int,
    use_seed: bool,
    seed: int,
    n: int,
    response_format: str,
    prompt_optimizer: bool,
    aigc_watermark: bool,
    style_type: str,
    style_weight: float,
    use_style: bool,
) -> dict[str, Any]:
    prompt = prompt.strip()
    if not prompt:
        raise ValueError("Prompt is required")
    if len(prompt) > 1500:
        raise ValueError("Prompt must not exceed 1500 characters")
    if model not in MODELS:
        raise ValueError(f"Unsupported MiniMax CN model: {model}")
    if response_format not in RESPONSE_FORMATS:
        raise ValueError(f"Unsupported response format: {response_format}")
    if not 1 <= n <= 9:
        raise ValueError("n must be between 1 and 9")
    if use_seed and not 0 <= seed <= 9223372036854775807:
        raise ValueError("seed must be a non-negative int64")
    if size_mode not in ("aspect_ratio", "custom"):
        raise ValueError(f"Unsupported size mode: {size_mode}")

    payload = {
        "model": model,
        "prompt": prompt,
        "response_format": response_format,
        "n": n,
        "prompt_optimizer": prompt_optimizer,
        "aigc_watermark": aigc_watermark,
    }
    if use_seed:
        payload["seed"] = seed

    if size_mode == "custom":
        if model != "image-01":
            raise ValueError("Custom width and height are only supported by image-01")
        _validate_dimension("width", width)
        _validate_dimension("height", height)
        payload.update(width=width, height=height)
    else:
        if aspect_ratio not in ASPECT_RATIOS:
            raise ValueError(f"Unsupported aspect ratio: {aspect_ratio}")
        if model == "image-01-live" and aspect_ratio == "21:9":
            raise ValueError("21:9 is only supported by image-01")
        payload["aspect_ratio"] = aspect_ratio

    if model == "image-01-live" and use_style:
        if style_type not in STYLE_TYPES:
            raise ValueError(f"Unsupported style type: {style_type}")
        if not 0 < style_weight <= 1:
            raise ValueError("style_weight must be greater than 0 and at most 1")
        payload["style"] = {
            "style_type": style_type,
            "style_weight": style_weight,
        }

    return payload


def _validate_dimension(name: str, value: int) -> None:
    if not 512 <= value <= 2048:
        raise ValueError(f"{name} must be between 512 and 2048")
    if value % 8 != 0:
        raise ValueError(f"{name} must be a multiple of 8")


def generate_minimax_cn_images(
    api_key: str,
    payload: dict[str, Any],
    post: Callable[..., Any] = requests.post,
) -> tuple[list[tuple[str, str]], dict[str, Any]]:
    if not api_key.strip():
        raise ValueError("MiniMax CN API key is required")

    response = post(
        url=MINIMAX_CN_IMAGE_GENERATION_URL,
        headers={
            "Authorization": f"Bearer {api_key.strip()}",
            "Content-Type": "application/json",
        },
        json=payload,
        timeout=120,
    )
    response.raise_for_status()

    try:
        raw = response.json()
    except ValueError as exc:
        raise MiniMaxCNAPIError("MiniMax CN returned invalid JSON") from exc

    base_resp = raw.get("base_resp") or {}
    status_code = base_resp.get("status_code")
    if status_code != 0:
        status_msg = base_resp.get("status_msg") or "unknown MiniMax CN error"
        raise MiniMaxCNAPIError(f"MiniMax CN API error {status_code}: {status_msg}")

    data = raw.get("data") or {}
    response_format = payload.get("response_format", "url")
    if response_format == "base64":
        values = data.get("image_base64") or []
        source_type = "base64"
    else:
        values = data.get("image_urls") or []
        source_type = "url"

    if not values or not all(isinstance(value, str) and value for value in values):
        raise MiniMaxCNAPIError(
            f"MiniMax CN response did not contain {response_format} images"
        )

    return [(source_type, value) for value in values], raw
