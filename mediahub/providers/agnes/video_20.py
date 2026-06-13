from typing import Any, Callable

import requests

from ...core.contracts import MediaJob
from .image_21 import AgnesAPIError


URL = "https://apihub.agnes-ai.com/v1/videos"
QUERY_URL = "https://apihub.agnes-ai.com/agnesapi"
MODEL = "agnes-video-v2.0"


def build_video_payload(
    prompt: str,
    width: int,
    height: int,
    num_frames: int,
    frame_rate: float,
    num_inference_steps: int,
    use_seed: bool,
    seed: int,
    negative_prompt: str,
    images: list[str],
    mode: str,
) -> dict[str, Any]:
    prompt = prompt.strip()
    if not prompt:
        raise ValueError("Prompt is required")
    if num_frames > 441 or num_frames < 1 or (num_frames - 1) % 8:
        raise ValueError("num_frames must be <= 441 and follow the 8n + 1 rule")
    if not 1 <= frame_rate <= 60:
        raise ValueError("frame_rate must be between 1 and 60")
    payload = {
        "model": MODEL,
        "prompt": prompt,
        "width": width,
        "height": height,
        "num_frames": num_frames,
        "frame_rate": frame_rate,
        "num_inference_steps": num_inference_steps,
    }
    if negative_prompt.strip():
        payload["negative_prompt"] = negative_prompt.strip()
    if use_seed:
        payload["seed"] = seed
    if mode == "i2v":
        if len(images) != 1:
            raise ValueError("Agnes I2V requires exactly one image")
        payload["image"] = images[0]
    elif mode in ("multi_image", "keyframes"):
        if not images:
            raise ValueError(f"Agnes {mode} requires input images")
        payload["extra_body"] = {"image": images}
        if mode == "keyframes":
            payload["extra_body"]["mode"] = "keyframes"
    elif mode != "t2v":
        raise ValueError(f"Unsupported Agnes video mode: {mode}")
    return payload


def submit_video(
    api_key: str,
    payload: dict[str, Any],
    post: Callable[..., Any] = requests.post,
) -> MediaJob:
    if not api_key.strip():
        raise ValueError("Agnes API key is required")
    response = post(
        url=URL,
        headers={
            "Authorization": f"Bearer {api_key.strip()}",
            "Content-Type": "application/json",
        },
        json=payload,
        timeout=60,
    )
    response.raise_for_status()
    raw = response.json()
    task_id = raw.get("task_id") or raw.get("id")
    video_id = raw.get("video_id")
    if not task_id or not video_id:
        raise AgnesAPIError("Agnes video submission did not return task_id and video_id")
    return MediaJob("Agnes", "video.resolve", str(task_id), {"video_id": str(video_id)})


def query_video(
    api_key: str,
    job: MediaJob,
    get: Callable[..., Any] = requests.get,
) -> dict[str, Any]:
    response = get(
        url=QUERY_URL,
        params={"video_id": job.metadata["video_id"]},
        headers={"Authorization": f"Bearer {api_key.strip()}"},
        timeout=30,
    )
    response.raise_for_status()
    return response.json()


def video_state(raw: dict[str, Any]) -> str:
    status = str(raw.get("status", "")).lower()
    if status == "completed":
        return "completed"
    if status == "failed":
        return "failed"
    return "pending"


def final_url(api_key: str, job: MediaJob, raw: dict[str, Any]) -> str:
    for key in ("video_url", "remixed_from_video_id", "url"):
        value = raw.get(key)
        if isinstance(value, str) and value.startswith(("http://", "https://")):
            return value
    raise AgnesAPIError("Agnes completed video response did not contain a final URL")
