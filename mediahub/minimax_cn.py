import time
from pathlib import Path
from typing import Any, Callable

import requests


MINIMAX_CN_IMAGE_GENERATION_URL = "https://api.minimaxi.com/v1/image_generation"
MINIMAX_CN_VIDEO_GENERATION_URL = "https://api.minimaxi.com/v1/video_generation"
MINIMAX_CN_VIDEO_QUERY_URL = "https://api.minimaxi.com/v1/query/video_generation"
MINIMAX_CN_FILE_RETRIEVE_URL = "https://api.minimaxi.com/v1/files/retrieve"
MODELS = ("image-01", "image-01-live")
ASPECT_RATIOS = ("1:1", "16:9", "4:3", "3:2", "2:3", "3:4", "9:16", "21:9")
STYLE_TYPES = ("漫画", "元气", "中世纪", "水彩")
RESPONSE_FORMATS = ("url", "base64")

# --- T2V constants ---
T2V_MODELS = ("MiniMax-Hailuo-2.3", "MiniMax-Hailuo-02", "T2V-01-Director", "T2V-01")
T2V_RESOLUTIONS = ("720P", "768P", "1080P")
# model -> supported resolutions (first is default)
T2V_MODEL_RESOLUTIONS: dict[str, tuple[str, ...]] = {
    "MiniMax-Hailuo-2.3": ("768P", "1080P"),
    "MiniMax-Hailuo-02": ("768P", "1080P"),
    "T2V-01-Director": ("720P",),
    "T2V-01": ("720P",),
}
# (model, resolution) -> supported durations
T2V_DURATION_MAP: dict[tuple[str, str], tuple[int, ...]] = {
    ("MiniMax-Hailuo-2.3", "768P"): (6, 10),
    ("MiniMax-Hailuo-2.3", "1080P"): (6,),
    ("MiniMax-Hailuo-02", "768P"): (6, 10),
    ("MiniMax-Hailuo-02", "1080P"): (6,),
    ("T2V-01-Director", "720P"): (6,),
    ("T2V-01", "720P"): (6,),
}
# Models that support camera control instructions in prompt
T2V_CAMERA_CONTROL_MODELS = ("MiniMax-Hailuo-2.3", "MiniMax-Hailuo-02", "T2V-01-Director")
# Models that support fast_pretreatment
T2V_FAST_PRETREATMENT_MODELS = ("MiniMax-Hailuo-2.3", "MiniMax-Hailuo-02")


# --- I2V (Image-to-Video, First-Last-Frame, Subject-reference) ---

I2V_MODES = ("i2v", "fl2v", "s2v")

# I2V mode models
I2V_MODELS = (
    "MiniMax-Hailuo-2.3",
    "MiniMax-Hailuo-2.3-Fast",
    "MiniMax-Hailuo-02",
    "I2V-01-Director",
    "I2V-01-live",
    "I2V-01",
)
I2V_FAST_PRETREATMENT_MODELS = (
    "MiniMax-Hailuo-2.3",
    "MiniMax-Hailuo-2.3-Fast",
    "MiniMax-Hailuo-02",
)
# I2V model -> supported resolutions
I2V_MODEL_RESOLUTIONS: dict[str, tuple[str, ...]] = {
    "MiniMax-Hailuo-2.3": ("768P", "1080P"),
    "MiniMax-Hailuo-2.3-Fast": ("768P", "1080P"),
    "MiniMax-Hailuo-02": ("512P", "768P", "1080P"),
    "I2V-01-Director": ("720P",),
    "I2V-01-live": ("720P",),
    "I2V-01": ("720P",),
}
# (I2V model, resolution) -> supported durations
I2V_DURATION_MAP: dict[tuple[str, str], tuple[int, ...]] = {
    ("MiniMax-Hailuo-2.3", "768P"): (6, 10),
    ("MiniMax-Hailuo-2.3", "1080P"): (6,),
    ("MiniMax-Hailuo-2.3", "512P"): (),
    ("MiniMax-Hailuo-2.3-Fast", "768P"): (6, 10),
    ("MiniMax-Hailuo-2.3-Fast", "1080P"): (6,),
    ("MiniMax-Hailuo-2.3-Fast", "512P"): (),
    ("MiniMax-Hailuo-02", "512P"): (6, 10),
    ("MiniMax-Hailuo-02", "768P"): (6, 10),
    ("MiniMax-Hailuo-02", "1080P"): (6,),
    ("I2V-01-Director", "720P"): (6,),
    ("I2V-01-live", "720P"): (6,),
    ("I2V-01", "720P"): (6,),
}

# FL2V mode - only MiniMax-Hailuo-02
FL2V_MODEL = "MiniMax-Hailuo-02"
FL2V_RESOLUTIONS = ("768P", "1080P")
FL2V_DURATION_MAP: dict[str, tuple[int, ...]] = {
    "768P": (6, 10),
    "1080P": (6,),
}

# S2V mode - only S2V-01
S2V_MODEL = "S2V-01"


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


def build_i2i_payload(
    prompt: str,
    subject_reference: list[dict[str, str]],
    model: str,
    aspect_ratio: str,
    use_seed: bool,
    seed: int,
    n: int,
    response_format: str,
    prompt_optimizer: bool,
    aigc_watermark: bool,
    use_style: bool,
    style_type: str,
    style_weight: float,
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
    if not subject_reference:
        raise ValueError("At least one subject reference image is required")
    for idx, ref in enumerate(subject_reference):
        if ref.get("type") != "character":
            raise ValueError(
                f"subject_reference[{idx}].type must be 'character'"
            )
        image_file = ref.get("image_file", "")
        if not image_file or not isinstance(image_file, str):
            raise ValueError(
                f"subject_reference[{idx}].image_file is required"
            )
    if aspect_ratio not in ASPECT_RATIOS:
        raise ValueError(f"Unsupported aspect ratio: {aspect_ratio}")
    if model == "image-01-live" and aspect_ratio == "21:9":
        raise ValueError("21:9 is only supported by image-01")

    payload: dict[str, Any] = {
        "model": model,
        "prompt": prompt,
        "subject_reference": subject_reference,
        "response_format": response_format,
        "n": n,
        "prompt_optimizer": prompt_optimizer,
        "aigc_watermark": aigc_watermark,
        "aspect_ratio": aspect_ratio,
    }
    if use_seed:
        payload["seed"] = seed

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


# I2I uses the same endpoint and response contract as T2I.
generate_minimax_cn_i2i_images = generate_minimax_cn_images


# --- T2V (Text-to-Video) ---


def build_t2v_payload(
    prompt: str,
    model: str,
    duration: int,
    resolution: str,
    prompt_optimizer: bool,
    fast_pretreatment: bool,
    aigc_watermark: bool,
) -> dict[str, Any]:
    """Build and validate a T2V request payload.

    Validates all model/resolution/duration cross-constraints documented by
    MiniMax CN.  Raises ``ValueError`` for invalid combinations.
    """
    prompt = prompt.strip()
    if not prompt:
        raise ValueError("Prompt is required")
    if len(prompt) > 2000:
        raise ValueError("Prompt must not exceed 2000 characters")
    if model not in T2V_MODELS:
        raise ValueError(f"Unsupported T2V model: {model}")

    supported_resolutions = T2V_MODEL_RESOLUTIONS[model]
    if resolution not in supported_resolutions:
        raise ValueError(
            f"Resolution {resolution} is not supported by {model}. "
            f"Supported: {', '.join(supported_resolutions)}"
        )

    supported_durations = T2V_DURATION_MAP[(model, resolution)]
    if duration not in supported_durations:
        raise ValueError(
            f"Duration {duration}s is not supported by {model} at {resolution}. "
            f"Supported: {', '.join(str(d) for d in supported_durations)}"
        )

    if fast_pretreatment and model not in T2V_FAST_PRETREATMENT_MODELS:
        raise ValueError(
            f"fast_pretreatment is only supported by "
            f"{', '.join(T2V_FAST_PRETREATMENT_MODELS)}"
        )

    payload: dict[str, Any] = {
        "model": model,
        "prompt": prompt,
        "duration": duration,
        "resolution": resolution,
        "prompt_optimizer": prompt_optimizer,
        "aigc_watermark": aigc_watermark,
    }

    if fast_pretreatment:
        payload["fast_pretreatment"] = True

    return payload


def submit_t2v_task(
    api_key: str,
    payload: dict[str, Any],
    post: Callable[..., Any] = requests.post,
) -> str:
    """Submit a T2V generation task and return the task_id."""
    if not api_key.strip():
        raise ValueError("MiniMax CN API key is required")

    response = post(
        url=MINIMAX_CN_VIDEO_GENERATION_URL,
        headers={
            "Authorization": f"Bearer {api_key.strip()}",
            "Content-Type": "application/json",
        },
        json=payload,
        timeout=60,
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

    task_id = raw.get("task_id")
    if not task_id:
        raise MiniMaxCNAPIError("MiniMax CN did not return a task_id")

    return str(task_id)


def query_t2v_task(
    api_key: str,
    task_id: str,
    get: Callable[..., Any] = requests.get,
) -> dict[str, Any]:
    """Query the status of a T2V task. Returns the full response dict."""
    response = get(
        url=MINIMAX_CN_VIDEO_QUERY_URL,
        params={"task_id": task_id},
        headers={
            "Authorization": f"Bearer {api_key.strip()}",
        },
        timeout=30,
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

    return raw


def retrieve_video_download_url(
    api_key: str,
    file_id: str,
    get: Callable[..., Any] = requests.get,
) -> str:
    """Retrieve the download URL for a generated video file."""
    response = get(
        url=MINIMAX_CN_FILE_RETRIEVE_URL,
        params={"file_id": file_id},
        headers={
            "Authorization": f"Bearer {api_key.strip()}",
        },
        timeout=30,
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

    file_info = raw.get("file") or {}
    download_url = file_info.get("download_url")
    if not download_url:
        raise MiniMaxCNAPIError(
            "MiniMax CN file retrieval did not return a download_url"
        )

    return str(download_url)


def download_video_to_file(
    url: str,
    output_path: Path,
    get: Callable[..., Any] = requests.get,
) -> Path:
    """Download a video from *url* and write it to *output_path*."""
    response = get(url=url, timeout=300, stream=True)
    response.raise_for_status()

    content_type = (
        response.headers.get("Content-Type", "").split(";", 1)[0].lower()
    )
    if content_type and not (
        content_type.startswith("video/")
        or content_type == "application/octet-stream"
    ):
        raise ValueError(f"Downloaded response is not a video: {content_type}")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "wb") as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)

    return output_path


def generate_minimax_cn_video(
    api_key: str,
    payload: dict[str, Any],
    output_dir: Path | str | None = None,
    poll_interval: float = 5.0,
    max_wait: float = 600.0,
    post: Callable[..., Any] = requests.post,
    get: Callable[..., Any] = requests.get,
) -> tuple[Path, dict[str, Any]]:
    """Submit a T2V task, poll until complete, download and return the video.

    Returns ``(video_path, raw_query_response)``.
    """
    if not api_key.strip():
        raise ValueError("MiniMax CN API key is required")

    task_id = submit_t2v_task(api_key=api_key, payload=payload, post=post)

    # Poll for completion
    deadline = time.monotonic() + max_wait
    last_raw: dict[str, Any] = {}
    while time.monotonic() < deadline:
        last_raw = query_t2v_task(api_key=api_key, task_id=task_id, get=get)
        status = last_raw.get("status", "")
        if status == "Success":
            break
        if status == "Fail":
            raise MiniMaxCNAPIError(
                f"T2V task {task_id} failed: {last_raw}"
            )
        # Preparing, Queueing, Processing — keep polling
        time.sleep(poll_interval)
    else:
        raise MiniMaxCNAPIError(
            f"T2V task {task_id} timed out after {max_wait}s"
        )

    file_id = last_raw.get("file_id")
    if not file_id:
        raise MiniMaxCNAPIError(
            f"T2V task {task_id} succeeded but no file_id was returned"
        )

    download_url = retrieve_video_download_url(
        api_key=api_key, file_id=file_id, get=get
    )

    if output_dir is None:
        output_dir = Path.cwd() / "output" / "mediahub"
    output_dir = Path(output_dir)
    video_path = output_dir / f"t2v_{task_id}.mp4"
    download_video_to_file(url=download_url, output_path=video_path, get=get)

    return video_path, last_raw


# --- I2V (Image-to-Video) ---


def build_i2v_payload(
    mode: str,
    model: str,
    prompt: str,
    first_frame_data_url: str,
    last_frame_data_url: str,
    subject_image_data_urls: list[str],
    resolution: str,
    duration: int,
    prompt_optimizer: bool,
    fast_pretreatment: bool,
    aigc_watermark: bool,
) -> dict[str, Any]:
    """Build and validate an I2V/FL2V/S2V request payload.

    Validates mode, model, resolution, duration, and image constraints.
    Raises ``ValueError`` for invalid combinations.
    """
    if mode not in I2V_MODES:
        raise ValueError(f"Unsupported I2V mode: {mode}")

    prompt = prompt.strip()
    if prompt and len(prompt) > 2000:
        raise ValueError("Prompt must not exceed 2000 characters")

    if mode == "i2v":
        return _build_i2v_mode_payload(
            model=model,
            prompt=prompt,
            first_frame_data_url=first_frame_data_url,
            resolution=resolution,
            duration=duration,
            prompt_optimizer=prompt_optimizer,
            fast_pretreatment=fast_pretreatment,
            aigc_watermark=aigc_watermark,
        )
    elif mode == "fl2v":
        return _build_fl2v_mode_payload(
            prompt=prompt,
            first_frame_data_url=first_frame_data_url,
            last_frame_data_url=last_frame_data_url,
            resolution=resolution,
            duration=duration,
            prompt_optimizer=prompt_optimizer,
            aigc_watermark=aigc_watermark,
        )
    else:
        return _build_s2v_mode_payload(
            prompt=prompt,
            subject_image_data_urls=subject_image_data_urls,
            prompt_optimizer=prompt_optimizer,
            aigc_watermark=aigc_watermark,
        )


def _build_i2v_mode_payload(
    model: str,
    prompt: str,
    first_frame_data_url: str,
    resolution: str,
    duration: int,
    prompt_optimizer: bool,
    fast_pretreatment: bool,
    aigc_watermark: bool,
) -> dict[str, Any]:
    if model not in I2V_MODELS:
        raise ValueError(f"Unsupported I2V model: {model}")
    if not first_frame_data_url:
        raise ValueError("First frame image is required for I2V mode")

    supported_resolutions = I2V_MODEL_RESOLUTIONS[model]
    if resolution not in supported_resolutions:
        raise ValueError(
            f"Resolution {resolution} is not supported by {model} for I2V. "
            f"Supported: {', '.join(supported_resolutions)}"
        )

    supported_durations = I2V_DURATION_MAP.get((model, resolution), ())
    if duration not in supported_durations:
        raise ValueError(
            f"Duration {duration}s is not supported by {model} at {resolution} for I2V. "
            f"Supported: {', '.join(str(d) for d in supported_durations)}"
        )

    if fast_pretreatment and model not in I2V_FAST_PRETREATMENT_MODELS:
        raise ValueError(
            f"fast_pretreatment is only supported by "
            f"{', '.join(I2V_FAST_PRETREATMENT_MODELS)}"
        )

    payload: dict[str, Any] = {
        "model": model,
        "first_frame_image": first_frame_data_url,
        "duration": duration,
        "resolution": resolution,
        "prompt_optimizer": prompt_optimizer,
        "aigc_watermark": aigc_watermark,
    }
    if prompt:
        payload["prompt"] = prompt
    if fast_pretreatment:
        payload["fast_pretreatment"] = True

    return payload


def _build_fl2v_mode_payload(
    prompt: str,
    first_frame_data_url: str,
    last_frame_data_url: str,
    resolution: str,
    duration: int,
    prompt_optimizer: bool,
    aigc_watermark: bool,
) -> dict[str, Any]:
    if not first_frame_data_url:
        raise ValueError("First frame image is required for FL2V mode")
    if not last_frame_data_url:
        raise ValueError("Last frame image is required for FL2V mode")

    if resolution not in FL2V_RESOLUTIONS:
        raise ValueError(
            f"Resolution {resolution} is not supported by FL2V. "
            f"Supported: {', '.join(FL2V_RESOLUTIONS)}"
        )

    supported_durations = FL2V_DURATION_MAP.get(resolution, ())
    if duration not in supported_durations:
        raise ValueError(
            f"Duration {duration}s is not supported by FL2V at {resolution}. "
            f"Supported: {', '.join(str(d) for d in supported_durations)}"
        )

    payload: dict[str, Any] = {
        "model": FL2V_MODEL,
        "first_frame_image": first_frame_data_url,
        "last_frame_image": last_frame_data_url,
        "duration": duration,
        "resolution": resolution,
        "prompt_optimizer": prompt_optimizer,
        "aigc_watermark": aigc_watermark,
    }
    if prompt:
        payload["prompt"] = prompt

    return payload


def _build_s2v_mode_payload(
    prompt: str,
    subject_image_data_urls: list[str],
    prompt_optimizer: bool,
    aigc_watermark: bool,
) -> dict[str, Any]:
    if not prompt:
        raise ValueError("Prompt is required for S2V mode")
    if not subject_image_data_urls:
        raise ValueError("Subject reference image is required for S2V mode")

    subject_reference = [
        {
            "type": "character",
            "image": subject_image_data_urls,
        }
    ]

    payload: dict[str, Any] = {
        "model": S2V_MODEL,
        "prompt": prompt,
        "subject_reference": subject_reference,
        "prompt_optimizer": prompt_optimizer,
        "aigc_watermark": aigc_watermark,
    }

    return payload


def submit_i2v_task(
    api_key: str,
    payload: dict[str, Any],
    post: Callable[..., Any] = requests.post,
) -> str:
    """Submit an I2V/FL2V/S2V generation task and return the task_id."""
    if not api_key.strip():
        raise ValueError("MiniMax CN API key is required")

    response = post(
        url=MINIMAX_CN_VIDEO_GENERATION_URL,
        headers={
            "Authorization": f"Bearer {api_key.strip()}",
            "Content-Type": "application/json",
        },
        json=payload,
        timeout=60,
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

    task_id = raw.get("task_id")
    if not task_id:
        raise MiniMaxCNAPIError("MiniMax CN did not return a task_id")

    return str(task_id)
