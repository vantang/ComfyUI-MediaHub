import json

if __package__:
    from .mediahub.images import image_sources_to_tensor_batch
    from .mediahub.minimax_cn import (
        build_payload,
        generate_minimax_cn_images,
    )
else:
    from mediahub.images import image_sources_to_tensor_batch
    from mediahub.minimax_cn import (
        build_payload,
        generate_minimax_cn_images,
    )


class MediaHubTextToImage:
    """Generate an image with the selected cloud provider."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "provider": (["MiniMax CN"],),
                "api_key": (
                    "STRING",
                    {
                        "forceInput": True,
                    },
                ),
                "prompt": (
                    "STRING",
                    {
                        "forceInput": True,
                    },
                ),
                "model": (["image-01", "image-01-live"],),
                "size_mode": (["aspect_ratio", "custom"],),
                "aspect_ratio": (
                    ["1:1", "16:9", "4:3", "3:2", "2:3", "3:4", "9:16", "21:9"],
                ),
                "width": (
                    "INT",
                    {"default": 1024, "min": 512, "max": 2048, "step": 8},
                ),
                "height": (
                    "INT",
                    {"default": 1024, "min": 512, "max": 2048, "step": 8},
                ),
                "use_seed": ("BOOLEAN", {"default": False}),
                "seed": (
                    "INT",
                    {
                        "default": 0,
                        "min": 0,
                        "max": 9223372036854775807,
                        "control_after_generate": False,
                    },
                ),
                "n": ("INT", {"default": 1, "min": 1, "max": 9, "step": 1}),
                "response_format": (["url", "base64"],),
                "prompt_optimizer": ("BOOLEAN", {"default": False}),
                "aigc_watermark": ("BOOLEAN", {"default": False}),
                "use_style": ("BOOLEAN", {"default": False}),
                "style_type": (["漫画", "元气", "中世纪", "水彩"],),
                "style_weight": (
                    "FLOAT",
                    {"default": 0.8, "min": 0.01, "max": 1.0, "step": 0.01},
                ),
            }
        }

    RETURN_TYPES = ("IMAGE", "STRING", "STRING")
    RETURN_NAMES = ("image", "image_urls", "raw_json")
    FUNCTION = "generate"
    CATEGORY = "MediaHub"
    DESCRIPTION = "Generate an image through a cloud media provider."

    @classmethod
    def IS_CHANGED(cls, use_seed: bool = False, **kwargs):
        # Without a provider seed, each queue action is a new generation request.
        return False if use_seed else float("NaN")

    def generate(
        self,
        provider: str,
        api_key: str,
        prompt: str,
        model: str,
        size_mode: str,
        aspect_ratio: str,
        width: int,
        height: int,
        use_seed: bool,
        seed: int,
        n: int,
        response_format: str,
        prompt_optimizer: bool,
        aigc_watermark: bool,
        use_style: bool,
        style_type: str,
        style_weight: float,
    ):
        if provider != "MiniMax CN":
            raise ValueError(f"Unsupported provider: {provider}")

        payload = build_payload(
            prompt=prompt,
            model=model,
            size_mode=size_mode,
            aspect_ratio=aspect_ratio,
            width=width,
            height=height,
            use_seed=use_seed,
            seed=seed,
            n=n,
            response_format=response_format,
            prompt_optimizer=prompt_optimizer,
            aigc_watermark=aigc_watermark,
            use_style=use_style,
            style_type=style_type,
            style_weight=style_weight,
        )
        sources, raw = generate_minimax_cn_images(api_key=api_key, payload=payload)
        image = image_sources_to_tensor_batch(sources)
        image_urls = (raw.get("data") or {}).get("image_urls") or []
        raw_json = json.dumps(raw, ensure_ascii=False, indent=2)
        return image, json.dumps(image_urls, ensure_ascii=False), raw_json


class MediaHubAPIKey:
    """Provide an inline API key that can connect to provider nodes."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "api_key": (
                    "STRING",
                    {
                        "default": "",
                        "password": True,
                        "placeholder": "API Key",
                    },
                ),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("api_key",)
    FUNCTION = "get_api_key"
    CATEGORY = "MediaHub/Inputs"
    DESCRIPTION = "Inline API key input. Clear it before sharing workflows."

    def get_api_key(self, api_key: str):
        return (api_key,)


NODE_CLASS_MAPPINGS = {
    "MediaHubTextToImage": MediaHubTextToImage,
    "MediaHubAPIKey": MediaHubAPIKey,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "MediaHubTextToImage": "MediaHub Text to Image",
    "MediaHubAPIKey": "MediaHub API Key",
}
