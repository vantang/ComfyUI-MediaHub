from ...core.contracts import ImageResult
from ...minimax_cn import build_i2i_payload, build_payload, generate_minimax_cn_images


def build_t2i(**kwargs) -> dict:
    return build_payload(**kwargs)


def build_i2i(**kwargs) -> dict:
    return build_i2i_payload(**kwargs)


def generate(api_key: str, payload: dict) -> ImageResult:
    sources, raw = generate_minimax_cn_images(api_key, payload)
    urls = (raw.get("data") or {}).get("image_urls") or []
    return ImageResult(sources, urls, raw)
