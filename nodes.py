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
        build_i2v_payload,
        build_payload,
        build_t2v_payload,
        download_video_to_file,
        generate_minimax_cn_images,
        query_t2v_task,
        retrieve_video_download_url,
        submit_i2v_task,
        submit_t2v_task,
    )
else:
    from mediahub.images import (
        image_sources_to_tensor_batch,
        image_tensor_to_base64_data_url,
    )
    from mediahub.minimax_cn import (
        build_i2i_payload,
        build_i2v_payload,
        build_payload,
        build_t2v_payload,
        download_video_to_file,
        generate_minimax_cn_images,
        query_t2v_task,
        retrieve_video_download_url,
        submit_i2v_task,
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


class MediaHubVideoQueryStatus:
    """Poll a video generation task until it completes. Outputs file_id on success."""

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
                    f"Video task {task_id} failed: {last_raw}"
                )
            time.sleep(poll_interval)
        else:
            from mediahub.minimax_cn import MiniMaxCNAPIError

            raise MiniMaxCNAPIError(
                f"Video task {task_id} timed out after {max_wait}s"
            )

        file_id = last_raw.get("file_id", "")
        if not file_id:
            from mediahub.minimax_cn import MiniMaxCNAPIError

            raise MiniMaxCNAPIError(
                f"Video task {task_id} succeeded but no file_id was returned"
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


class MediaHubRetrieveVideo:
    """Download a completed video and output a standard VIDEO object.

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

        output_dir = Path(tempfile.mkdtemp(prefix="mediahub_video_"))
        video_path = output_dir / f"video_{file_id}.mp4"
        download_video_to_file(url=download_url, output_path=video_path)

        from comfy_api.latest import InputImpl

        video = InputImpl.VideoFromFile(str(video_path))
        return (video,)


class MediaHubI2VSubmit:
    """Submit an image-to-video generation task to a cloud provider.

    Supports three modes:
    - I2V: single first-frame image → video
    - FL2V: first-frame + last-frame images → video
    - S2V: subject reference image + prompt → video
    """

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
                "mode": (["i2v", "fl2v", "s2v"],),
                "prompt": (
                    "STRING",
                    {
                        "forceInput": True,
                    },
                ),
                "model": (
                    [
                        "MiniMax-Hailuo-2.3",
                        "MiniMax-Hailuo-2.3-Fast",
                        "MiniMax-Hailuo-02",
                        "I2V-01-Director",
                        "I2V-01-live",
                        "I2V-01",
                        "S2V-01",
                    ],
                ),
                "resolution": (["768P", "1080P"],),
                "duration": ([6, 10],),
                "prompt_optimizer": ("BOOLEAN", {"default": True}),
                "fast_pretreatment": ("BOOLEAN", {"default": False}),
                "aigc_watermark": ("BOOLEAN", {"default": False}),
            },
            "optional": {
                "first_frame_image": (
                    "IMAGE",
                    {
                        "forceInput": True,
                    },
                ),
                "last_frame_image": (
                    "IMAGE",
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
            },
        }

    RETURN_TYPES = ("STRING", "STRING", "STRING")
    RETURN_NAMES = ("provider", "task_id", "raw_json")
    FUNCTION = "submit"
    CATEGORY = "MediaHub/Video"
    DESCRIPTION = "Submit an image-to-video generation task (I2V, FL2V, or S2V)."

    @classmethod
    def IS_CHANGED(cls, **kwargs):
        return float("NaN")

    def submit(
        self,
        provider: str,
        api_key: str,
        mode: str,
        prompt: str,
        model: str,
        resolution: str,
        duration: int,
        prompt_optimizer: bool,
        fast_pretreatment: bool,
        aigc_watermark: bool,
        first_frame_image: torch.Tensor | None = None,
        last_frame_image: torch.Tensor | None = None,
        subject_image: torch.Tensor | None = None,
    ):
        if provider != "MiniMax CN":
            raise ValueError(f"Unsupported provider: {provider}")

        # Convert images to base64 data URLs as needed by mode
        first_frame_data_url = ""
        last_frame_data_url = ""
        subject_image_data_urls: list[str] = []

        if mode in ("i2v", "fl2v"):
            if first_frame_image is None:
                raise ValueError(
                    "first_frame_image is required for I2V and FL2V modes"
                )
            data_urls = image_tensor_to_base64_data_url(first_frame_image)
            first_frame_data_url = data_urls[0]

        if mode == "fl2v":
            if last_frame_image is None:
                raise ValueError(
                    "last_frame_image is required for FL2V mode"
                )
            data_urls = image_tensor_to_base64_data_url(last_frame_image)
            last_frame_data_url = data_urls[0]

        if mode == "s2v":
            if subject_image is None:
                raise ValueError(
                    "subject_image is required for S2V mode"
                )
            subject_image_data_urls = image_tensor_to_base64_data_url(subject_image)

        payload = build_i2v_payload(
            mode=mode,
            model=model,
            prompt=prompt,
            first_frame_data_url=first_frame_data_url,
            last_frame_data_url=last_frame_data_url,
            subject_image_data_urls=subject_image_data_urls,
            resolution=resolution,
            duration=duration,
            prompt_optimizer=prompt_optimizer,
            fast_pretreatment=fast_pretreatment,
            aigc_watermark=aigc_watermark,
        )
        task_id = submit_i2v_task(api_key=api_key, payload=payload)
        raw_json = json.dumps(
            {"task_id": task_id}, ensure_ascii=False, indent=2
        )
        return (provider, task_id, raw_json)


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
    "MediaHubVideoQueryStatus": MediaHubVideoQueryStatus,
    "MediaHubRetrieveVideo": MediaHubRetrieveVideo,
    # Legacy aliases for backward-compatible workflow loading
    "MediaHubT2VQueryStatus": MediaHubVideoQueryStatus,
    "MediaHubT2VRetrieveVideo": MediaHubRetrieveVideo,
    "MediaHubI2VSubmit": MediaHubI2VSubmit,
    "MediaHubAPIKey": MediaHubAPIKey,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "MediaHubTextToImage": "MediaHub Text to Image",
    "MediaHubImageToImage": "MediaHub Image to Image",
    "MediaHubT2VSubmit": "MediaHub T2V Submit",
    "MediaHubVideoQueryStatus": "MediaHub Video Query Status",
    "MediaHubRetrieveVideo": "MediaHub Retrieve Video",
    # Legacy aliases
    "MediaHubT2VQueryStatus": "MediaHub Video Query Status",
    "MediaHubT2VRetrieveVideo": "MediaHub Retrieve Video",
    "MediaHubI2VSubmit": "MediaHub I2V Submit",
    "MediaHubAPIKey": "MediaHub API Key",
}
