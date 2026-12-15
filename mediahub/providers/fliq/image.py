import re

from ...core.contracts import ImageResult
from .common import FliqError, check_error, request, valid_url, validate_choices


SEEDREAM = {
    "dola-seedream-5-5-261028": 10,
    "dola-seedream-5-0-pro-260628": 10,
    "dola-seedream-5-0-flash-260915": 10,
    "seedream-5-0-260128": 14,
}
BANANA = {
    "gemini-nano-banana-2.1": ["1K", "2K", "4K"],
    "gemini-3.1-flash-image": ["1K", "0.5K", "2K", "4K"],
    "gemini-3.1-flash-lite-image": ["1K"],
    "gemini-3-pro-image": ["1K", "2K", "4K"],
}
GPT = ["gpt-image-2.6-sunburst", "gpt-image-2.6-flare",
       "gpt-image-2.5-sunburst", "gpt-image-2.5-flare"]
RATIOS = ["1:1", "2:3", "3:2", "3:4", "4:3", "4:5", "5:4", "9:16", "16:9", "21:9"]


def options(edit=False):
    models = {}
    for model in SEEDREAM:
        if model == "seedream-5-0-260128":
            models[model] = {"size": ["2K", "3K", "4K", "custom"]}
        else:
            models[model] = {"size": ["2K", "1K", "1.5K", "custom"],
                             "background": ["opaque", "transparent"]}
    if edit:
        return models
    for model, sizes in BANANA.items():
        wide = model in ("gemini-nano-banana-2.1", "gemini-3.1-flash-image")
        models[model] = {"resolution": sizes,
                         "aspect_ratio": RATIOS + (["1:4", "1:8", "4:1", "8:1"] if wide else [])}
    for model in GPT:
        models[model] = {
            "size": ["auto", "1024x1024", "1536x1024", "1024x1536", "custom"],
            "quality": ["auto", "low", "medium", "high", "xhigh", "max"],
            "background": ["auto", "opaque", "transparent"],
            "moderation": ["auto", "low"],
        }
        if model.startswith("gpt-image-2.6"):
            models[model]["complexity"] = ["default", "low", "medium", "high"]
    return models


def build_t2i(*, model, prompt, size="2K", custom_size="", background="opaque",
              resolution="1K", aspect_ratio="1:1", n=1, quality="auto",
              moderation="auto", complexity="default"):
    choices = options().get(model)
    if not choices or not prompt.strip():
        raise ValueError("Select a supported Fliq image model and provide a prompt")
    fields = dict(size=size, background=background, resolution=resolution, aspect_ratio=aspect_ratio,
                  quality=quality, moderation=moderation, complexity=complexity)
    validate_choices(choices, **fields)
    payload = {"model": model, "prompt": prompt.strip()}
    for field in choices:
        if fields[field] != "default":
            payload[field] = fields[field]
    if payload.get("size") == "custom":
        if not re.fullmatch(r"[1-9][0-9]*x[1-9][0-9]*", custom_size):
            raise ValueError("Enter custom_size as width x height, e.g. 2816x1584")
        payload["size"] = custom_size
    if model not in SEEDREAM:
        if type(n) is not int or not 1 <= n <= 10:
            raise ValueError("Fliq image count must be between 1 and 10")
        payload["n"] = n
    return payload


def build_i2i(*, model, images, **kwargs):
    if model not in SEEDREAM or not 1 <= len(images) <= SEEDREAM[model]:
        raise ValueError("Select Seedream with 1–10 images (up to 14 for Lite)")
    payload = build_t2i(model=model, **kwargs)
    payload["image"] = images[0] if len(images) == 1 else images
    return payload


def image_result(raw, key):
    data = raw.get("data")
    if not isinstance(data, list) or not data:
        raise FliqError("Fliq returned no images")
    links = []
    for item in data:
        check_error(item, key)
        if not valid_url(item.get("url")):
            raise FliqError("Fliq returned an invalid image URL")
        links.append(item["url"])
    return ImageResult([("url", url) for url in links], links, raw)


def generate(api_key, payload):
    path = "/api/v3" if payload["model"] in SEEDREAM else "/v1"
    raw = request(api_key, path + "/images/generations", payload)
    return image_result(raw, api_key.strip())
