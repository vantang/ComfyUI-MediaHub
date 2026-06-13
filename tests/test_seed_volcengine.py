import pytest

from mediahub.providers.seed_volcengine.image import (
    SeedVolcengineImageError,
    build_i2i_payload,
    build_t2i_payload,
    generate_images,
)
from mediahub.providers.seed_volcengine.video import (
    SeedVolcengineVideoError,
    build_i2v_payload,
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


# ── Image T2I payload ──


def test_t2i_payload_basic():
    payload = build_t2i_payload(
        model="doubao-seedream-5-0-260128",
        prompt="a cat",
        size="2K",
        response_format="url",
        watermark=False,
        seed=-1,
    )
    assert payload["model"] == "doubao-seedream-5-0-260128"
    assert payload["prompt"] == "a cat"
    assert payload["size"] == "2K"
    assert payload["response_format"] == "url"
    assert payload["watermark"] is False
    assert "seed" not in payload


def test_t2i_payload_with_seed():
    payload = build_t2i_payload(
        model="doubao-seedream-4-0-250828",
        prompt="a dog",
        size="4K",
        response_format="b64_json",
        watermark=True,
        seed=42,
    )
    assert payload["seed"] == 42
    assert payload["watermark"] is True
    assert payload["response_format"] == "b64_json"


def test_t2i_rejects_empty_prompt():
    with pytest.raises(ValueError, match="Prompt is required"):
        build_t2i_payload(
            model="doubao-seedream-5-0-260128", prompt="", size="2K",
            response_format="url", watermark=False, seed=-1,
        )


def test_t2i_rejects_whitespace_only_prompt():
    with pytest.raises(ValueError, match="Prompt is required"):
        build_t2i_payload(
            model="doubao-seedream-5-0-260128", prompt="   ", size="2K",
            response_format="url", watermark=False, seed=-1,
        )


def test_t2i_rejects_unsupported_model():
    with pytest.raises(ValueError, match="Unsupported Seedream model"):
        build_t2i_payload(
            model="unknown-model", prompt="a cat", size="2K",
            response_format="url", watermark=False, seed=-1,
        )


# ── Image I2I payload ──


def test_i2i_payload_single_image():
    payload = build_i2i_payload(
        model="doubao-seedream-4-5-251128",
        prompt="edit this",
        size="2K",
        response_format="url",
        watermark=False,
        seed=-1,
        images=["data:image/jpeg;base64,abc123"],
    )
    assert payload["image"] == "data:image/jpeg;base64,abc123"
    assert payload["prompt"] == "edit this"


def test_i2i_payload_multiple_images():
    imgs = ["data:image/jpeg;base64,a", "data:image/jpeg;base64,b"]
    payload = build_i2i_payload(
        model="doubao-seedream-5-0-260128",
        prompt="combine",
        size="3K",
        response_format="url",
        watermark=False,
        seed=-1,
        images=imgs,
    )
    assert payload["image"] == imgs


def test_i2i_rejects_no_images():
    with pytest.raises(ValueError, match="At least one input image"):
        build_i2i_payload(
            model="doubao-seedream-5-0-260128", prompt="a cat", size="2K",
            response_format="url", watermark=False, seed=-1, images=[],
        )


# ── Image generate ──


def test_image_generate_extracts_url():
    sources, raw = generate_images(
        "key",
        {"model": "doubao-seedream-5-0-260128"},
        post=lambda **kw: FakeResponse({"data": [{"url": "https://x/img.png"}]}),
    )
    assert sources == [("url", "https://x/img.png")]
    assert raw["data"][0]["url"] == "https://x/img.png"


def test_image_generate_extracts_base64():
    sources, raw = generate_images(
        "key",
        {"model": "doubao-seedream-5-0-260128"},
        post=lambda **kw: FakeResponse({"data": [{"b64_json": "AAAA"}]}),
    )
    assert sources == [("base64", "AAAA")]


def test_image_generate_rejects_empty_result():
    with pytest.raises(SeedVolcengineImageError, match="did not contain"):
        generate_images(
            "key",
            {"model": "x"},
            post=lambda **kw: FakeResponse({"data": []}),
        )


def test_image_generate_rejects_empty_api_key():
    with pytest.raises(ValueError, match="API key"):
        generate_images("", {}, post=lambda **kw: FakeResponse({}))


def test_image_generate_raises_on_api_error():
    with pytest.raises(SeedVolcengineImageError, match="bad request"):
        generate_images(
            "key",
            {},
            post=lambda **kw: FakeResponse({"error": {"message": "bad request"}}),
        )


def test_image_generate_skips_failed_items():
    sources, raw = generate_images(
        "key",
        {},
        post=lambda **kw: FakeResponse({"data": [
            {"error": {"code": "moderation", "message": "blocked"}},
            {"url": "https://x/ok.png"},
        ]}),
    )
    assert sources == [("url", "https://x/ok.png")]


# ── Video T2V payload ──


def test_t2v_payload_basic():
    payload = build_t2v_payload(
        model="doubao-seedance-2-0-260128",
        prompt="a cat walking",
        resolution="720p",
        ratio="16:9",
        duration=5,
        seed=-1,
        watermark=False,
        generate_audio=True,
    )
    assert payload["model"] == "doubao-seedance-2-0-260128"
    assert payload["resolution"] == "720p"
    assert payload["ratio"] == "16:9"
    assert payload["duration"] == 5
    assert payload["generate_audio"] is True
    assert "seed" not in payload
    assert payload["content"] == [{"type": "text", "text": "a cat walking"}]


def test_t2v_payload_with_seed():
    payload = build_t2v_payload(
        model="doubao-seedance-1-0-pro-250528",
        prompt="test",
        resolution="1080p",
        ratio="16:9",
        duration=8,
        seed=123,
        watermark=True,
        generate_audio=False,
    )
    assert payload["seed"] == 123
    assert payload["watermark"] is True


def test_t2v_payload_auto_duration():
    payload = build_t2v_payload(
        model="doubao-seedance-2-0-260128",
        prompt="test",
        resolution="720p",
        ratio="adaptive",
        duration=-1,
        seed=-1,
        watermark=False,
        generate_audio=True,
    )
    assert payload["duration"] == -1
    assert payload["ratio"] == "adaptive"


def test_t2v_no_generate_audio_for_old_models():
    payload = build_t2v_payload(
        model="doubao-seedance-1-0-pro-250528",
        prompt="test",
        resolution="1080p",
        ratio="16:9",
        duration=5,
        seed=-1,
        watermark=False,
        generate_audio=True,
    )
    assert "generate_audio" not in payload


def test_t2v_rejects_empty_prompt():
    with pytest.raises(ValueError, match="Prompt is required"):
        build_t2v_payload(
            model="doubao-seedance-2-0-260128", prompt="", resolution="720p",
            ratio="16:9", duration=5, seed=-1, watermark=False,
            generate_audio=True,
        )


def test_t2v_rejects_unsupported_model():
    with pytest.raises(ValueError, match="Unsupported Seedance model"):
        build_t2v_payload(
            model="unknown", prompt="test", resolution="720p",
            ratio="16:9", duration=5, seed=-1, watermark=False,
            generate_audio=True,
        )


def test_t2v_rejects_invalid_resolution():
    with pytest.raises(ValueError, match="Unsupported resolution"):
        build_t2v_payload(
            model="doubao-seedance-2-0-260128", prompt="test", resolution="4K",
            ratio="16:9", duration=5, seed=-1, watermark=False,
            generate_audio=True,
        )


def test_t2v_rejects_1080p_for_fast():
    with pytest.raises(ValueError, match="does not support 1080p"):
        build_t2v_payload(
            model="doubao-seedance-2-0-fast-260128", prompt="test", resolution="1080p",
            ratio="16:9", duration=5, seed=-1, watermark=False,
            generate_audio=True,
        )


def test_t2v_rejects_duration_out_of_range():
    with pytest.raises(ValueError, match="Duration"):
        build_t2v_payload(
            model="doubao-seedance-1-0-pro-250528", prompt="test", resolution="1080p",
            ratio="16:9", duration=1, seed=-1, watermark=False,
            generate_audio=False,
        )


def test_t2v_rejects_duration_too_long():
    with pytest.raises(ValueError, match="Duration"):
        build_t2v_payload(
            model="doubao-seedance-2-0-260128", prompt="test", resolution="720p",
            ratio="16:9", duration=20, seed=-1, watermark=False,
            generate_audio=True,
        )


# ── Video I2V payload ──


def test_i2v_first_frame():
    payload = build_i2v_payload(
        model="doubao-seedance-2-0-260128",
        prompt="animate this",
        resolution="720p",
        ratio="16:9",
        duration=5,
        seed=-1,
        watermark=False,
        generate_audio=True,
        images=["data:image/jpeg;base64,abc"],
        mode="first_frame",
    )
    assert len(payload["content"]) == 2
    assert payload["content"][0] == {"type": "text", "text": "animate this"}
    assert payload["content"][1]["type"] == "image_url"
    assert payload["content"][1]["role"] == "first_frame"
    assert payload["content"][1]["image_url"]["url"] == "data:image/jpeg;base64,abc"


def test_i2v_first_last_frame():
    payload = build_i2v_payload(
        model="doubao-seedance-2-0-260128",
        prompt="",
        resolution="720p",
        ratio="16:9",
        duration=5,
        seed=-1,
        watermark=False,
        generate_audio=True,
        images=["data:image/jpeg;base64,first", "data:image/jpeg;base64,last"],
        mode="first_last_frame",
    )
    assert len(payload["content"]) == 2
    assert payload["content"][0]["role"] == "first_frame"
    assert payload["content"][1]["role"] == "last_frame"


def test_i2v_first_last_frame_no_prompt():
    payload = build_i2v_payload(
        model="doubao-seedance-2-0-260128",
        prompt="",
        resolution="720p",
        ratio="16:9",
        duration=5,
        seed=-1,
        watermark=False,
        generate_audio=True,
        images=["data:image/jpeg;base64,first", "data:image/jpeg;base64,last"],
        mode="first_last_frame",
    )
    # No text element when prompt is empty
    assert all(item["type"] != "text" for item in payload["content"])


def test_i2v_rejects_no_images():
    with pytest.raises(ValueError, match="At least one input image"):
        build_i2v_payload(
            model="doubao-seedance-2-0-260128", prompt="test", resolution="720p",
            ratio="16:9", duration=5, seed=-1, watermark=False,
            generate_audio=True, images=[], mode="first_frame",
        )


def test_i2v_rejects_first_frame_with_two_images():
    with pytest.raises(ValueError, match="exactly 1 image"):
        build_i2v_payload(
            model="doubao-seedance-2-0-260128", prompt="test", resolution="720p",
            ratio="16:9", duration=5, seed=-1, watermark=False,
            generate_audio=True,
            images=["a", "b"],
            mode="first_frame",
        )


def test_i2v_rejects_first_last_frame_with_one_image():
    with pytest.raises(ValueError, match="requires exactly 2 images"):
        build_i2v_payload(
            model="doubao-seedance-2-0-260128", prompt="test", resolution="720p",
            ratio="16:9", duration=5, seed=-1, watermark=False,
            generate_audio=True,
            images=["a"],
            mode="first_last_frame",
        )


def test_i2v_rejects_invalid_mode():
    with pytest.raises(ValueError, match="Unsupported I2V mode"):
        build_i2v_payload(
            model="doubao-seedance-2-0-260128", prompt="test", resolution="720p",
            ratio="16:9", duration=5, seed=-1, watermark=False,
            generate_audio=True,
            images=["a"],
            mode="invalid",
        )


# ── Video submit ──


def test_video_submit_returns_media_job():
    job = submit_video(
        "key",
        {"model": "doubao-seedance-2-0-260128"},
        post=lambda **kw: FakeResponse({"id": "cgt-12345", "status": "submitted"}),
    )
    assert isinstance(job, MediaJob)
    assert job.provider == "Seed Volcengine"
    assert job.task_id == "cgt-12345"


def test_video_submit_rejects_empty_key():
    with pytest.raises(ValueError, match="API key"):
        submit_video("", {}, post=lambda **kw: FakeResponse({}))


def test_video_submit_raises_on_api_error():
    with pytest.raises(SeedVolcengineVideoError, match="invalid model"):
        submit_video(
            "key",
            {},
            post=lambda **kw: FakeResponse({"error": {"message": "invalid model"}}),
        )


def test_video_submit_raises_on_missing_id():
    with pytest.raises(SeedVolcengineVideoError, match="did not return a task id"):
        submit_video(
            "key",
            {},
            post=lambda **kw: FakeResponse({"status": "submitted"}),
        )


# ── Video query ──


def test_video_query_returns_raw():
    job = MediaJob("Seed Volcengine", "video.resolve", "cgt-12345")
    raw = query_video(
        "key",
        job,
        get=lambda **kw: FakeResponse({"id": "cgt-12345", "status": "succeeded"}),
    )
    assert raw["id"] == "cgt-12345"
    assert raw["status"] == "succeeded"


# ── Video state ──


def test_video_state_succeeded():
    assert video_state({"status": "succeeded"}) == "completed"


def test_video_state_failed():
    assert video_state({"status": "failed"}) == "failed"


def test_video_state_expired():
    assert video_state({"status": "expired"}) == "failed"


def test_video_state_cancelled():
    assert video_state({"status": "cancelled"}) == "failed"


def test_video_state_queued():
    assert video_state({"status": "queued"}) == "pending"


def test_video_state_running():
    assert video_state({"status": "running"}) == "pending"


def test_video_state_missing():
    assert video_state({}) == "pending"


# ── Video final_url ──


def test_final_url_extracts_video_url():
    job = MediaJob("Seed Volcengine", "video.resolve", "cgt-12345")
    url = final_url("key", job, {"content": {"video_url": "https://x/video.mp4"}})
    assert url == "https://x/video.mp4"


def test_final_url_raises_on_missing():
    job = MediaJob("Seed Volcengine", "video.resolve", "cgt-12345")
    with pytest.raises(SeedVolcengineVideoError, match="did not contain"):
        final_url("key", job, {"content": {}})


def test_final_url_raises_on_empty_content():
    job = MediaJob("Seed Volcengine", "video.resolve", "cgt-12345")
    with pytest.raises(SeedVolcengineVideoError, match="did not contain"):
        final_url("key", job, {})
