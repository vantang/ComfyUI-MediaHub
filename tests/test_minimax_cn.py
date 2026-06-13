import json
import base64
import time
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from mediahub.minimax_cn import (
    MiniMaxCNAPIError,
    build_i2i_payload,
    build_i2v_payload,
    build_payload,
    build_t2v_payload,
    download_video_to_file,
    generate_minimax_cn_images,
    generate_minimax_cn_video,
    query_t2v_task,
    retrieve_video_download_url,
    submit_i2v_task,
    submit_t2v_task,
)


class FakeResponse:
    def __init__(self, payload, status_code=200):
        self._payload = payload
        self.status_code = status_code
        self.text = json.dumps(payload)

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"HTTP {self.status_code}")

    def json(self):
        return self._payload


def test_build_payload_supports_all_image_01_parameters():
    payload = build_payload(
        prompt="cat",
        model="image-01",
        size_mode="custom",
        aspect_ratio="16:9",
        width=1024,
        height=768,
        use_seed=True,
        seed=42,
        n=3,
        response_format="base64",
        prompt_optimizer=True,
        aigc_watermark=True,
        style_type="漫画",
        style_weight=0.8,
        use_style=False,
    )

    assert payload == {
        "model": "image-01",
        "prompt": "cat",
        "width": 1024,
        "height": 768,
        "seed": 42,
        "response_format": "base64",
        "n": 3,
        "prompt_optimizer": True,
        "aigc_watermark": True,
    }


def test_build_payload_supports_image_01_live_style():
    payload = build_payload(
        prompt="cat",
        model="image-01-live",
        size_mode="aspect_ratio",
        aspect_ratio="9:16",
        width=1024,
        height=1024,
        use_seed=False,
        seed=42,
        n=1,
        response_format="url",
        prompt_optimizer=False,
        aigc_watermark=False,
        style_type="水彩",
        style_weight=0.6,
        use_style=True,
    )

    assert payload["aspect_ratio"] == "9:16"
    assert payload["style"] == {"style_type": "水彩", "style_weight": 0.6}
    assert "seed" not in payload
    assert "width" not in payload
    assert "height" not in payload


@pytest.mark.parametrize(
    ("overrides", "message"),
    [
        ({"model": "image-01-live", "size_mode": "custom"}, "only supported"),
        ({"model": "image-01-live", "aspect_ratio": "21:9"}, "21:9"),
        ({"size_mode": "custom", "width": 513, "height": 1024}, "multiple of 8"),
        ({"size_mode": "custom", "width": 504, "height": 1024}, "between 512 and 2048"),
        ({"n": 10}, "between 1 and 9"),
        ({"model": "image-01-live", "style_weight": 0}, "greater than 0"),
    ],
)
def test_build_payload_validates_provider_specific_rules(overrides, message):
    values = {
        "prompt": "cat",
        "model": "image-01",
        "size_mode": "aspect_ratio",
        "aspect_ratio": "1:1",
        "width": 1024,
        "height": 1024,
        "use_seed": True,
        "seed": 42,
        "n": 1,
        "response_format": "url",
        "prompt_optimizer": False,
        "aigc_watermark": False,
        "style_type": "漫画",
        "style_weight": 0.8,
        "use_style": True,
    }
    values.update(overrides)

    with pytest.raises(ValueError, match=message):
        build_payload(**values)


def test_generate_images_returns_all_urls_and_raw_response():
    response_data = {
        "id": "task-id",
        "data": {
            "image_urls": [
                "https://example.com/one.png",
                "https://example.com/two.png",
            ]
        },
        "base_resp": {"status_code": 0, "status_msg": "success"},
    }
    calls = {}

    def post(url, headers, json, timeout):
        calls.update(url=url, headers=headers, json=json, timeout=timeout)
        return FakeResponse(response_data)

    images, raw = generate_minimax_cn_images(
        api_key="secret",
        payload={"model": "image-01"},
        post=post,
    )

    assert images == [
        ("url", "https://example.com/one.png"),
        ("url", "https://example.com/two.png"),
    ]
    assert raw == response_data
    assert calls["headers"]["Authorization"] == "Bearer secret"
    assert calls["url"] == "https://api.minimaxi.com/v1/image_generation"
    assert calls["timeout"] == 120


def test_generate_images_returns_all_base64_images():
    encoded = base64.b64encode(b"image-data").decode()
    response_data = {
        "data": {"image_base64": [encoded]},
        "base_resp": {"status_code": 0, "status_msg": "success"},
    }

    images, _ = generate_minimax_cn_images(
        api_key="secret",
        payload={"model": "image-01", "response_format": "base64"},
        post=lambda **kwargs: FakeResponse(response_data),
    )

    assert images == [("base64", encoded)]


def test_generate_images_raises_on_minimax_application_error():
    response_data = {
        "base_resp": {"status_code": 1004, "status_msg": "authentication failed"}
    }

    with pytest.raises(MiniMaxCNAPIError, match="authentication failed"):
        generate_minimax_cn_images(
            api_key="secret",
            payload={"model": "image-01"},
            post=lambda **kwargs: FakeResponse(response_data),
        )


REF = [{"type": "character", "image_file": "data:image/jpeg;base64,/9j/4AAQ"}]


def test_build_i2i_payload_includes_subject_reference():
    payload = build_i2i_payload(
        prompt="a girl in a library",
        subject_reference=REF,
        model="image-01",
        aspect_ratio="16:9",
        use_seed=True,
        seed=42,
        n=2,
        response_format="url",
        prompt_optimizer=False,
        aigc_watermark=False,
        use_style=False,
        style_type="漫画",
        style_weight=0.8,
    )

    assert payload["model"] == "image-01"
    assert payload["prompt"] == "a girl in a library"
    assert payload["subject_reference"] == REF
    assert payload["aspect_ratio"] == "16:9"
    assert payload["seed"] == 42
    assert payload["n"] == 2
    assert "style" not in payload


def test_build_i2i_payload_includes_style_for_live_model():
    payload = build_i2i_payload(
        prompt="portrait",
        subject_reference=REF,
        model="image-01-live",
        aspect_ratio="1:1",
        use_seed=False,
        seed=0,
        n=1,
        response_format="base64",
        prompt_optimizer=True,
        aigc_watermark=False,
        use_style=True,
        style_type="水彩",
        style_weight=0.6,
    )

    assert payload["style"] == {"style_type": "水彩", "style_weight": 0.6}
    assert "seed" not in payload
    assert payload["prompt_optimizer"] is True


def test_build_i2i_payload_excludes_21_9_for_live_model():
    with pytest.raises(ValueError, match="21:9"):
        build_i2i_payload(
            prompt="test",
            subject_reference=REF,
            model="image-01-live",
            aspect_ratio="21:9",
            use_seed=False,
            seed=0,
            n=1,
            response_format="url",
            prompt_optimizer=False,
            aigc_watermark=False,
            use_style=False,
            style_type="漫画",
            style_weight=0.8,
        )


@pytest.mark.parametrize(
    ("overrides", "message"),
    [
        ({"prompt": ""}, "Prompt is required"),
        ({"prompt": "x" * 1501}, "must not exceed 1500"),
        ({"model": "unknown"}, "Unsupported MiniMax CN model"),
        ({"subject_reference": []}, "At least one subject reference"),
        (
            {"subject_reference": [{"type": "object", "image_file": "url"}]},
            "must be 'character'",
        ),
        (
            {"subject_reference": [{"type": "character", "image_file": ""}]},
            "image_file is required",
        ),
        ({"n": 10}, "between 1 and 9"),
        ({"aspect_ratio": "5:4"}, "Unsupported aspect ratio"),
    ],
)
def test_build_i2i_payload_validates_inputs(overrides, message):
    values = {
        "prompt": "test",
        "subject_reference": REF,
        "model": "image-01",
        "aspect_ratio": "1:1",
        "use_seed": False,
        "seed": 0,
        "n": 1,
        "response_format": "url",
        "prompt_optimizer": False,
        "aigc_watermark": False,
        "use_style": False,
        "style_type": "漫画",
        "style_weight": 0.8,
    }
    values.update(overrides)

    with pytest.raises(ValueError, match=message):
        build_i2i_payload(**values)


# --- T2V (Text-to-Video) ---


T2V_DEFAULTS = {
    "prompt": "A cat walking on the beach",
    "model": "MiniMax-Hailuo-2.3",
    "duration": 6,
    "resolution": "768P",
    "prompt_optimizer": True,
    "fast_pretreatment": False,
    "aigc_watermark": False,
}


def test_build_t2v_payload_hailuo_23_defaults():
    payload = build_t2v_payload(**T2V_DEFAULTS)

    assert payload == {
        "model": "MiniMax-Hailuo-2.3",
        "prompt": "A cat walking on the beach",
        "duration": 6,
        "resolution": "768P",
        "prompt_optimizer": True,
        "aigc_watermark": False,
    }
    assert "fast_pretreatment" not in payload


def test_build_t2v_payload_hailuo_23_1080p():
    payload = build_t2v_payload(
        **{**T2V_DEFAULTS, "resolution": "1080P", "duration": 6}
    )

    assert payload["resolution"] == "1080P"
    assert payload["duration"] == 6


def test_build_t2v_payload_hailuo_23_768p_10s():
    payload = build_t2v_payload(**{**T2V_DEFAULTS, "duration": 10})

    assert payload["duration"] == 10


def test_build_t2v_payload_hailuo_02_768p_10s():
    payload = build_t2v_payload(
        **{**T2V_DEFAULTS, "model": "MiniMax-Hailuo-02", "duration": 10}
    )

    assert payload["model"] == "MiniMax-Hailuo-02"
    assert payload["duration"] == 10


def test_build_t2v_payload_t2v_01_director():
    payload = build_t2v_payload(
        **{
            **T2V_DEFAULTS,
            "model": "T2V-01-Director",
            "resolution": "720P",
            "duration": 6,
        }
    )

    assert payload["model"] == "T2V-01-Director"
    assert payload["resolution"] == "720P"


def test_build_t2v_payload_t2v_01():
    payload = build_t2v_payload(
        **{**T2V_DEFAULTS, "model": "T2V-01", "resolution": "720P", "duration": 6}
    )

    assert payload["model"] == "T2V-01"
    assert payload["resolution"] == "720P"


def test_build_t2v_payload_fast_pretreatment_for_hailuo():
    payload = build_t2v_payload(**{**T2V_DEFAULTS, "fast_pretreatment": True})

    assert payload["fast_pretreatment"] is True


def test_build_t2v_payload_aigc_watermark():
    payload = build_t2v_payload(**{**T2V_DEFAULTS, "aigc_watermark": True})

    assert payload["aigc_watermark"] is True


@pytest.mark.parametrize(
    ("overrides", "message"),
    [
        ({"prompt": ""}, "Prompt is required"),
        ({"prompt": "x" * 2001}, "must not exceed 2000"),
        ({"model": "unknown"}, "Unsupported T2V model"),
        (
            {"model": "T2V-01", "resolution": "768P"},
            "Resolution 768P is not supported",
        ),
        (
            {"model": "T2V-01-Director", "resolution": "1080P"},
            "Resolution 1080P is not supported",
        ),
        (
            {"model": "MiniMax-Hailuo-2.3", "resolution": "720P"},
            "Resolution 720P is not supported",
        ),
        (
            {"model": "MiniMax-Hailuo-2.3", "resolution": "1080P", "duration": 10},
            "Duration 10s is not supported",
        ),
        (
            {"model": "T2V-01", "resolution": "720P", "duration": 10},
            "Duration 10s is not supported",
        ),
        (
            {"model": "T2V-01-Director", "resolution": "720P", "fast_pretreatment": True},
            "fast_pretreatment is only supported",
        ),
        (
            {"model": "T2V-01", "resolution": "720P", "fast_pretreatment": True},
            "fast_pretreatment is only supported",
        ),
    ],
)
def test_build_t2v_payload_validates_inputs(overrides, message):
    values = {**T2V_DEFAULTS}
    values.update(overrides)

    with pytest.raises(ValueError, match=message):
        build_t2v_payload(**values)


def test_submit_t2v_task_returns_task_id():
    calls = {}

    def post(url, headers, json, timeout):
        calls.update(url=url, headers=headers, json=json, timeout=timeout)
        return FakeResponse(
            {
                "task_id": "12345",
                "base_resp": {"status_code": 0, "status_msg": "success"},
            }
        )

    task_id = submit_t2v_task(
        api_key="secret", payload={"model": "MiniMax-Hailuo-2.3"}, post=post
    )

    assert task_id == "12345"
    assert calls["url"] == "https://api.minimaxi.com/v1/video_generation"
    assert calls["headers"]["Authorization"] == "Bearer secret"
    assert calls["timeout"] == 60


def test_submit_t2v_task_raises_on_empty_key():
    with pytest.raises(ValueError, match="API key is required"):
        submit_t2v_task(api_key="", payload={}, post=lambda **kw: FakeResponse({}))


def test_submit_t2v_task_raises_on_api_error():
    def post(**kwargs):
        return FakeResponse(
            {
                "base_resp": {"status_code": 1004, "status_msg": "auth failed"},
            }
        )

    with pytest.raises(MiniMaxCNAPIError, match="auth failed"):
        submit_t2v_task(api_key="secret", payload={}, post=post)


def test_submit_t2v_task_raises_on_missing_task_id():
    def post(**kwargs):
        return FakeResponse(
            {"base_resp": {"status_code": 0, "status_msg": "success"}}
        )

    with pytest.raises(MiniMaxCNAPIError, match="did not return a task_id"):
        submit_t2v_task(api_key="secret", payload={}, post=post)


def test_query_t2v_task_returns_full_response():
    response_data = {
        "task_id": "12345",
        "status": "Processing",
        "base_resp": {"status_code": 0, "status_msg": "success"},
    }
    calls = {}

    def get(url, params, headers, timeout):
        calls.update(url=url, params=params, headers=headers, timeout=timeout)
        return FakeResponse(response_data)

    raw = query_t2v_task(api_key="secret", task_id="12345", get=get)

    assert raw == response_data
    assert calls["url"] == "https://api.minimaxi.com/v1/query/video_generation"
    assert calls["params"] == {"task_id": "12345"}
    assert calls["headers"]["Authorization"] == "Bearer secret"


def test_query_t2v_task_raises_on_api_error():
    def get(**kwargs):
        return FakeResponse(
            {"base_resp": {"status_code": 1004, "status_msg": "auth failed"}}
        )

    with pytest.raises(MiniMaxCNAPIError, match="auth failed"):
        query_t2v_task(api_key="secret", task_id="12345", get=get)


def test_retrieve_video_download_url_returns_url():
    calls = {}

    def get(url, params, headers, timeout):
        calls.update(url=url, params=params)
        return FakeResponse(
            {
                "file": {"download_url": "https://cdn.example.com/video.mp4"},
                "base_resp": {"status_code": 0, "status_msg": "success"},
            }
        )

    download_url = retrieve_video_download_url(
        api_key="secret", file_id="file123", get=get
    )

    assert download_url == "https://cdn.example.com/video.mp4"
    assert calls["url"] == "https://api.minimaxi.com/v1/files/retrieve"
    assert calls["params"] == {"file_id": "file123"}


def test_retrieve_video_download_url_raises_on_missing_url():
    def get(**kwargs):
        return FakeResponse(
            {
                "file": {},
                "base_resp": {"status_code": 0, "status_msg": "success"},
            }
        )

    with pytest.raises(MiniMaxCNAPIError, match="did not return a download_url"):
        retrieve_video_download_url(api_key="secret", file_id="file123", get=get)


def test_download_video_to_file_writes_content(tmp_path):
    content = b"fake-video-data"
    response = MagicMock()
    response.headers = {"Content-Type": "video/mp4"}
    response.raise_for_status = MagicMock()
    response.iter_content.return_value = [content]

    def get(url, timeout, stream):
        return response

    output = tmp_path / "test.mp4"
    result = download_video_to_file(
        url="https://cdn.example.com/video.mp4", output_path=output, get=get
    )

    assert result == output
    assert output.read_bytes() == content


def test_download_video_to_file_rejects_non_video_content(tmp_path):
    response = MagicMock()
    response.headers = {"Content-Type": "text/html"}
    response.raise_for_status = MagicMock()

    def get(url, timeout, stream):
        return response

    with pytest.raises(ValueError, match="not a video"):
        download_video_to_file(
            url="https://example.com/error",
            output_path=tmp_path / "test.mp4",
            get=get,
        )


def test_generate_minimax_cn_video_end_to_end(tmp_path):
    """Test the full T2V flow: submit → poll success → file retrieve → download."""
    submit_response = FakeResponse(
        {
            "task_id": "task-999",
            "base_resp": {"status_code": 0, "status_msg": "success"},
        }
    )
    query_success_response = FakeResponse(
        {
            "task_id": "task-999",
            "status": "Success",
            "file_id": "file-999",
            "video_width": 1920,
            "video_height": 1080,
            "base_resp": {"status_code": 0, "status_msg": "success"},
        }
    )
    file_response = FakeResponse(
        {
            "file": {"download_url": "https://cdn.example.com/video.mp4"},
            "base_resp": {"status_code": 0, "status_msg": "success"},
        }
    )

    video_content = b"fake-mp4-content"
    download_response = MagicMock()
    download_response.headers = {"Content-Type": "video/mp4"}
    download_response.raise_for_status = MagicMock()
    download_response.iter_content.return_value = [video_content]

    post_calls = []
    get_calls = []

    def post(url, headers, json, timeout):
        post_calls.append({"url": url, "json": json})
        return submit_response

    def get(url, params=None, headers=None, timeout=None, **kwargs):
        get_calls.append({"url": url, "params": params})
        if "query" in url:
            return query_success_response
        if "files" in url:
            return file_response
        return download_response

    output_dir = tmp_path / "output"
    video_path, raw = generate_minimax_cn_video(
        api_key="secret",
        payload={"model": "MiniMax-Hailuo-2.3", "prompt": "test"},
        output_dir=output_dir,
        poll_interval=0.01,
        max_wait=5,
        post=post,
        get=get,
    )

    assert video_path.exists()
    assert video_path.read_bytes() == video_content
    assert raw["status"] == "Success"
    assert raw["file_id"] == "file-999"
    assert len(post_calls) == 1
    assert post_calls[0]["url"] == "https://api.minimaxi.com/v1/video_generation"


def test_generate_minimax_cn_video_raises_on_task_failure():
    submit_response = FakeResponse(
        {
            "task_id": "task-fail",
            "base_resp": {"status_code": 0, "status_msg": "success"},
        }
    )
    query_fail_response = FakeResponse(
        {
            "task_id": "task-fail",
            "status": "Fail",
            "base_resp": {"status_code": 0, "status_msg": "success"},
        }
    )

    def post(**kwargs):
        return submit_response

    def get(**kwargs):
        return query_fail_response

    with pytest.raises(MiniMaxCNAPIError, match="task-fail.*failed"):
        generate_minimax_cn_video(
            api_key="secret",
            payload={"model": "MiniMax-Hailuo-2.3", "prompt": "test"},
            poll_interval=0.01,
            max_wait=1,
            post=post,
            get=get,
        )


def test_generate_minimax_cn_video_raises_on_timeout():
    submit_response = FakeResponse(
        {
            "task_id": "task-slow",
            "base_resp": {"status_code": 0, "status_msg": "success"},
        }
    )
    query_processing_response = FakeResponse(
        {
            "task_id": "task-slow",
            "status": "Processing",
            "base_resp": {"status_code": 0, "status_msg": "success"},
        }
    )

    def post(**kwargs):
        return submit_response

    def get(**kwargs):
        return query_processing_response

    with pytest.raises(MiniMaxCNAPIError, match="timed out"):
        generate_minimax_cn_video(
            api_key="secret",
            payload={"model": "MiniMax-Hailuo-2.3", "prompt": "test"},
            poll_interval=0.01,
            max_wait=0.1,
            post=post,
            get=get,
        )


# --- I2V (Image-to-Video) ---

FAKE_I2V_IMAGE = "data:image/jpeg;base64,/9j/4AAQSkgAAAA"


def test_build_i2v_payload_i2v_mode_hailuo_23_defaults():
    payload = build_i2v_payload(
        mode="i2v",
        model="MiniMax-Hailuo-2.3",
        prompt="A cat walking",
        first_frame_data_url=FAKE_I2V_IMAGE,
        last_frame_data_url="",
        subject_image_data_urls=[],
        resolution="768P",
        duration=6,
        prompt_optimizer=True,
        fast_pretreatment=False,
        aigc_watermark=False,
    )

    assert payload == {
        "model": "MiniMax-Hailuo-2.3",
        "first_frame_image": FAKE_I2V_IMAGE,
        "duration": 6,
        "resolution": "768P",
        "prompt_optimizer": True,
        "aigc_watermark": False,
        "prompt": "A cat walking",
    }
    assert "fast_pretreatment" not in payload


def test_build_i2v_payload_i2v_mode_1080p():
    payload = build_i2v_payload(
        mode="i2v",
        model="MiniMax-Hailuo-2.3",
        prompt="test",
        first_frame_data_url=FAKE_I2V_IMAGE,
        last_frame_data_url="",
        subject_image_data_urls=[],
        resolution="1080P",
        duration=6,
        prompt_optimizer=False,
        fast_pretreatment=False,
        aigc_watermark=False,
    )

    assert payload["resolution"] == "1080P"


def test_build_i2v_payload_i2v_mode_10s():
    payload = build_i2v_payload(
        mode="i2v",
        model="MiniMax-Hailuo-2.3",
        prompt="test",
        first_frame_data_url=FAKE_I2V_IMAGE,
        last_frame_data_url="",
        subject_image_data_urls=[],
        resolution="768P",
        duration=10,
        prompt_optimizer=False,
        fast_pretreatment=False,
        aigc_watermark=False,
    )

    assert payload["duration"] == 10


def test_build_i2v_payload_i2v_mode_fast_pretreatment():
    payload = build_i2v_payload(
        mode="i2v",
        model="MiniMax-Hailuo-2.3",
        prompt="test",
        first_frame_data_url=FAKE_I2V_IMAGE,
        last_frame_data_url="",
        subject_image_data_urls=[],
        resolution="768P",
        duration=6,
        prompt_optimizer=False,
        fast_pretreatment=True,
        aigc_watermark=False,
    )

    assert payload["fast_pretreatment"] is True


def test_build_i2v_payload_i2v_mode_no_prompt():
    payload = build_i2v_payload(
        mode="i2v",
        model="MiniMax-Hailuo-2.3",
        prompt="",
        first_frame_data_url=FAKE_I2V_IMAGE,
        last_frame_data_url="",
        subject_image_data_urls=[],
        resolution="768P",
        duration=6,
        prompt_optimizer=False,
        fast_pretreatment=False,
        aigc_watermark=False,
    )

    assert "prompt" not in payload


def test_build_i2v_payload_i2v_mode_i2v_01_director():
    payload = build_i2v_payload(
        mode="i2v",
        model="I2V-01-Director",
        prompt="[Pan right] A sunset",
        first_frame_data_url=FAKE_I2V_IMAGE,
        last_frame_data_url="",
        subject_image_data_urls=[],
        resolution="720P",
        duration=6,
        prompt_optimizer=False,
        fast_pretreatment=False,
        aigc_watermark=False,
    )

    assert payload["model"] == "I2V-01-Director"
    assert payload["resolution"] == "720P"


def test_build_i2v_payload_i2v_mode_hailuo_02_512p():
    payload = build_i2v_payload(
        mode="i2v",
        model="MiniMax-Hailuo-02",
        prompt="test",
        first_frame_data_url=FAKE_I2V_IMAGE,
        last_frame_data_url="",
        subject_image_data_urls=[],
        resolution="512P",
        duration=6,
        prompt_optimizer=False,
        fast_pretreatment=False,
        aigc_watermark=False,
    )

    assert payload["resolution"] == "512P"


def test_build_i2v_payload_i2v_mode_aigc_watermark():
    payload = build_i2v_payload(
        mode="i2v",
        model="MiniMax-Hailuo-2.3",
        prompt="test",
        first_frame_data_url=FAKE_I2V_IMAGE,
        last_frame_data_url="",
        subject_image_data_urls=[],
        resolution="768P",
        duration=6,
        prompt_optimizer=False,
        fast_pretreatment=False,
        aigc_watermark=True,
    )

    assert payload["aigc_watermark"] is True


@pytest.mark.parametrize(
    ("overrides", "message"),
    [
        ({"mode": "unknown"}, "Unsupported I2V mode"),
        ({"model": "unknown"}, "Unsupported I2V model"),
        ({"first_frame_data_url": ""}, "First frame image is required"),
        (
            {"model": "I2V-01", "resolution": "768P"},
            "Resolution 768P is not supported",
        ),
        (
            {"model": "MiniMax-Hailuo-2.3", "resolution": "720P"},
            "Resolution 720P is not supported",
        ),
        (
            {"model": "MiniMax-Hailuo-2.3", "resolution": "1080P", "duration": 10},
            "Duration 10s is not supported",
        ),
        (
            {"model": "I2V-01", "resolution": "720P", "duration": 10},
            "Duration 10s is not supported",
        ),
        (
            {
                "model": "I2V-01-Director",
                "resolution": "720P",
                "fast_pretreatment": True,
            },
            "fast_pretreatment is only supported",
        ),
        (
            {"prompt": "x" * 2001},
            "must not exceed 2000",
        ),
    ],
)
def test_build_i2v_payload_i2v_validates_inputs(overrides, message):
    values = {
        "mode": "i2v",
        "model": "MiniMax-Hailuo-2.3",
        "prompt": "test",
        "first_frame_data_url": FAKE_I2V_IMAGE,
        "last_frame_data_url": "",
        "subject_image_data_urls": [],
        "resolution": "768P",
        "duration": 6,
        "prompt_optimizer": False,
        "fast_pretreatment": False,
        "aigc_watermark": False,
    }
    values.update(overrides)

    with pytest.raises(ValueError, match=message):
        build_i2v_payload(**values)


# --- FL2V ---


def test_build_i2v_payload_fl2v_mode_defaults():
    payload = build_i2v_payload(
        mode="fl2v",
        model="MiniMax-Hailuo-02",
        prompt="A girl grows up",
        first_frame_data_url=FAKE_I2V_IMAGE,
        last_frame_data_url="data:image/jpeg;base64,/9j/4AAQlast",
        subject_image_data_urls=[],
        resolution="768P",
        duration=6,
        prompt_optimizer=True,
        fast_pretreatment=False,
        aigc_watermark=False,
    )

    assert payload == {
        "model": "MiniMax-Hailuo-02",
        "first_frame_image": FAKE_I2V_IMAGE,
        "last_frame_image": "data:image/jpeg;base64,/9j/4AAQlast",
        "duration": 6,
        "resolution": "768P",
        "prompt_optimizer": True,
        "aigc_watermark": False,
        "prompt": "A girl grows up",
    }


def test_build_i2v_payload_fl2v_mode_1080p_6s():
    payload = build_i2v_payload(
        mode="fl2v",
        model="MiniMax-Hailuo-02",
        prompt="test",
        first_frame_data_url=FAKE_I2V_IMAGE,
        last_frame_data_url="data:image/jpeg;base64,/9j/4AAQlast",
        subject_image_data_urls=[],
        resolution="1080P",
        duration=6,
        prompt_optimizer=False,
        fast_pretreatment=False,
        aigc_watermark=False,
    )

    assert payload["resolution"] == "1080P"


def test_build_i2v_payload_fl2v_mode_768p_10s():
    payload = build_i2v_payload(
        mode="fl2v",
        model="MiniMax-Hailuo-02",
        prompt="test",
        first_frame_data_url=FAKE_I2V_IMAGE,
        last_frame_data_url="data:image/jpeg;base64,/9j/4AAQlast",
        subject_image_data_urls=[],
        resolution="768P",
        duration=10,
        prompt_optimizer=False,
        fast_pretreatment=False,
        aigc_watermark=False,
    )

    assert payload["duration"] == 10


def test_build_i2v_payload_fl2v_mode_no_prompt():
    payload = build_i2v_payload(
        mode="fl2v",
        model="MiniMax-Hailuo-02",
        prompt="",
        first_frame_data_url=FAKE_I2V_IMAGE,
        last_frame_data_url="data:image/jpeg;base64,/9j/4AAQlast",
        subject_image_data_urls=[],
        resolution="768P",
        duration=6,
        prompt_optimizer=False,
        fast_pretreatment=False,
        aigc_watermark=False,
    )

    assert "prompt" not in payload


@pytest.mark.parametrize(
    ("overrides", "message"),
    [
        ({"first_frame_data_url": ""}, "First frame image is required"),
        ({"last_frame_data_url": ""}, "Last frame image is required"),
        ({"resolution": "512P"}, "Resolution 512P is not supported"),
        ({"resolution": "720P"}, "Resolution 720P is not supported"),
        ({"resolution": "1080P", "duration": 10}, "Duration 10s is not supported"),
    ],
)
def test_build_i2v_payload_fl2v_validates_inputs(overrides, message):
    values = {
        "mode": "fl2v",
        "model": "MiniMax-Hailuo-02",
        "prompt": "test",
        "first_frame_data_url": FAKE_I2V_IMAGE,
        "last_frame_data_url": "data:image/jpeg;base64,/9j/4AAQlast",
        "subject_image_data_urls": [],
        "resolution": "768P",
        "duration": 6,
        "prompt_optimizer": False,
        "fast_pretreatment": False,
        "aigc_watermark": False,
    }
    values.update(overrides)

    with pytest.raises(ValueError, match=message):
        build_i2v_payload(**values)


# --- S2V ---


def test_build_i2v_payload_s2v_mode_defaults():
    payload = build_i2v_payload(
        mode="s2v",
        model="S2V-01",
        prompt="A girl runs toward the camera",
        first_frame_data_url="",
        last_frame_data_url="",
        subject_image_data_urls=[FAKE_I2V_IMAGE],
        resolution="768P",
        duration=6,
        prompt_optimizer=True,
        fast_pretreatment=False,
        aigc_watermark=False,
    )

    assert payload == {
        "model": "S2V-01",
        "prompt": "A girl runs toward the camera",
        "subject_reference": [
            {
                "type": "character",
                "image": [FAKE_I2V_IMAGE],
            }
        ],
        "prompt_optimizer": True,
        "aigc_watermark": False,
    }
    assert "first_frame_image" not in payload
    assert "duration" not in payload
    assert "resolution" not in payload


def test_build_i2v_payload_s2v_mode_multiple_images():
    img1 = "data:image/jpeg;base64,/9j/4AAQimg1"
    img2 = "data:image/jpeg;base64,/9j/4AAQimg2"

    payload = build_i2v_payload(
        mode="s2v",
        model="S2V-01",
        prompt="test subject",
        first_frame_data_url="",
        last_frame_data_url="",
        subject_image_data_urls=[img1, img2],
        resolution="768P",
        duration=6,
        prompt_optimizer=False,
        fast_pretreatment=False,
        aigc_watermark=False,
    )

    assert payload["subject_reference"][0]["image"] == [img1, img2]


def test_build_i2v_payload_s2v_mode_aigc_watermark():
    payload = build_i2v_payload(
        mode="s2v",
        model="S2V-01",
        prompt="test",
        first_frame_data_url="",
        last_frame_data_url="",
        subject_image_data_urls=[FAKE_I2V_IMAGE],
        resolution="768P",
        duration=6,
        prompt_optimizer=False,
        fast_pretreatment=False,
        aigc_watermark=True,
    )

    assert payload["aigc_watermark"] is True


@pytest.mark.parametrize(
    ("overrides", "message"),
    [
        ({"prompt": ""}, "Prompt is required"),
        ({"subject_image_data_urls": []}, "Subject reference image is required"),
        ({"prompt": "x" * 2001}, "must not exceed 2000"),
    ],
)
def test_build_i2v_payload_s2v_validates_inputs(overrides, message):
    values = {
        "mode": "s2v",
        "model": "S2V-01",
        "prompt": "test",
        "first_frame_data_url": "",
        "last_frame_data_url": "",
        "subject_image_data_urls": [FAKE_I2V_IMAGE],
        "resolution": "768P",
        "duration": 6,
        "prompt_optimizer": False,
        "fast_pretreatment": False,
        "aigc_watermark": False,
    }
    values.update(overrides)

    with pytest.raises(ValueError, match=message):
        build_i2v_payload(**values)


# --- submit_i2v_task ---


def test_submit_i2v_task_returns_task_id():
    calls = {}

    def post(url, headers, json, timeout):
        calls.update(url=url, headers=headers, json=json, timeout=timeout)
        return FakeResponse(
            {
                "task_id": "i2v-12345",
                "base_resp": {"status_code": 0, "status_msg": "success"},
            }
        )

    task_id = submit_i2v_task(
        api_key="secret",
        payload={"model": "MiniMax-Hailuo-2.3", "first_frame_image": FAKE_I2V_IMAGE},
        post=post,
    )

    assert task_id == "i2v-12345"
    assert calls["url"] == "https://api.minimaxi.com/v1/video_generation"
    assert calls["headers"]["Authorization"] == "Bearer secret"
    assert calls["timeout"] == 60


def test_submit_i2v_task_raises_on_empty_key():
    with pytest.raises(ValueError, match="API key is required"):
        submit_i2v_task(api_key="", payload={}, post=lambda **kw: FakeResponse({}))


def test_submit_i2v_task_raises_on_api_error():
    def post(**kwargs):
        return FakeResponse(
            {
                "base_resp": {"status_code": 2013, "status_msg": "invalid params"},
            }
        )

    with pytest.raises(MiniMaxCNAPIError, match="invalid params"):
        submit_i2v_task(api_key="secret", payload={}, post=post)


def test_submit_i2v_task_raises_on_missing_task_id():
    def post(**kwargs):
        return FakeResponse(
            {"base_resp": {"status_code": 0, "status_msg": "success"}}
        )

    with pytest.raises(MiniMaxCNAPIError, match="did not return a task_id"):
        submit_i2v_task(api_key="secret", payload={}, post=post)
