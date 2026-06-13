import pytest

from mediahub.providers.happyhorse_bailian_cn.video import (
    HappyHorseVideoError,
    build_edit_payload,
    build_i2v_payload,
    build_r2v_payload,
    build_t2v_payload,
    final_url,
    submit_video,
    video_state,
)
from mediahub.core.contracts import MediaJob


class FakeResponse:
    def __init__(self, payload, status_code=200):
        self.payload = payload
        self.status_code = status_code

    @property
    def ok(self):
        return 200 <= self.status_code < 300

    @property
    def text(self):
        import json as _json
        return _json.dumps(self.payload)

    def raise_for_status(self):
        return None

    def json(self):
        return self.payload


# ── T2V ──


def test_t2v_payload_basic():
    payload = build_t2v_payload(
        prompt="a cat walking", resolution="720P", ratio="16:9",
        duration=5, watermark=True, seed=-1,
    )
    assert payload["model"] == "happyhorse-1.0-t2v"
    assert payload["input"]["prompt"] == "a cat walking"
    assert payload["parameters"]["watermark"] is True
    assert payload["parameters"]["ratio"] == "16:9"


def test_t2v_no_prompt_extend():
    payload = build_t2v_payload(prompt="test", resolution="720P")
    assert "prompt_extend" not in payload["parameters"]


def test_t2v_rejects_empty_prompt():
    with pytest.raises(ValueError, match="Prompt is required"):
        build_t2v_payload(prompt="", resolution="720P")


def test_t2v_rejects_duration_too_short():
    with pytest.raises(ValueError, match="Duration"):
        build_t2v_payload(prompt="test", resolution="720P", duration=2)


def test_t2v_rejects_duration_too_long():
    with pytest.raises(ValueError, match="Duration"):
        build_t2v_payload(prompt="test", resolution="720P", duration=20)


# ── I2V ──


def test_i2v_payload_basic():
    payload = build_i2v_payload(
        prompt="animate", resolution="720P", duration=5,
        images=["data:image/jpeg;base64,abc"],
    )
    assert payload["model"] == "happyhorse-1.0-i2v"
    assert payload["input"]["media"][0]["type"] == "first_frame"


def test_i2v_no_ratio():
    payload = build_i2v_payload(
        prompt="", resolution="720P", duration=5,
        images=["data:image/jpeg;base64,abc"],
    )
    assert "ratio" not in payload["parameters"]


# ── R2V ──


def test_r2v_payload_basic():
    payload = build_r2v_payload(
        prompt="[Image 1]中的猫在[Image 2]的房间里", resolution="720P",
        ratio="16:9", duration=5,
        media_items=[
            {"type": "reference_image", "url": "https://x/cat.jpg"},
            {"type": "reference_image", "url": "https://x/room.jpg"},
        ],
    )
    assert payload["model"] == "happyhorse-1.0-r2v"
    assert len(payload["input"]["media"]) == 2


def test_r2v_rejects_empty_prompt():
    with pytest.raises(ValueError, match="Prompt is required"):
        build_r2v_payload(prompt="", resolution="720P", media_items=[])


# ── Video Edit ──


def test_edit_payload_basic():
    payload = build_edit_payload(
        prompt="change style", resolution="720P",
        media_items=[
            {"type": "video", "url": "https://x/video.mp4"},
        ],
    )
    assert payload["model"] == "happyhorse-1.0-video-edit"
    assert payload["parameters"]["audio_setting"] == "auto"


# ── Submit ──


def test_submit_returns_media_job():
    job = submit_video(
        "key", {"model": "happyhorse-1.0-t2v"},
        post=lambda **kw: FakeResponse({"output": {"task_id": "hh-123", "task_status": "PENDING"}}),
    )
    assert job.provider == "HappyHorse Bailian CN"
    assert job.task_id == "hh-123"


def test_submit_rejects_empty_key():
    with pytest.raises(ValueError, match="API key"):
        submit_video("", {})


# ── State ──


def test_state_succeeded():
    assert video_state({"output": {"task_status": "SUCCEEDED"}}) == "completed"


def test_state_failed():
    assert video_state({"output": {"task_status": "FAILED"}}) == "failed"


def test_state_pending():
    assert video_state({"output": {"task_status": "PENDING"}}) == "pending"


# ── Final URL ──


def test_final_url_extracts():
    job = MediaJob("HappyHorse Bailian CN", "video.resolve", "hh-123")
    url = final_url("key", job, {"output": {"video_url": "https://x/video.mp4"}})
    assert url == "https://x/video.mp4"


def test_final_url_raises_on_missing():
    job = MediaJob("HappyHorse Bailian CN", "video.resolve", "hh-123")
    with pytest.raises(HappyHorseVideoError, match="did not contain"):
        final_url("key", job, {"output": {}})
