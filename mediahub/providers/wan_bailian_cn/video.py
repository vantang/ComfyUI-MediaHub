"""Wan Bailian CN (DashScope) video generation adapter.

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
    "wan2.7-t2v",
    "wan2.7-i2v-2026-04-25",
    "wan2.7-r2v",
    "wan2.7-videoedit",
]

RESOLUTIONS = ["720P", "1080P"]

RATIOS_5 = ["16:9", "9:16", "1:1", "4:3", "3:4"]

DURATION_RANGE: dict[str, tuple[int, int]] = {
    "wan2.7-t2v": (2, 15),
    "wan2.7-i2v-2026-04-25": (2, 15),
    "wan2.7-r2v": (2, 15),
    "wan2.7-videoedit": (0, 10),
}

PROMPT_EXTEND_CAPABLE = {"wan2.7-t2v", "wan2.7-r2v", "wan2.7-videoedit"}
NEGATIVE_PROMPT_CAPABLE = {"wan2.7-t2v", "wan2.7-r2v", "wan2.7-videoedit"}
AUDIO_URL_CAPABLE = {"wan2.7-t2v"}
RATIO_CAPABLE = {"wan2.7-t2v", "wan2.7-r2v", "wan2.7-videoedit"}
AUDIO_SETTING_CAPABLE = {"wan2.7-videoedit"}


class WanBailianVideoError(RuntimeError):
    pass


def _validate(model: str, resolution: str, duration: int) -> None:
    if model not in MODELS:
        raise ValueError(f"Unsupported Wan video model: {model}")
    if resolution not in RESOLUTIONS:
        raise ValueError(f"Unsupported resolution: {resolution}")
    lo, hi = DURATION_RANGE[model]
    if duration != 0 and duration != -1 and not (lo <= duration <= hi):
        raise ValueError(
            f"Duration for {model} must be between {lo} and {hi} seconds, 0 for default, or -1 for auto"
        )


def _base_params(
    *,
    model: str,
    resolution: str,
    ratio: str | None,
    duration: int,
    watermark: bool,
    seed: int,
    prompt_extend: bool | None,
    negative_prompt: str | None,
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
    if prompt_extend is not None and model in PROMPT_EXTEND_CAPABLE:
        params["prompt_extend"] = prompt_extend
    if audio_setting and model in AUDIO_SETTING_CAPABLE:
        params["audio_setting"] = audio_setting
    return params


def _wrap_submit(payload: dict[str, Any]) -> dict[str, Any]:
    return payload


def build_t2v_payload(
    *,
    model: str = "wan2.7-t2v",
    prompt: str,
    resolution: str = "720P",
    ratio: str = "16:9",
    duration: int = 5,
    watermark: bool = False,
    seed: int = -1,
    prompt_extend: bool = True,
    negative_prompt: str = "",
    audio_url: str = "",
) -> dict[str, Any]:
    _validate(model, resolution, duration)
    if not prompt.strip():
        raise ValueError("Prompt is required")
    inp: dict[str, Any] = {"prompt": prompt.strip()}
    if negative_prompt.strip() and model in NEGATIVE_PROMPT_CAPABLE:
        inp["negative_prompt"] = negative_prompt.strip()
    if audio_url.strip() and model in AUDIO_URL_CAPABLE:
        inp["audio_url"] = audio_url.strip()
    params = _base_params(
        model=model, resolution=resolution, ratio=ratio, duration=duration,
        watermark=watermark, seed=seed, prompt_extend=prompt_extend,
        negative_prompt=None, audio_setting=None,
    )
    return {"model": model, "input": inp, "parameters": params}


def _build_media_entry(
    media_type: str,
    url: str,
    reference_voice: str = "",
) -> dict[str, Any]:
    entry: dict[str, Any] = {"type": media_type, "url": url}
    if reference_voice.strip():
        entry["reference_voice"] = reference_voice.strip()
    return entry


def build_i2v_payload(
    *,
    model: str = "wan2.7-i2v-2026-04-25",
    prompt: str = "",
    resolution: str = "720P",
    duration: int = 5,
    watermark: bool = False,
    seed: int = -1,
    prompt_extend: bool = True,
    images: list[str] | None = None,
    audio_url: str = "",
    mode: str = "first_frame",
) -> dict[str, Any]:
    _validate(model, resolution, duration)
    inp: dict[str, Any] = {}
    if prompt.strip():
        inp["prompt"] = prompt.strip()
    media: list[dict[str, Any]] = []
    if images:
        if mode == "first_frame":
            media.append(_build_media_entry("first_frame", images[0]))
        elif mode == "first_last_frame":
            if len(images) < 2:
                raise ValueError("First-last frame mode requires 2 images")
            media.append(_build_media_entry("first_frame", images[0]))
            media.append(_build_media_entry("last_frame", images[1]))
        else:
            raise ValueError(f"Unsupported I2V mode: {mode}")
    if audio_url.strip():
        media.append(_build_media_entry("driving_audio", audio_url.strip()))
    if media:
        inp["media"] = media
    params = _base_params(
        model=model, resolution=resolution, ratio=None, duration=duration,
        watermark=watermark, seed=seed, prompt_extend=prompt_extend,
        negative_prompt=None, audio_setting=None,
    )
    return {"model": model, "input": inp, "parameters": params}


def build_r2v_payload(
    *,
    model: str = "wan2.7-r2v",
    prompt: str,
    resolution: str = "720P",
    ratio: str = "16:9",
    duration: int = 5,
    watermark: bool = False,
    seed: int = -1,
    prompt_extend: bool = True,
    negative_prompt: str = "",
    media_items: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    _validate(model, resolution, duration)
    if not prompt.strip():
        raise ValueError("Prompt is required")
    inp: dict[str, Any] = {"prompt": prompt.strip()}
    if negative_prompt.strip():
        inp["negative_prompt"] = negative_prompt.strip()
    if media_items:
        inp["media"] = media_items
    params = _base_params(
        model=model, resolution=resolution, ratio=ratio, duration=duration,
        watermark=watermark, seed=seed, prompt_extend=prompt_extend,
        negative_prompt=None, audio_setting=None,
    )
    return {"model": model, "input": inp, "parameters": params}


def build_edit_payload(
    *,
    model: str = "wan2.7-videoedit",
    prompt: str = "",
    resolution: str = "720P",
    ratio: str = "",
    duration: int = 0,
    watermark: bool = False,
    seed: int = -1,
    prompt_extend: bool = True,
    negative_prompt: str = "",
    audio_setting: str = "auto",
    media_items: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    _validate(model, resolution, duration)
    inp: dict[str, Any] = {}
    if prompt.strip():
        inp["prompt"] = prompt.strip()
    if negative_prompt.strip():
        inp["negative_prompt"] = negative_prompt.strip()
    if media_items:
        inp["media"] = media_items
    params = _base_params(
        model=model, resolution=resolution, ratio=ratio or None, duration=duration,
        watermark=watermark, seed=seed, prompt_extend=prompt_extend,
        negative_prompt=None, audio_setting=audio_setting,
    )
    return {"model": model, "input": inp, "parameters": params}


def submit_video(
    api_key: str,
    payload: dict[str, Any],
    post: Callable[..., Any] = requests.post,
) -> MediaJob:
    if not api_key.strip():
        raise ValueError("Wan Bailian CN API key (DASHSCOPE_API_KEY) is required")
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
        raise WanBailianVideoError(
            f"Wan Bailian CN video submit failed ({response.status_code}): {error_msg or response.text}"
        )
    if raw.get("code"):
        raise WanBailianVideoError(f"Wan Bailian CN error: {raw['code']} - {raw.get('message', '')}")

    output = raw.get("output", {})
    task_id = output.get("task_id")
    if not task_id:
        raise WanBailianVideoError("Wan Bailian CN video submission did not return a task_id")
    return MediaJob("Wan Bailian CN", "video.resolve", str(task_id))


def query_video(
    api_key: str,
    job: MediaJob,
    get: Callable[..., Any] = requests.get,
) -> dict[str, Any]:
    if not api_key.strip():
        raise ValueError("Wan Bailian CN API key (DASHSCOPE_API_KEY) is required")
    response = get(
        url=f"{QUERY_BASE}/{job.task_id}",
        headers={"Authorization": f"Bearer {api_key.strip()}"},
        timeout=30,
    )
    response.raise_for_status()
    try:
        return response.json()
    except ValueError as exc:
        raise WanBailianVideoError("Wan Bailian CN returned invalid JSON from query") from exc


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
    raise WanBailianVideoError(
        "Wan Bailian CN completed video response did not contain a video_url"
    )
