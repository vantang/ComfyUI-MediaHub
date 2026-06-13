from io import BytesIO
import base64
from typing import Any, Callable

import numpy as np
import requests
import torch
from PIL import Image, UnidentifiedImageError


def image_tensor_to_base64_data_url(tensor: torch.Tensor) -> list[str]:
    """Convert a ComfyUI IMAGE tensor to JPEG base64 data URLs.

    ComfyUI IMAGE tensors are ``[B, H, W, C]`` with ``float32`` values in
    ``0..1``.  Each image in the batch becomes one
    ``data:image/jpeg;base64,...`` string suitable for MiniMax CN
    ``subject_reference[].image_file``.
    """
    if tensor.ndim != 4 or tensor.shape[-1] != 3:
        raise ValueError(
            f"Expected IMAGE tensor [B, H, W, C], got shape {tuple(tensor.shape)}"
        )

    data_urls: list[str] = []
    for i in range(tensor.shape[0]):
        arr = (tensor[i].clamp(0, 1) * 255).to(torch.uint8).cpu().numpy()
        buf = BytesIO()
        Image.fromarray(arr, "RGB").save(buf, format="JPEG", quality=95)
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        data_urls.append(f"data:image/jpeg;base64,{b64}")
    return data_urls


def image_bytes_to_tensor(content: bytes) -> torch.Tensor:
    try:
        with Image.open(BytesIO(content)) as image:
            rgb = image.convert("RGB")
            pixels = np.array(rgb, dtype=np.float32) / 255.0
    except (UnidentifiedImageError, OSError) as exc:
        raise ValueError("Downloaded data is not a valid image") from exc

    return torch.from_numpy(pixels).unsqueeze(0)


def image_sources_to_tensor_batch(
    sources: list[tuple[str, str]],
    get: Callable[..., Any] = requests.get,
) -> torch.Tensor:
    tensors = []
    for source_type, value in sources:
        if source_type == "base64":
            try:
                content = base64.b64decode(value, validate=True)
            except ValueError as exc:
                raise ValueError("MiniMax CN returned invalid base64 image data") from exc
        elif source_type == "url":
            response = get(url=value, timeout=120)
            response.raise_for_status()

            content_type = (
                response.headers.get("Content-Type", "").split(";", 1)[0].lower()
            )
            if content_type and not (
                content_type.startswith("image/")
                or content_type == "application/octet-stream"
            ):
                raise ValueError(f"Downloaded response is not an image: {content_type}")
            content = response.content
        else:
            raise ValueError(f"Unsupported image source type: {source_type}")

        tensors.append(image_bytes_to_tensor(content))

    if not tensors:
        raise ValueError("No image sources were provided")
    return torch.cat(tensors, dim=0)
