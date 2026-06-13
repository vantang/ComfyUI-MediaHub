import json
import base64

import pytest

from mediahub.minimax_cn import (
    MiniMaxCNAPIError,
    build_payload,
    generate_minimax_cn_images,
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
