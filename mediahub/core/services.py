import tempfile
import time
from pathlib import Path

import requests

from .contracts import ImageResult, MediaJob, MediaRequest, VideoResult
from .registry import registry


def generate_image(api_key: str, request: MediaRequest) -> ImageResult:
    return registry.call(
        request.provider, request.operation, api_key=api_key, payload=request.payload
    )


def submit_video(api_key: str, request: MediaRequest) -> MediaJob:
    return registry.call(
        request.provider, request.operation, api_key=api_key, payload=request.payload
    )


def resolve_video(
    api_key: str,
    job: MediaJob,
    poll_interval: float = 5.0,
    max_wait: float = 600.0,
) -> VideoResult:
    deadline = time.monotonic() + max_wait
    raw = {}
    while time.monotonic() < deadline:
        raw = registry.call(job.provider, "video.query", api_key=api_key, job=job)
        state = registry.call(job.provider, "video.state", raw=raw)
        if state == "completed":
            break
        if state == "failed":
            raise RuntimeError(f"{job.provider} video task {job.task_id} failed: {raw}")
        time.sleep(poll_interval)
    else:
        raise RuntimeError(
            f"{job.provider} video task {job.task_id} timed out after {max_wait}s"
        )

    url = registry.call(
        job.provider, "video.final_url", api_key=api_key, job=job, raw=raw
    )
    output_dir = Path(tempfile.mkdtemp(prefix="mediahub_video_"))
    output_path = output_dir / f"{job.provider.lower().replace(' ', '_')}_{job.task_id}.mp4"
    response = requests.get(url=url, timeout=300, stream=True)
    response.raise_for_status()
    content_type = response.headers.get("Content-Type", "").split(";", 1)[0].lower()
    if content_type and not (
        content_type.startswith("video/") or content_type == "application/octet-stream"
    ):
        raise ValueError(f"Downloaded response is not a video: {content_type}")
    with output_path.open("wb") as file:
        for chunk in response.iter_content(chunk_size=8192):
            file.write(chunk)
    return VideoResult(output_path, url, raw)
