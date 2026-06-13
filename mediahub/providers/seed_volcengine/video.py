"""Seed Volcengine (ARK) Seedance video generation adapter."""

from __future__ import annotations

from typing import Any, Callable

import requests

from ...core.contracts import MediaJob

CREATE_URL = "https://ark.cn-beijing.volces.com/api/v3/contents/generations/tasks"
QUERY_BASE = "https://ark.cn-beijing.volces.com/api/v3/contents/generations/tasks"

MODELS = [
    "doubao-seedance-2-0-260128",
    "doubao-seedance-2-0-fast-260128",
    "doubao-seedance-1-5-pro-251215",
    "doubao-seedance-1-0-pro-250528",
    "doubao-seedance-1-0-pro-fast-251015",
]

RESOLUTIONS = ["480p", "720p", "1080p"]

RATIOS = ["16:9", "4:3", "1:1", "3:4", "9:16", "21:9", "adaptive"]

DEFAULT_RESOLUTION: dict[str, str] = {
    "doubao-seedance-2-0-260128": "720p",
    "doubao-seedance-2-0-fast-260128": "720p",
    "doubao-seedance-1-5-pro-251215": "720p",
    "doubao-seedance-1-0-pro-250528": "1080p",
    "doubao-seedance-1-0-pro-fast-251015": "1080p",
}

DURATION_RANGE: dict[str, tuple[int, int]] = {
    "doubao-seedance-2-0-260128": (4, 15),
    "doubao-seedance-2-0-fast-260128": (4, 15),
    "doubao-seedance-1-5-pro-251215": (4, 12),
    "doubao-seedance-1-0-pro-250528": (2, 12),
    "doubao-seedance-1-0-pro-fast-251015": (2, 12),
}

AUDIO_CAPABLE = {"doubao-seedance-1-5-pro-251215", "doubao-seedance-2-0-260128", "doubao-seedance-2-0-fast-260128"}

RESOLUTION_1080P_UNSUPPORTED = {"doubao-seedance-2-0-fast-260128"}


class SeedVolcengineVideoError(RuntimeError):
    pass


def _validate_common(model: str, resolution: str, duration: int) -> None:
    if model not in MODELS:
        raise ValueError(f"Unsupported Seedance model: {model}")
    if resolution not in RESOLUTIONS:
        raise ValueError(f"Unsupported resolution: {resolution}")
    if resolution == "1080p" and model in RESOLUTION_1080P_UNSUPPORTED:
        raise ValueError(f"{model} does not support 1080p resolution")
    lo, hi = DURATION_RANGE[model]
    if duration != -1 and not (lo <= duration <= hi):
        raise ValueError(
            f"Duration for {model} must be between {lo} and {hi} seconds, or -1 for auto"
        )


def _base_payload(
    *,
    model: str,
    resolution: str,
    ratio: str,
    duration: int,
    seed: int,
    watermark: bool,
    generate_audio: bool,
) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "model": model,
        "resolution": resolution,
        "ratio": ratio,
        "duration": duration,
        "watermark": watermark,
    }
    if seed >= 0:
        payload["seed"] = seed
    if model in AUDIO_CAPABLE:
        payload["generate_audio"] = generate_audio
    return payload


def build_t2v_payload(
    *,
    model: str,
    prompt: str,
    resolution: str,
    ratio: str,
    duration: int,
    seed: int,
    watermark: bool,
    generate_audio: bool,
) -> dict[str, Any]:
    _validate_common(model, resolution, duration)
    if not prompt.strip():
        raise ValueError("Prompt is required")
    payload = _base_payload(
        model=model,
        resolution=resolution,
        ratio=ratio,
        duration=duration,
        seed=seed,
        watermark=watermark,
        generate_audio=generate_audio,
    )
    payload["content"] = [{"type": "text", "text": prompt.strip()}]
    return payload


def build_i2v_payload(
    *,
    model: str,
    prompt: str,
    resolution: str,
    ratio: str,
    duration: int,
    seed: int,
    watermark: bool,
    generate_audio: bool,
    images: list[str],
    mode: str,
) -> dict[str, Any]:
    _validate_common(model, resolution, duration)
    if not images:
        raise ValueError("At least one input image is required for I2V")
    if mode == "first_last_frame":
        if len(images) < 2:
            raise ValueError("First-last frame mode requires exactly 2 images")
    elif mode == "first_frame":
        if len(images) != 1:
            raise ValueError("First frame mode requires exactly 1 image")
    else:
        raise ValueError(f"Unsupported I2V mode: {mode}")

    payload = _base_payload(
        model=model,
        resolution=resolution,
        ratio=ratio,
        duration=duration,
        seed=seed,
        watermark=watermark,
        generate_audio=generate_audio,
    )

    content: list[dict[str, Any]] = []
    if prompt.strip():
        content.append({"type": "text", "text": prompt.strip()})

    if mode == "first_frame":
        content.append({
            "type": "image_url",
            "image_url": {"url": images[0]},
            "role": "first_frame",
        })
    elif mode == "first_last_frame":
        content.append({
            "type": "image_url",
            "image_url": {"url": images[0]},
            "role": "first_frame",
        })
        content.append({
            "type": "image_url",
            "image_url": {"url": images[1]},
            "role": "last_frame",
        })

    payload["content"] = content
    return payload


def submit_video(
    api_key: str,
    payload: dict[str, Any],
    post: Callable[..., Any] = requests.post,
) -> MediaJob:
    if not api_key.strip():
        raise ValueError("Seed Volcengine API key (ARK_API_KEY) is required")
    response = post(
        url=CREATE_URL,
        headers={
            "Authorization": f"Bearer {api_key.strip()}",
            "Content-Type": "application/json",
        },
        json=payload,
        timeout=60,
    )
    try:
        raw = response.json()
    except ValueError:
        raw = {}
    if not response.ok:
        error_msg = raw.get("error", {}).get("message", "") if isinstance(raw.get("error"), dict) else ""
        raise SeedVolcengineVideoError(
            f"Seed Volcengine video submit failed ({response.status_code}): {error_msg or response.text}"
        )

    if isinstance(raw.get("error"), dict) and raw["error"].get("message"):
        raise SeedVolcengineVideoError(raw["error"]["message"])

    task_id = raw.get("id")
    if not task_id:
        raise SeedVolcengineVideoError(
            "Seed Volcengine video submission did not return a task id"
        )
    return MediaJob("Seed Volcengine", "video.resolve", str(task_id))


def query_video(
    api_key: str,
    job: MediaJob,
    get: Callable[..., Any] = requests.get,
) -> dict[str, Any]:
    if not api_key.strip():
        raise ValueError("Seed Volcengine API key (ARK_API_KEY) is required")
    response = get(
        url=f"{QUERY_BASE}/{job.task_id}",
        headers={"Authorization": f"Bearer {api_key.strip()}"},
        timeout=30,
    )
    response.raise_for_status()
    try:
        return response.json()
    except ValueError as exc:
        raise SeedVolcengineVideoError(
            "Seed Volcengine returned invalid JSON from query"
        ) from exc


def video_state(raw: dict[str, Any]) -> str:
    status = str(raw.get("status", "")).lower()
    if status == "succeeded":
        return "completed"
    if status in ("failed", "expired", "cancelled"):
        return "failed"
    return "pending"


def final_url(api_key: str, job: MediaJob, raw: dict[str, Any]) -> str:
    content = raw.get("content")
    if isinstance(content, dict):
        video_url = content.get("video_url")
        if isinstance(video_url, str) and video_url.startswith(("http://", "https://")):
            return video_url
    raise SeedVolcengineVideoError(
        "Seed Volcengine completed video response did not contain a video URL"
    )
