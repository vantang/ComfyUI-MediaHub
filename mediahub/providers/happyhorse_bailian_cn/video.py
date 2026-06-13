"""HappyHorse Bailian CN (DashScope) video generation adapter.

Async API: POST /services/aigc/video-generation/video-synthesis
Query:      GET /tasks/{task_id}
Auth:       DASHSCOPE_API_KEY (Bearer token)
Header:     X-DashScope-Async: enable
"""

from __future__ import annotations

from typing import Any, Callable

import requests

from ...core.contracts import MediaJob

CREATE_URL = "https://dashscope.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis"
QUERY_BASE = "https://dashscope.aliyuncs.com/api/v1/tasks"

MODELS = [
    "happyhorse-1.0-t2v",
    "happyhorse-1.0-i2v",
    "happyhorse-1.0-r2v",
    "happyhorse-1.0-video-edit",
]

RESOLUTIONS = ["720P", "1080P"]

RATIOS_9 = ["16:9", "9:16", "1:1", "4:3", "3:4", "4:5", "5:4", "9:21", "21:9"]

DURATION_RANGE: dict[str, tuple[int, int]] = {
    "happyhorse-1.0-t2v": (3, 15),
    "happyhorse-1.0-i2v": (3, 15),
    "happyhorse-1.0-r2v": (3, 15),
    "happyhorse-1.0-video-edit": (0, 15),
}

RATIO_CAPABLE = {"happyhorse-1.0-t2v", "happyhorse-1.0-r2v", "happyhorse-1.0-video-edit"}
AUDIO_SETTING_CAPABLE = {"happyhorse-1.0-video-edit"}


class HappyHorseVideoError(RuntimeError):
    pass


def _validate(model: str, resolution: str, duration: int) -> None:
    if model not in MODELS:
        raise ValueError(f"Unsupported HappyHorse video model: {model}")
    if resolution not in RESOLUTIONS:
        raise ValueError(f"Unsupported resolution: {resolution}")
    lo, hi = DURATION_RANGE[model]
    if duration != 0 and not (lo <= duration <= hi):
        raise ValueError(
            f"Duration for {model} must be between {lo} and {hi} seconds, or 0 for default"
        )


def _base_params(
    *,
    model: str,
    resolution: str,
    ratio: str | None,
    duration: int,
    watermark: bool,
    seed: int,
    audio_setting: str | None,
) -> dict[str, Any]:
    params: dict[str, Any] = {
        "resolution": resolution,
        "watermark": watermark,
    }
    if duration != 0:
        params["duration"] = duration
    if ratio and model in RATIO_CAPABLE:
        params["ratio"] = ratio
    if seed >= 0:
        params["seed"] = seed
    if audio_setting and model in AUDIO_SETTING_CAPABLE:
        params["audio_setting"] = audio_setting
    return params


def build_t2v_payload(
    *,
    model: str = "happyhorse-1.0-t2v",
    prompt: str,
    resolution: str = "720P",
    ratio: str = "16:9",
    duration: int = 5,
    watermark: bool = True,
    seed: int = -1,
) -> dict[str, Any]:
    _validate(model, resolution, duration)
    if not prompt.strip():
        raise ValueError("Prompt is required")
    inp: dict[str, Any] = {"prompt": prompt.strip()}
    params = _base_params(
        model=model, resolution=resolution, ratio=ratio, duration=duration,
        watermark=watermark, seed=seed, audio_setting=None,
    )
    return {"model": model, "input": inp, "parameters": params}


def build_i2v_payload(
    *,
    model: str = "happyhorse-1.0-i2v",
    prompt: str = "",
    resolution: str = "720P",
    duration: int = 5,
    watermark: bool = True,
    seed: int = -1,
    images: list[str] | None = None,
) -> dict[str, Any]:
    _validate(model, resolution, duration)
    inp: dict[str, Any] = {}
    if prompt.strip():
        inp["prompt"] = prompt.strip()
    if images:
        inp["media"] = [{"type": "first_frame", "url": images[0]}]
    params = _base_params(
        model=model, resolution=resolution, ratio=None, duration=duration,
        watermark=watermark, seed=seed, audio_setting=None,
    )
    return {"model": model, "input": inp, "parameters": params}


def build_r2v_payload(
    *,
    model: str = "happyhorse-1.0-r2v",
    prompt: str,
    resolution: str = "720P",
    ratio: str = "16:9",
    duration: int = 5,
    watermark: bool = True,
    seed: int = -1,
    media_items: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    _validate(model, resolution, duration)
    if not prompt.strip():
        raise ValueError("Prompt is required")
    inp: dict[str, Any] = {"prompt": prompt.strip()}
    if media_items:
        inp["media"] = media_items
    params = _base_params(
        model=model, resolution=resolution, ratio=ratio, duration=duration,
        watermark=watermark, seed=seed, audio_setting=None,
    )
    return {"model": model, "input": inp, "parameters": params}


def build_edit_payload(
    *,
    model: str = "happyhorse-1.0-video-edit",
    prompt: str,
    resolution: str = "720P",
    duration: int = 0,
    watermark: bool = True,
    seed: int = -1,
    audio_setting: str = "auto",
    media_items: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    _validate(model, resolution, duration)
    if not prompt.strip():
        raise ValueError("Prompt is required")
    inp: dict[str, Any] = {"prompt": prompt.strip()}
    if media_items:
        inp["media"] = media_items
    params = _base_params(
        model=model, resolution=resolution, ratio=None, duration=duration,
        watermark=watermark, seed=seed, audio_setting=audio_setting,
    )
    return {"model": model, "input": inp, "parameters": params}


def submit_video(
    api_key: str,
    payload: dict[str, Any],
    post: Callable[..., Any] = requests.post,
) -> MediaJob:
    if not api_key.strip():
        raise ValueError("HappyHorse Bailian CN API key (DASHSCOPE_API_KEY) is required")
    response = post(
        url=CREATE_URL,
        headers={
            "Authorization": f"Bearer {api_key.strip()}",
            "Content-Type": "application/json",
            "X-DashScope-Async": "enable",
        },
        json=payload,
        timeout=60,
    )
    try:
        raw = response.json()
    except ValueError:
        raw = {}
    if not response.ok:
        error_msg = raw.get("message", "") if isinstance(raw.get("message"), str) else ""
        raise HappyHorseVideoError(
            f"HappyHorse Bailian CN video submit failed ({response.status_code}): {error_msg or response.text}"
        )
    if raw.get("code"):
        raise HappyHorseVideoError(f"HappyHorse error: {raw['code']} - {raw.get('message', '')}")

    output = raw.get("output", {})
    task_id = output.get("task_id")
    if not task_id:
        raise HappyHorseVideoError("HappyHorse video submission did not return a task_id")
    return MediaJob("HappyHorse Bailian CN", "video.resolve", str(task_id))


def query_video(
    api_key: str,
    job: MediaJob,
    get: Callable[..., Any] = requests.get,
) -> dict[str, Any]:
    if not api_key.strip():
        raise ValueError("HappyHorse Bailian CN API key (DASHSCOPE_API_KEY) is required")
    response = get(
        url=f"{QUERY_BASE}/{job.task_id}",
        headers={"Authorization": f"Bearer {api_key.strip()}"},
        timeout=30,
    )
    response.raise_for_status()
    try:
        return response.json()
    except ValueError as exc:
        raise HappyHorseVideoError("HappyHorse returned invalid JSON from query") from exc


def video_state(raw: dict[str, Any]) -> str:
    output = raw.get("output", {})
    status = str(output.get("task_status", "")).upper()
    if status == "SUCCEEDED":
        return "completed"
    if status in ("FAILED", "CANCELED", "UNKNOWN"):
        return "failed"
    return "pending"


def final_url(api_key: str, job: MediaJob, raw: dict[str, Any]) -> str:
    output = raw.get("output", {})
    video_url = output.get("video_url")
    if isinstance(video_url, str) and video_url.startswith(("http://", "https://")):
        return video_url
    raise HappyHorseVideoError(
        "HappyHorse completed video response did not contain a video_url"
    )
