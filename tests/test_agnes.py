import base64
import json

import pytest

from mediahub.providers.agnes.image_21 import (
    AgnesAPIError,
    build_i2i_payload,
    build_t2i_payload,
    generate_images,
)
from mediahub.providers.agnes.video_20 import (
    build_video_payload,
    query_video,
    submit_video,
)


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def raise_for_status(self):
        return None

    def json(self):
        return self.payload


def test_agnes_t2i_payload_uses_extra_body_for_url():
    assert build_t2i_payload("cat", 1024, 768, "url") == {
        "model": "agnes-image-2.1-flash",
        "prompt": "cat",
        "size": "1024x768",
        "extra_body": {"response_format": "url"},
    }


def test_agnes_i2i_payload_places_images_at_top_level():
    payload = build_i2i_payload("edit", 1024, 768, ["data:image/jpeg;base64,x"], "base64")
    assert payload["image"] == ["data:image/jpeg;base64,x"]
    assert payload["extra_body"] == {"response_format": "b64_json"}


def test_agnes_image_response_extracts_url_and_base64():
    url_sources, _ = generate_images(
        "key", {"extra_body": {"response_format": "url"}},
        post=lambda **kwargs: FakeResponse({"data": [{"url": "https://x/a.png"}]}),
    )
    encoded = base64.b64encode(b"image").decode()
    b64_sources, _ = generate_images(
        "key", {"return_base64": True},
        post=lambda **kwargs: FakeResponse({"data": [{"b64_json": encoded}]}),
    )
    assert url_sources == [("url", "https://x/a.png")]
    assert b64_sources == [("base64", encoded)]


def test_agnes_image_rejects_missing_result():
    with pytest.raises(AgnesAPIError, match="image result"):
        generate_images("key", {}, post=lambda **kwargs: FakeResponse({"data": []}))


def test_agnes_video_payload_supports_all_documented_controls():
    payload = build_video_payload(
        prompt="cat",
        width=1152,
        height=768,
        num_frames=121,
        frame_rate=24,
        num_inference_steps=30,
        use_seed=True,
        seed=7,
        negative_prompt="blur",
        images=[],
        mode="t2v",
    )
    assert payload["seed"] == 7
    assert payload["negative_prompt"] == "blur"
    assert payload["num_frames"] == 121


def test_agnes_video_validates_8n_plus_1():
    with pytest.raises(ValueError, match="8n \\+ 1"):
        build_video_payload("cat", 1152, 768, 120, 24, 30, False, 0, "", [], "t2v")


def test_agnes_video_submit_and_query_contracts():
    job = submit_video(
        "key", {"model": "agnes-video-v2.0"},
        post=lambda **kwargs: FakeResponse(
            {"task_id": "task-1", "video_id": "video-1", "status": "queued"}
        ),
    )
    raw = query_video(
        "key", job,
        get=lambda **kwargs: FakeResponse(
            {"status": "completed", "video_url": "https://x/video.mp4"}
        ),
    )
    assert job.task_id == "task-1"
    assert job.metadata["video_id"] == "video-1"
    assert raw["video_url"].endswith(".mp4")
