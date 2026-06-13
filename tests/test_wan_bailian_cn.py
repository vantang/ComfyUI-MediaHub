import pytest

from mediahub.providers.wan_bailian_cn.image import (
    WanBailianImageError,
    build_i2i_payload,
    build_t2i_payload,
    generate_images,
)
from mediahub.providers.wan_bailian_cn.video import (
    WanBailianVideoError,
    build_edit_payload,
    build_i2v_payload,
    build_r2v_payload,
    build_t2v_payload,
    final_url,
    query_video,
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


# ── Image T2I ──


def test_t2i_payload_basic():
    payload = build_t2i_payload(
        model="wan2.7-image-pro", prompt="a cat", size="2K",
        n=1, watermark=False, seed=-1,
    )
    assert payload["model"] == "wan2.7-image-pro"
    assert payload["input"]["messages"][0]["content"][-1]["text"] == "a cat"
    assert payload["parameters"]["size"] == "2K"


def test_t2i_payload_with_seed():
    payload = build_t2i_payload(
        model="wan2.7-image", prompt="a dog", size="1K",
        n=2, watermark=True, seed=42,
    )
    assert payload["parameters"]["seed"] == 42
    assert payload["parameters"]["n"] == 2


def test_t2i_rejects_empty_prompt():
    with pytest.raises(ValueError, match="Prompt is required"):
        build_t2i_payload(model="wan2.7-image-pro", prompt="", size="2K", n=1, watermark=False, seed=-1)


def test_t2i_rejects_unsupported_model():
    with pytest.raises(ValueError, match="Unsupported Wan image model"):
        build_t2i_payload(model="unknown", prompt="a cat", size="2K", n=1, watermark=False, seed=-1)


# ── Image I2I ──


def test_i2i_payload_basic():
    payload = build_i2i_payload(
        model="wan2.7-image-pro", prompt="edit this", size="2K",
        n=1, watermark=False, seed=-1, images=["data:image/jpeg;base64,abc"],
    )
    content = payload["input"]["messages"][0]["content"]
    assert content[0]["image"] == "data:image/jpeg;base64,abc"
    assert content[1]["text"] == "edit this"


def test_i2i_rejects_no_images():
    with pytest.raises(ValueError, match="At least one input image"):
        build_i2i_payload(
            model="wan2.7-image-pro", prompt="a cat", size="2K",
            n=1, watermark=False, seed=-1, images=[],
        )


# ── Image generate ──


def test_image_generate_extracts_url():
    sources, raw = generate_images(
        "key", {},
        post=lambda **kw: FakeResponse({
            "output": {"choices": [{"message": {"content": [{"image": "https://x/img.png", "type": "image"}]}}]},
        }),
    )
    assert sources == [("url", "https://x/img.png")]


def test_image_generate_raises_on_error():
    with pytest.raises(WanBailianImageError, match="InvalidParameter"):
        generate_images("key", {}, post=lambda **kw: FakeResponse({"code": "InvalidParameter", "message": "bad"}))


def test_image_generate_rejects_empty_result():
    with pytest.raises(WanBailianImageError, match="did not contain"):
        generate_images("key", {}, post=lambda **kw: FakeResponse({"output": {"choices": []}}))


# ── Video T2V ──


def test_t2v_payload_basic():
    payload = build_t2v_payload(
        prompt="a cat walking", resolution="720P", ratio="16:9",
        duration=5, watermark=False, seed=-1, prompt_extend=True,
    )
    assert payload["model"] == "wan2.7-t2v"
    assert payload["input"]["prompt"] == "a cat walking"
    assert payload["parameters"]["resolution"] == "720P"
    assert payload["parameters"]["ratio"] == "16:9"


def test_t2v_payload_with_audio_url():
    payload = build_t2v_payload(
        prompt="test", resolution="720P", audio_url="https://x/audio.mp3",
    )
    assert payload["input"]["audio_url"] == "https://x/audio.mp3"


def test_t2v_payload_negative_prompt():
    payload = build_t2v_payload(
        prompt="test", resolution="720P", negative_prompt="blurry",
    )
    assert payload["input"]["negative_prompt"] == "blurry"


def test_t2v_rejects_empty_prompt():
    with pytest.raises(ValueError, match="Prompt is required"):
        build_t2v_payload(prompt="", resolution="720P")


def test_t2v_rejects_invalid_resolution():
    with pytest.raises(ValueError, match="Unsupported resolution"):
        build_t2v_payload(prompt="test", resolution="4K")


def test_t2v_rejects_duration_out_of_range():
    with pytest.raises(ValueError, match="Duration"):
        build_t2v_payload(prompt="test", resolution="720P", duration=20)


# ── Video I2V ──


def test_i2v_first_frame():
    payload = build_i2v_payload(
        prompt="animate", resolution="720P", duration=5,
        images=["data:image/jpeg;base64,abc"], mode="first_frame",
    )
    assert payload["model"] == "wan2.7-i2v-2026-04-25"
    media = payload["input"]["media"]
    assert len(media) == 1
    assert media[0]["type"] == "first_frame"


def test_i2v_first_last_frame():
    payload = build_i2v_payload(
        prompt="", resolution="720P", duration=5,
        images=["data:image/jpeg;base64,first", "data:image/jpeg;base64,last"],
        mode="first_last_frame",
    )
    media = payload["input"]["media"]
    assert len(media) == 2
    assert media[0]["type"] == "first_frame"
    assert media[1]["type"] == "last_frame"


def test_i2v_first_last_frame_requires_two_images():
    with pytest.raises(ValueError, match="requires 2 images"):
        build_i2v_payload(
            prompt="", resolution="720P", duration=5,
            images=["data:image/jpeg;base64,one"], mode="first_last_frame",
        )


def test_i2v_rejects_invalid_mode():
    with pytest.raises(ValueError, match="Unsupported I2V mode"):
        build_i2v_payload(
            prompt="test", resolution="720P", duration=5,
            images=["data:image/jpeg;base64,abc"], mode="invalid",
        )


# ── Video R2V ──


def test_r2v_payload_basic():
    payload = build_r2v_payload(
        prompt="图1在图2里玩耍", resolution="720P", ratio="16:9", duration=10,
        media_items=[
            {"type": "reference_image", "url": "https://x/cat.jpg"},
            {"type": "reference_image", "url": "https://x/room.jpg"},
        ],
    )
    assert payload["model"] == "wan2.7-r2v"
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
            {"type": "reference_image", "url": "https://x/ref.png"},
        ],
    )
    assert payload["model"] == "wan2.7-videoedit"
    assert payload["parameters"]["audio_setting"] == "auto"


# ── Video submit ──


def test_video_submit_returns_media_job():
    job = submit_video(
        "key", {"model": "wan2.7-t2v"},
        post=lambda **kw: FakeResponse({"output": {"task_id": "task-123", "task_status": "PENDING"}}),
    )
    assert job.provider == "Wan Bailian CN"
    assert job.task_id == "task-123"


def test_video_submit_rejects_empty_key():
    with pytest.raises(ValueError, match="API key"):
        submit_video("", {})


def test_video_submit_raises_on_error():
    with pytest.raises(WanBailianVideoError, match="InvalidApiKey"):
        submit_video("key", {}, post=lambda **kw: FakeResponse({"code": "InvalidApiKey", "message": "bad key"}))


# ── Video state ──


def test_video_state_succeeded():
    assert video_state({"output": {"task_status": "SUCCEEDED"}}) == "completed"


def test_video_state_failed():
    assert video_state({"output": {"task_status": "FAILED"}}) == "failed"


def test_video_state_canceled():
    assert video_state({"output": {"task_status": "CANCELED"}}) == "failed"


def test_video_state_pending():
    assert video_state({"output": {"task_status": "PENDING"}}) == "pending"


def test_video_state_running():
    assert video_state({"output": {"task_status": "RUNNING"}}) == "pending"


def test_video_state_missing():
    assert video_state({}) == "pending"


# ── Video final_url ──


def test_final_url_extracts_video_url():
    job = MediaJob("Wan Bailian CN", "video.resolve", "task-123")
    url = final_url("key", job, {"output": {"video_url": "https://x/video.mp4"}})
    assert url == "https://x/video.mp4"


def test_final_url_raises_on_missing():
    job = MediaJob("Wan Bailian CN", "video.resolve", "task-123")
    with pytest.raises(WanBailianVideoError, match="did not contain"):
        final_url("key", job, {"output": {}})
