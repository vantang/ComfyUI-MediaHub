import json
import tempfile
from pathlib import Path

import torch

if __package__:
    from .mediahub.images import (
        image_sources_to_tensor_batch,
        image_tensor_to_base64_data_url,
    )
    from .mediahub.minimax_cn import (
        build_i2i_payload,
        build_payload,
        build_t2v_payload,
        download_video_to_file,
        generate_minimax_cn_images,
        query_t2v_task,
        retrieve_video_download_url,
        submit_t2v_task,
    )
else:
    from mediahub.images import (
        image_sources_to_tensor_batch,
        image_tensor_to_base64_data_url,
    )
    from mediahub.minimax_cn import (
        build_i2i_payload,
        build_payload,
        build_t2v_payload,
        download_video_to_file,
        generate_minimax_cn_images,
        query_t2v_task,
        retrieve_video_download_url,
        submit_t2v_task,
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


class MediaHubImageToImage:
    """Generate an image using a character reference through a cloud provider."""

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
                "subject_image": (
                    "IMAGE",
                    {
                        "forceInput": True,
                    },
                ),
                "model": (["image-01", "image-01-live"],),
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
    DESCRIPTION = (
        "Generate an image using a character reference through a cloud provider."
    )

    @classmethod
    def IS_CHANGED(cls, use_seed: bool = False, **kwargs):
        return False if use_seed else float("NaN")

    def generate(
        self,
        provider: str,
        api_key: str,
        prompt: str,
        subject_image: torch.Tensor,
        model: str,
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

        data_urls = image_tensor_to_base64_data_url(subject_image)
        subject_reference = [
            {"type": "character", "image_file": url} for url in data_urls
        ]

        payload = build_i2i_payload(
            prompt=prompt,
            subject_reference=subject_reference,
            model=model,
            aspect_ratio=aspect_ratio,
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


class MediaHubT2VSubmit:
    """Submit a text-to-video generation task to a cloud provider."""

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
                "model": (
                    [
                        "MiniMax-Hailuo-2.3",
                        "MiniMax-Hailuo-02",
                        "T2V-01-Director",
                        "T2V-01",
                    ],
                ),
                "resolution": (["768P", "1080P"],),
                "duration": ([6, 10],),
                "prompt_optimizer": ("BOOLEAN", {"default": True}),
                "fast_pretreatment": ("BOOLEAN", {"default": False}),
                "aigc_watermark": ("BOOLEAN", {"default": False}),
            }
        }

    RETURN_TYPES = ("STRING", "STRING", "STRING")
    RETURN_NAMES = ("provider", "task_id", "raw_json")
    FUNCTION = "submit"
    CATEGORY = "MediaHub/Video"
    DESCRIPTION = "Submit a text-to-video generation task."

    @classmethod
    def IS_CHANGED(cls, **kwargs):
        return float("NaN")

    def submit(
        self,
        provider: str,
        api_key: str,
        prompt: str,
        model: str,
        resolution: str,
        duration: int,
        prompt_optimizer: bool,
        fast_pretreatment: bool,
        aigc_watermark: bool,
    ):
        if provider != "MiniMax CN":
            raise ValueError(f"Unsupported provider: {provider}")

        payload = build_t2v_payload(
            prompt=prompt,
            model=model,
            duration=duration,
            resolution=resolution,
            prompt_optimizer=prompt_optimizer,
            fast_pretreatment=fast_pretreatment,
            aigc_watermark=aigc_watermark,
        )
        task_id = submit_t2v_task(api_key=api_key, payload=payload)
        raw_json = json.dumps(
            {"task_id": task_id}, ensure_ascii=False, indent=2
        )
        return (provider, task_id, raw_json)


class MediaHubT2VQueryStatus:
    """Poll a T2V task until it completes. Outputs file_id on success."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "provider": (
                    "STRING",
                    {
                        "forceInput": True,
                    },
                ),
                "api_key": (
                    "STRING",
                    {
                        "forceInput": True,
                    },
                ),
                "task_id": (
                    "STRING",
                    {
                        "forceInput": True,
                    },
                ),
            }
        }

    RETURN_TYPES = ("STRING", "STRING", "STRING")
    RETURN_NAMES = ("file_id", "video_info", "raw_json")
    FUNCTION = "query"
    CATEGORY = "MediaHub/Video"
    DESCRIPTION = (
        "Poll a video generation task until completion. "
        "Passes file_id downstream to trigger video retrieval."
    )

    @classmethod
    def IS_CHANGED(cls, **kwargs):
        return float("NaN")

    def query(
        self,
        provider: str,
        api_key: str,
        task_id: str,
    ):
        if provider != "MiniMax CN":
            raise ValueError(f"Unsupported provider: {provider}")

        import time

        poll_interval = 5.0
        max_wait = 600.0
        deadline = time.monotonic() + max_wait
        last_raw: dict = {}

        while time.monotonic() < deadline:
            last_raw = query_t2v_task(api_key=api_key, task_id=task_id)
            status = last_raw.get("status", "")
            if status == "Success":
                break
            if status == "Fail":
                from mediahub.minimax_cn import MiniMaxCNAPIError

                raise MiniMaxCNAPIError(
                    f"T2V task {task_id} failed: {last_raw}"
                )
            time.sleep(poll_interval)
        else:
            from mediahub.minimax_cn import MiniMaxCNAPIError

            raise MiniMaxCNAPIError(
                f"T2V task {task_id} timed out after {max_wait}s"
            )

        file_id = last_raw.get("file_id", "")
        if not file_id:
            from mediahub.minimax_cn import MiniMaxCNAPIError

            raise MiniMaxCNAPIError(
                f"T2V task {task_id} succeeded but no file_id was returned"
            )

        video_info = json.dumps(
            {
                "task_id": task_id,
                "file_id": file_id,
                "video_width": last_raw.get("video_width", 0),
                "video_height": last_raw.get("video_height", 0),
            },
            ensure_ascii=False,
        )
        raw_json = json.dumps(last_raw, ensure_ascii=False, indent=2)
        return (file_id, video_info, raw_json)


class MediaHubT2VRetrieveVideo:
    """Download a completed T2V video and output a standard VIDEO object.

    Connect the ``video`` output directly to ComfyUI's built-in
    ``SaveVideo`` node for saving with video preview.
    """

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "provider": (
                    "STRING",
                    {
                        "forceInput": True,
                    },
                ),
                "api_key": (
                    "STRING",
                    {
                        "forceInput": True,
                    },
                ),
                "file_id": (
                    "STRING",
                    {
                        "forceInput": True,
                    },
                ),
            }
        }

    RETURN_TYPES = ("VIDEO",)
    RETURN_NAMES = ("video",)
    FUNCTION = "retrieve"
    CATEGORY = "MediaHub/Video"
    DESCRIPTION = (
        "Download a generated video. "
        "Connect video → SaveVideo for preview and saving."
    )

    @classmethod
    def IS_CHANGED(cls, **kwargs):
        return float("NaN")

    def retrieve(
        self,
        provider: str,
        api_key: str,
        file_id: str,
    ):
        if provider != "MiniMax CN":
            raise ValueError(f"Unsupported provider: {provider}")

        download_url = retrieve_video_download_url(
            api_key=api_key, file_id=file_id
        )

        output_dir = Path(tempfile.mkdtemp(prefix="mediahub_t2v_"))
        video_path = output_dir / f"t2v_{file_id}.mp4"
        download_video_to_file(url=download_url, output_path=video_path)

        from comfy_api.latest import InputImpl

        video = InputImpl.VideoFromFile(str(video_path))
        return (video,)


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
    "MediaHubImageToImage": MediaHubImageToImage,
    "MediaHubT2VSubmit": MediaHubT2VSubmit,
    "MediaHubT2VQueryStatus": MediaHubT2VQueryStatus,
    "MediaHubT2VRetrieveVideo": MediaHubT2VRetrieveVideo,
    "MediaHubAPIKey": MediaHubAPIKey,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "MediaHubTextToImage": "MediaHub Text to Image",
    "MediaHubImageToImage": "MediaHub Image to Image",
    "MediaHubT2VSubmit": "MediaHub T2V Submit",
    "MediaHubT2VQueryStatus": "MediaHub T2V Query Status",
    "MediaHubT2VRetrieveVideo": "MediaHub T2V Retrieve Video",
    "MediaHubAPIKey": "MediaHub API Key",
}
