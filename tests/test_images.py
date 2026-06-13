import base64
from io import BytesIO

import torch
from PIL import Image

from mediahub.images import (
    image_bytes_to_tensor,
    image_sources_to_tensor_batch,
    image_tensor_to_base64_data_url,
)


class FakeResponse:
    def __init__(self, content, content_type="image/png"):
        self.content = content
        self.headers = {"Content-Type": content_type}

    def raise_for_status(self):
        return None


def png_bytes(color=(255, 128, 0), size=(3, 2)):
    output = BytesIO()
    Image.new("RGB", size, color).save(output, format="PNG")
    return output.getvalue()


def test_image_bytes_to_tensor_returns_comfyui_image():
    tensor = image_bytes_to_tensor(png_bytes())

    assert tensor.shape == (1, 2, 3, 3)
    assert tensor.dtype == torch.float32
    assert tensor.min().item() >= 0
    assert tensor.max().item() <= 1
    assert torch.isclose(tensor[0, 0, 0, 0], torch.tensor(1.0))


def test_image_sources_to_tensor_batch_downloads_all_urls():
    calls = {}

    def get(url, timeout):
        calls.update(url=url, timeout=timeout)
        return FakeResponse(png_bytes())

    tensor = image_sources_to_tensor_batch(
        [
            ("url", "https://example.com/one.png"),
            ("url", "https://example.com/two.png"),
        ],
        get=get,
    )

    assert tensor.shape == (2, 2, 3, 3)
    assert calls == {"url": "https://example.com/two.png", "timeout": 120}


def test_image_sources_to_tensor_batch_decodes_base64():
    import base64

    tensor = image_sources_to_tensor_batch(
        [("base64", base64.b64encode(png_bytes()).decode())]
    )

    assert tensor.shape == (1, 2, 3, 3)


def test_image_sources_to_tensor_batch_rejects_non_image_content_type():
    def get(url, timeout):
        return FakeResponse(b"not an image", content_type="text/html")

    try:
        image_sources_to_tensor_batch([("url", "https://example.com/error")], get=get)
    except ValueError as exc:
        assert "not an image" in str(exc)
    else:
        raise AssertionError("Expected non-image response to be rejected")


def test_image_tensor_to_base64_data_url_converts_single_image():
    tensor = torch.zeros((1, 4, 6, 3), dtype=torch.float32)
    tensor[0, :, :, 0] = 1.0

    urls = image_tensor_to_base64_data_url(tensor)

    assert len(urls) == 1
    assert urls[0].startswith("data:image/jpeg;base64,")
    raw = base64.b64decode(urls[0].split(",", 1)[1])
    with Image.open(BytesIO(raw)) as img:
        assert img.mode == "RGB"
        assert img.size == (6, 4)


def test_image_tensor_to_base64_data_url_converts_batch():
    tensor = torch.ones((3, 2, 2, 3), dtype=torch.float32)

    urls = image_tensor_to_base64_data_url(tensor)

    assert len(urls) == 3
    for url in urls:
        assert url.startswith("data:image/jpeg;base64,")


def test_image_tensor_to_base64_data_url_rejects_wrong_shape():
    import pytest

    tensor = torch.zeros((1, 4, 3), dtype=torch.float32)
    with pytest.raises(ValueError, match="IMAGE tensor"):
        image_tensor_to_base64_data_url(tensor)
