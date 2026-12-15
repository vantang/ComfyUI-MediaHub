import json
import math
from pathlib import Path

import pytest
import torch

import nodes
from mediahub.core.contracts import MediaJob
from mediahub.providers.fliq import image, video
from mediahub.providers.fliq.common import FliqError, check_error


URL = "https://example.org/frame.png"


def values(fields):
    return {key: options[0] for key, options in fields.items()}


@pytest.mark.parametrize("model", image.options())
def test_t2i_for_every_model(model):
    fields = image.options()[model]
    request, = nodes.FliqT2IConfig().build(model=model, prompt="  sunrise ", **values(fields))
    assert request.provider == "Fliq"
    assert request.operation == "image.generate"
    assert request.payload["prompt"] == "sunrise"
    assert request.payload["model"] == model
    if model in image.SEEDREAM:
        assert request.payload["size"] == "2K"
        assert "n" not in request.payload
    elif model in image.BANANA:
        assert request.payload["resolution"] == "1K"
        assert "size" not in request.payload
    else:
        assert request.payload["size"] == "auto"
        assert "complexity" not in request.payload


@pytest.mark.parametrize("model", image.SEEDREAM)
def test_edit_references(model):
    tensor = torch.zeros((1, 16, 16, 3))
    request, = nodes.FliqI2IConfig().build(image=tensor, model=model, prompt="paint")
    assert request.payload["image"].startswith("data:image/jpeg;base64,")
    request, = nodes.FliqI2IConfig().build(image=tensor, image_urls=URL, model=model, prompt="paint")
    assert request.payload["image"][1] == URL
    with pytest.raises(ValueError):
        image.build_i2i(model=model, prompt="paint", images=[URL] * (image.SEEDREAM[model] + 1))


def test_image_options_and_results():
    payload = image.build_t2i(model=image.GPT[0], prompt="paint", size="custom",
                              custom_size="1024x1536", complexity="high", n=2)
    assert payload["complexity"] == "high" and payload["size"] == "1024x1536"
    result = image.image_result({"data": [{"url": URL}, {"url": URL}]}, "secret")
    assert result.sources == [("url", URL), ("url", URL)]
    assert result.urls == [URL, URL]
    for raw in ({"data": []}, {"data": [{}]}, {"data": [{"error": {"code": "blocked"}}]}):
        with pytest.raises(FliqError):
            image.image_result(raw, "secret")


@pytest.mark.parametrize("changes", [
    {"model": "unknown"}, {"prompt": " "}, {"size": "4K"},
    {"size": "custom", "custom_size": "0x20"},
    {"model": "gemini-3.1-flash-lite-image", "resolution": "2K"},
    {"model": image.GPT[1], "size": "auto", "n": 11},
])
def test_invalid_image_inputs(changes):
    args = dict(model="dola-seedream-5-5-261028", prompt="paint")
    with pytest.raises(ValueError):
        image.build_t2i(**{**args, **changes})


@pytest.mark.parametrize("model", video.options("t2v"))
def test_t2v_for_every_model(model):
    kwargs = values(video.options("t2v")[model])
    payload = video.build_t2v(model=model, prompt="waves", **kwargs)
    if model in video.SEEDANCE:
        assert payload.get("draft", False) == (model == video.DRAFT)
        assert payload["content"] == [{"type": "text", "text": "waves"}]
        assert payload["model"] == (video.SEED25 if model == video.DRAFT else model)
        assert "seconds" not in payload
    else:
        assert payload["seconds"] == kwargs["duration"]
        assert payload["aspect_ratio"] == kwargs["ratio"]
        assert "content" not in payload
        assert ("audio" in payload) == (model in video.VEO + video.WAN)


@pytest.mark.parametrize("model", video.options("i2v"))
def test_frame_modes(model):
    choices = video.options("i2v")[model]
    for mode in choices["mode"]:
        kwargs = values(choices)
        kwargs["mode"] = mode
        last = [URL] if mode == "first_last_frame" else []
        payload = video.build_i2v(model=model, prompt="waves", first=[URL], last=last, **kwargs)
        if model in video.SEEDANCE:
            assert payload["ratio"] == "adaptive"
            assert payload["content"][1]["role"] == "first_frame"
            if last:
                assert payload["content"][2]["role"] == "last_frame"
        else:
            assert payload["input_reference"] == URL
            assert ("last_frame" in payload) == bool(last)


@pytest.mark.parametrize("model", video.options("r2v"))
def test_video_references(model):
    kwargs = values(video.options("r2v")[model])
    payload = video.build_r2v(model=model, images=[URL], prompt="waves", **kwargs)
    if model in video.SEEDANCE:
        assert payload["content"][1]["role"] == "reference_image"
    else:
        assert payload["reference_images"] == [URL]


def test_video_validation():
    args = dict(model=video.MINI, resolution="720p", ratio="16:9", duration=5, prompt="waves")
    for change in ({"resolution": "1080p"}, {"duration": 16}, {"duration": 0},
                   {"ratio": "adaptive"}, {"model": video.FLASH, "duration": -1},
                   {"model": video.VEO[0]}, {"callback_url": "file:///etc"}):
        with pytest.raises(ValueError):
            video.build_t2v(**{**args, **change})
    with pytest.raises(ValueError):
        video.build_r2v(images=[], audio_urls=URL, **args)
    with pytest.raises(ValueError):
        video.build_r2v(images=[URL] * 9, audio_urls=URL, video_urls="\n".join([URL] * 3), **args)
    with pytest.raises(ValueError):
        video.build_i2v(mode="first_last_frame", first=[URL], last=[], **{**args, "ratio": "adaptive"})
    with pytest.raises(ValueError):
        nodes.FliqI2VConfig().build(first_frame_url="not a url", mode="first_frame", **args)


def test_happywan_edit():
    args = dict(model="happywan", resolution="720p", ratio="adaptive", duration=-1,
                prompt="snow", images=[], task="edit", video_urls=URL)
    payload = video.build_r2v(**args)
    assert payload["omni_reference_task_type"] == "edit"
    assert payload["reference_videos"] == [URL]
    for change in ({"video_urls": ""}, {"ratio": "16:9"}, {"duration": 5}):
        with pytest.raises(ValueError):
            video.build_r2v(**{**args, **change})


def test_video_lifecycle():
    for status in ("queued", "running", "in_progress"):
        assert video.state({"status": status}) == "pending"
    for status in ("cancelled", "expired", "failed"):
        assert video.state({"status": status}) == "failed"
    for status in ("completed", "succeeded"):
        assert video.state({"status": status}) == "completed"
    with pytest.raises(FliqError):
        video.state({})
    for model, data in [(video.FAST, {"content": {"video_url": URL}}), ("happywan", {"url": URL})]:
        job = MediaJob("Fliq", "video.resolve", "id", {"model": model})
        assert video.final_url("", job, data) == URL
        with pytest.raises(FliqError):
            video.final_url("", job, {"url": "file:///video.mp4"})


@pytest.mark.parametrize("status", [200, 401, 403, 429, 503])
def test_provider_error_redaction(status):
    with pytest.raises(FliqError, match="AuthenticationError") as exc:
        check_error({"error": {"code": "AuthenticationError", "message": "key private-value"}},
                    "private-value", status)
    assert "private-value" not in str(exc.value)


@pytest.mark.parametrize("path", sorted((Path(__file__).parent.parent / "examples").glob("fliq*.json")))
def test_example_widget_order_and_empty_credentials(path):
    flow = json.loads(path.read_text())
    item = next(node for node in flow["nodes"] if node["type"].startswith("Fliq"))
    cls = nodes.NODE_CLASS_MAPPINGS[item["type"]]
    assert cls.CATEGORY.startswith("MediaHub/Provider/Fliq/")
    schema = cls.INPUT_TYPES()
    widgets = [name for section in schema.values() for name, field in section.items()
               if len(field) < 2 or not field[1].get("forceInput")]
    kwargs = dict(zip(widgets, item["widgets_values"], strict=True))
    for source in item["inputs"]:
        if source["type"] == "IMAGE" and source["link"]:
            kwargs[source["name"]] = torch.zeros((1, 16, 16, 3))
    request, = cls().build(prompt="sunrise", **kwargs)
    assert "api_key" not in json.dumps(request.to_dict())
    execution = nodes.MediaHubGenerateImage if request.operation == "image.generate" else nodes.MediaHubSubmitVideo
    assert math.isnan(execution.IS_CHANGED())
    with pytest.raises(ValueError, match="Fliq API key"):
        getattr(execution(), execution.FUNCTION)("", request)
