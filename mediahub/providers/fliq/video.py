import re

from ...core.contracts import MediaJob
from .common import FliqError, request, urls, valid_url, validate_choices


SEEDANCE_PATH = "/api/v3/contents/generations/tasks"
VIDEO_PATH = "/v1/videos"
SEED25 = "dreamina-seedance-2-5-260628"
DRAFT = SEED25 + " (Draft)"
FLASH = "dreamina-seedance-2-5-flash-261115"
SEED20 = "dreamina-seedance-2-0-260128"
FAST = "dreamina-seedance-2-0-fast-260128"
MINI = "dreamina-seedance-2-0-mini-260615"
SEEDANCE = (SEED25, DRAFT, FLASH, SEED20, FAST, MINI)
WAN = ("happywan", "happywan-prime")
OMNI = "gemini-omni-1.2-flash"
KLING = ("kling-4.0", "kling-4.0-flash")
VEO = ("veo-3.1-generate-001", "veo-3.1-fast-generate-001", "veo-3.1-lite-generate-001")
RATIOS = ["16:9", "9:16", "1:1", "4:3", "3:4", "21:9"]


def options(kind):
    models = {}
    for model in SEEDANCE + WAN + (OMNI,) + KLING + VEO:
        if kind != "t2v" and model == VEO[2]:
            continue
        ratios = RATIOS
        if model in SEEDANCE:
            sizes = ["720p", "480p"]
            if model in (SEED25, SEED20):
                sizes += ["1080p", "4K"]
            if model == DRAFT:
                sizes = ["480p"]
            seconds = list(range(4, 31 if model in (SEED25, DRAFT, FLASH) else 16))
            if model != FLASH:
                seconds.append(-1)
        elif model in WAN:
            sizes = ["1080p", "720p", "480p"]
            seconds = [*range(2, 46), -1]
            ratios = RATIOS + ["adaptive"]
        elif model == OMNI:
            sizes = ["720p", "360p", "1080p", "4k"]
            seconds = list(range(3, 16))
            ratios = RATIOS[:2]
        elif model in KLING:
            sizes = ["1080p", "720p", "4K"] if model == KLING[0] else ["720p"]
            seconds = list(range(3, 31 if model == KLING[0] else 21))
        else:
            sizes = ["720p", "1080p", "4K"] if model == VEO[0] else ["720p", "1080p"]
            seconds = [8, 4, 6]
            ratios = RATIOS[:2]
        if kind == "i2v" and model in SEEDANCE + WAN + KLING:
            ratios = ["adaptive"]
        fields = {"resolution": sizes, "ratio": ratios, "duration": seconds}
        if kind == "i2v":
            fields["mode"] = ["first_frame"]
            if model != KLING[1]:
                fields["mode"].append("first_last_frame")
        if kind == "r2v" and model in WAN:
            fields["task"] = ["reference", "auto", "edit", "extend"]
        if model == KLING[0]:
            fields["dynamic_range"] = ["sdr", "hdr"]
        if model in VEO:
            fields["person_generation"] = ["allow_adult", "dont_allow"]
        models[model] = fields
    return models


def _payload(kind, *, model, prompt, resolution, ratio, duration, generate_audio=True,
             mode=None, task="reference", dynamic_range="sdr", person_generation="allow_adult",
             negative_prompt="", callback_url=""):
    choices = options(kind).get(model)
    if not choices or not prompt.strip():
        raise ValueError("Select a supported Fliq video model and provide a prompt")
    validate_choices(choices, resolution=resolution, ratio=ratio, duration=duration, mode=mode,
                     task=task, dynamic_range=dynamic_range, person_generation=person_generation)
    if type(duration) is not int:
        raise ValueError("Fliq duration must be an integer")
    if model in SEEDANCE:
        payload = {
            "model": SEED25 if model == DRAFT else model,
            "content": [{"type": "text", "text": prompt.strip()}],
            "ratio": ratio, "duration": duration, "resolution": resolution,
            "generate_audio": generate_audio,
        }
        if model == DRAFT:
            payload["draft"] = True
        if callback_url.strip():
            if not valid_url(callback_url.strip()):
                raise ValueError("Invalid Fliq callback URL")
            payload["callback_url"] = callback_url.strip()
        return payload
    if model in WAN + KLING and len(prompt) > (25000 if model in WAN else 26000):
        raise ValueError(f"Prompt too long for {model}")
    payload = dict(model=model, prompt=prompt.strip(), resolution=resolution,
                   aspect_ratio=ratio, seconds=duration)
    if model in WAN + VEO:
        payload["audio"] = generate_audio
    if model == KLING[0]:
        payload["dynamic_range"] = dynamic_range
    if model in VEO:
        payload["person_generation"] = person_generation
        if negative_prompt.strip():
            payload["negative_prompt"] = negative_prompt.strip()
    return payload


def build_t2v(**kwargs):
    return _payload("t2v", **kwargs)


def _media(kind, url, role):
    name = f"{kind}_url"
    return {"type": name, name: {"url": url}, "role": role}


def build_i2v(*, mode, first, last, **kwargs):
    payload = _payload("i2v", mode=mode, **kwargs)
    if len(first) != 1 or len(last) != int(mode == "first_last_frame"):
        raise ValueError("Connect exactly one image for each selected Fliq frame")
    if payload["model"] in SEEDANCE:
        payload["content"].append(_media("image", first[0], "first_frame"))
        if last:
            payload["content"].append(_media("image", last[0], "last_frame"))
    else:
        payload["input_reference"] = first[0]
        if last:
            payload["last_frame"] = last[0]
    return payload


def _limits(model):
    if model in (SEED25, DRAFT):
        return 30, 10, 10
    if model == FLASH:
        return 10, 5, 5
    if model in SEEDANCE:
        return 9, 3, 3
    if model in WAN:
        return 50, 10, 10
    if model in KLING:
        return 10, 5, 0
    return (6 if model == OMNI else 3), 0, 0


def build_r2v(*, model, images, video_urls="", audio_urls="", task="reference", **kwargs):
    payload = _payload("r2v", model=model, task=task, **kwargs)
    videos, audios = urls(video_urls), urls(audio_urls)
    if not (images or videos or audios):
        raise ValueError("Provide at least one Fliq reference")
    if model in (SEED20, FAST, MINI):
        if not (images or videos) or len(images) + len(videos) + len(audios) > 12:
            raise ValueError("Seedance 2.0 requires an image or video and up to 12 references")
    if model in WAN:
        if task in ("edit", "extend") and (not videos or payload["aspect_ratio"] != "adaptive"):
            raise ValueError("HappyWan edit and extend require a video and adaptive ratio")
        if task == "edit" and payload["seconds"] != -1:
            raise ValueError("HappyWan edit requires duration -1")
        payload["omni_reference_task_type"] = task
    for kind, refs, limit in zip(("image", "video", "audio"), (images, videos, audios), _limits(model)):
        if len(refs) > limit:
            raise ValueError(f"{model} accepts up to {limit} {kind} references")
        if model in SEEDANCE:
            payload["content"].extend(_media(kind, url, f"reference_{kind}") for url in refs)
        elif refs:
            payload[f"reference_{kind}s"] = refs
    return payload


def _path(model):
    if model not in options("t2v"):
        raise ValueError("Unsupported Fliq video model")
    return SEEDANCE_PATH if model in SEEDANCE else VIDEO_PATH


def _task_id(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-zA-Z0-9_-]+", value):
        raise FliqError("Fliq video task ID missing or invalid")
    return value


def submit(api_key, payload):
    model = payload["model"]
    raw = request(api_key, _path(model), payload)
    return MediaJob("Fliq", "video.resolve", _task_id(raw.get("id")), {"model": model})


def query(api_key, job):
    path = _path(job.metadata["model"])
    return request(api_key, f"{path}/{_task_id(job.task_id)}")


def state(raw):
    status = raw.get("status")
    if status in ("queued", "running", "in_progress"):
        return "pending"
    if status in ("succeeded", "completed"):
        return "completed"
    if status in ("failed", "expired", "cancelled"):
        return "failed"
    raise FliqError("Missing or unknown Fliq video status")


def final_url(api_key, job, raw):
    if _path(job.metadata["model"]) == SEEDANCE_PATH:
        content = raw.get("content")
        link = content.get("video_url") if isinstance(content, dict) else None
    else:
        link = raw.get("url")
    if not valid_url(link):
        raise FliqError("Fliq completed the video without a valid download URL")
    return link
