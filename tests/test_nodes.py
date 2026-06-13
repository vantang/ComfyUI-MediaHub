import json
import math
import subprocess
import sys
from pathlib import Path

import torch

import nodes


def test_node_contract_exposes_minimax_provider_and_preview_compatible_output():
    input_types = nodes.MediaHubTextToImage.INPUT_TYPES()

    assert input_types["required"]["provider"][0] == ["MiniMax CN"]
    assert "extra_params" not in input_types["required"]
    assert input_types["required"]["prompt"][1]["forceInput"] is True
    assert input_types["required"]["api_key"][1]["forceInput"] is True
    assert input_types["required"]["use_seed"][1]["default"] is False
    assert input_types["required"]["seed"][1]["control_after_generate"] is False
    assert input_types["required"]["n"][1]["max"] == 9
    assert nodes.MediaHubTextToImage.RETURN_TYPES == ("IMAGE", "STRING", "STRING")
    assert nodes.MediaHubTextToImage.RETURN_NAMES == (
        "image",
        "image_urls",
        "raw_json",
    )


def test_node_disables_comfyui_cache_when_seed_is_not_sent():
    assert math.isnan(nodes.MediaHubTextToImage.IS_CHANGED(use_seed=False))
    assert nodes.MediaHubTextToImage.IS_CHANGED(use_seed=True) is False


def test_node_generates_image_through_minimax(monkeypatch):
    raw = {
        "data": {
            "image_urls": [
                "https://example.com/one.png",
                "https://example.com/two.png",
            ]
        },
        "base_resp": {"status_code": 0, "status_msg": "success"},
    }
    tensor = torch.zeros((2, 2, 3, 3), dtype=torch.float32)
    captured = {}

    def fake_generate_images(api_key, payload):
        captured.update(api_key=api_key, payload=payload)
        return [
            ("url", "https://example.com/one.png"),
            ("url", "https://example.com/two.png"),
        ], raw

    monkeypatch.setattr(nodes, "generate_minimax_cn_images", fake_generate_images)
    monkeypatch.setattr(nodes, "image_sources_to_tensor_batch", lambda sources: tensor)

    result = nodes.MediaHubTextToImage().generate(
        provider="MiniMax CN",
        api_key="secret",
        prompt="a cat",
        model="image-01",
        size_mode="custom",
        aspect_ratio="1:1",
        width=1024,
        height=768,
        use_seed=True,
        seed=123,
        n=2,
        response_format="url",
        prompt_optimizer=True,
        aigc_watermark=False,
        style_type="漫画",
        style_weight=0.8,
        use_style=False,
    )

    assert result[0] is tensor
    assert result[1] == json.dumps(raw["data"]["image_urls"], ensure_ascii=False)
    assert json.loads(result[2]) == raw
    assert captured["api_key"] == "secret"
    assert captured["payload"]["prompt_optimizer"] is True
    assert captured["payload"]["width"] == 1024


def test_api_key_node_returns_connectable_string():
    input_types = nodes.MediaHubAPIKey.INPUT_TYPES()

    assert input_types["required"]["api_key"][1]["password"] is True
    assert nodes.MediaHubAPIKey.RETURN_TYPES == ("STRING",)
    assert nodes.MediaHubAPIKey().get_api_key("secret") == ("secret",)


def test_node_rejects_unsupported_provider():
    try:
        nodes.MediaHubTextToImage().generate(
            provider="Other",
            api_key="secret",
            prompt="a cat",
            model="image-01",
            size_mode="aspect_ratio",
            aspect_ratio="1:1",
            width=1024,
            height=1024,
            use_seed=True,
            seed=123,
            n=1,
            response_format="url",
            prompt_optimizer=False,
            aigc_watermark=False,
            style_type="漫画",
            style_weight=0.8,
            use_style=False,
        )
    except ValueError as exc:
        assert "Unsupported provider" in str(exc)
    else:
        raise AssertionError("Expected unsupported provider to be rejected")


def test_plugin_loads_as_isolated_comfyui_package(tmp_path):
    plugin_root = Path(__file__).resolve().parents[1]
    script = f"""
import importlib.util
import sys
spec = importlib.util.spec_from_file_location(
    "comfyui_mediahub_test",
    {str(plugin_root / "__init__.py")!r},
    submodule_search_locations=[{str(plugin_root)!r}],
)
module = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = module
spec.loader.exec_module(module)
assert "MediaHubTextToImage" in module.NODE_CLASS_MAPPINGS
assert "MediaHubAPIKey" in module.NODE_CLASS_MAPPINGS
assert "MediaHubText" not in module.NODE_CLASS_MAPPINGS
"""

    result = subprocess.run(
        [sys.executable, "-c", script],
        cwd=tmp_path,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stderr


def test_frontend_extension_is_exported_and_has_dynamic_controls():
    plugin_root = Path(__file__).resolve().parents[1]
    source = (plugin_root / "js" / "mediahub.js").read_text()

    assert 'name: "ComfyUI.MediaHub"' in source
    assert "updateMiniMaxCNWidgets" in source
    assert "scheduleMiniMaxCNWidgetUpdate" in source
    assert "onConfigure" in source
    assert "Show API Key" in source
    assert "Hide API Key" in source
    assert "MiniMax CN" in source
    assert "widget.hidden" not in source
    assert 'widget.type = visible ? widget.mediaHubOriginalType : "hidden"' in source
    assert "widget.mediaHubOriginalDraw" in source
    assert "serializeValue" in source
    assert 'input.type = "password"' in source
    assert "addDOMWidget" in source
    assert "node.size[1] = node.computeSize()[1]" in source


def test_example_workflow_widget_values_match_t2i_widget_contract():
    plugin_root = Path(__file__).resolve().parents[1]
    workflow = json.loads(
        (plugin_root / "examples" / "minimax_cn_t2i_preview.json").read_text()
    )
    t2i = next(node for node in workflow["nodes"] if node["type"] == "MediaHubTextToImage")
    required = nodes.MediaHubTextToImage.INPUT_TYPES()["required"]
    widget_names = [
        name
        for name, config in required.items()
        if not (len(config) > 1 and config[1].get("forceInput"))
    ]

    assert widget_names == [
        "provider",
        "model",
        "size_mode",
        "aspect_ratio",
        "width",
        "height",
        "use_seed",
        "seed",
        "n",
        "response_format",
        "prompt_optimizer",
        "aigc_watermark",
        "use_style",
        "style_type",
        "style_weight",
    ]
    assert len(t2i["widgets_values"]) == len(widget_names)
    assert dict(zip(widget_names, t2i["widgets_values"])) == {
        "provider": "MiniMax CN",
        "model": "image-01",
        "size_mode": "aspect_ratio",
        "aspect_ratio": "16:9",
        "width": 1024,
        "height": 1024,
        "use_seed": False,
        "seed": 42,
        "n": 1,
        "response_format": "url",
        "prompt_optimizer": True,
        "aigc_watermark": False,
        "use_style": False,
        "style_type": "漫画",
        "style_weight": 0.8,
    }
    text = next(
        node for node in workflow["nodes"] if node["type"] == "PrimitiveStringMultiline"
    )
    assert text["widgets_values"] == [
        "A cinematic photograph of a futuristic media studio"
    ]
    prompt_input = next(item for item in t2i["inputs"] if item["name"] == "prompt")
    assert prompt_input["link"] is not None


def test_t2i_node_exposes_every_documented_minimax_cn_parameter():
    required = nodes.MediaHubTextToImage.INPUT_TYPES()["required"]

    assert set(required) == {
        "provider",
        "api_key",
        "prompt",
        "model",
        "size_mode",
        "aspect_ratio",
        "width",
        "height",
        "use_seed",
        "seed",
        "n",
        "response_format",
        "prompt_optimizer",
        "aigc_watermark",
        "use_style",
        "style_type",
        "style_weight",
    }


def test_api_example_has_every_required_t2i_input():
    plugin_root = Path(__file__).resolve().parents[1]
    api_workflow = json.loads(
        (plugin_root / "tests" / "fixtures" / "minimax_cn_t2i_prompt.json").read_text()
    )
    required_names = set(nodes.MediaHubTextToImage.INPUT_TYPES()["required"])
    t2i = next(
        node
        for node in api_workflow.values()
        if node["class_type"] == "MediaHubTextToImage"
    )

    assert set(t2i["inputs"]) == required_names


# --- MediaHubImageToImage (I2I) ---


def test_i2i_node_contract_exposes_correct_inputs_and_outputs():
    input_types = nodes.MediaHubImageToImage.INPUT_TYPES()
    required = input_types["required"]

    assert required["provider"][0] == ["MiniMax CN"]
    assert required["api_key"][1]["forceInput"] is True
    assert required["prompt"][1]["forceInput"] is True
    assert required["subject_image"][0] == "IMAGE"
    assert required["subject_image"][1]["forceInput"] is True
    assert required["model"][0] == ["image-01", "image-01-live"]
    assert required["use_seed"][1]["default"] is False
    assert required["seed"][1]["control_after_generate"] is False
    assert nodes.MediaHubImageToImage.RETURN_TYPES == ("IMAGE", "STRING", "STRING")
    assert nodes.MediaHubImageToImage.RETURN_NAMES == (
        "image",
        "image_urls",
        "raw_json",
    )


def test_i2i_node_disables_cache_when_seed_not_sent():
    assert math.isnan(nodes.MediaHubImageToImage.IS_CHANGED(use_seed=False))
    assert nodes.MediaHubImageToImage.IS_CHANGED(use_seed=True) is False


def test_i2i_node_generates_image_through_minimax(monkeypatch):
    raw = {
        "data": {"image_urls": ["https://example.com/out.png"]},
        "base_resp": {"status_code": 0, "status_msg": "success"},
    }
    tensor = torch.zeros((1, 2, 3, 3), dtype=torch.float32)
    captured = {}

    def fake_generate(api_key, payload):
        captured.update(api_key=api_key, payload=payload)
        return [("url", "https://example.com/out.png")], raw

    monkeypatch.setattr(nodes, "generate_minimax_cn_images", fake_generate)
    monkeypatch.setattr(nodes, "image_sources_to_tensor_batch", lambda sources: tensor)

    subject = torch.zeros((1, 4, 4, 3), dtype=torch.float32)
    result = nodes.MediaHubImageToImage().generate(
        provider="MiniMax CN",
        api_key="secret",
        prompt="a portrait",
        subject_image=subject,
        model="image-01",
        aspect_ratio="1:1",
        width=1024,
        height=1024,
        use_seed=True,
        seed=42,
        n=1,
        response_format="url",
        prompt_optimizer=False,
        aigc_watermark=False,
        use_style=False,
        style_type="漫画",
        style_weight=0.8,
    )

    assert result[0] is tensor
    assert json.loads(result[1]) == ["https://example.com/out.png"]
    assert json.loads(result[2]) == raw
    assert captured["api_key"] == "secret"
    subject_refs = captured["payload"]["subject_reference"]
    assert len(subject_refs) == 1
    assert subject_refs[0]["type"] == "character"
    assert subject_refs[0]["image_file"].startswith("data:image/jpeg;base64,")


def test_i2i_node_rejects_unsupported_provider():
    subject = torch.zeros((1, 2, 2, 3), dtype=torch.float32)
    try:
        nodes.MediaHubImageToImage().generate(
            provider="Other",
            api_key="key",
            prompt="test",
            subject_image=subject,
            model="image-01",
            aspect_ratio="1:1",
            width=1024,
            height=1024,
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
    except ValueError as exc:
        assert "Unsupported provider" in str(exc)
    else:
        raise AssertionError("Expected unsupported provider to be rejected")


def test_i2i_node_included_in_node_class_mappings():
    assert "MediaHubImageToImage" in nodes.NODE_CLASS_MAPPINGS
    assert nodes.NODE_CLASS_MAPPINGS["MediaHubImageToImage"] is nodes.MediaHubImageToImage
    assert nodes.NODE_DISPLAY_NAME_MAPPINGS["MediaHubImageToImage"] == "MediaHub Image to Image"


def test_i2i_node_exposes_every_documented_parameter():
    required = nodes.MediaHubImageToImage.INPUT_TYPES()["required"]

    assert set(required) == {
        "provider",
        "api_key",
        "prompt",
        "subject_image",
        "model",
        "aspect_ratio",
        "width",
        "height",
        "use_seed",
        "seed",
        "n",
        "response_format",
        "prompt_optimizer",
        "aigc_watermark",
        "use_style",
        "style_type",
        "style_weight",
    }


def test_plugin_loads_with_i2i_node(tmp_path):
    plugin_root = Path(__file__).resolve().parents[1]
    script = f"""
import importlib.util
import sys
spec = importlib.util.spec_from_file_location(
    "comfyui_mediahub_test",
    {str(plugin_root / "__init__.py")!r},
    submodule_search_locations=[{str(plugin_root)!r}],
)
module = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = module
spec.loader.exec_module(module)
assert "MediaHubTextToImage" in module.NODE_CLASS_MAPPINGS
assert "MediaHubImageToImage" in module.NODE_CLASS_MAPPINGS
assert "MediaHubAPIKey" in module.NODE_CLASS_MAPPINGS
"""

    result = subprocess.run(
        [sys.executable, "-c", script],
        cwd=tmp_path,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stderr


def test_frontend_extension_handles_i2i_node():
    plugin_root = Path(__file__).resolve().parents[1]
    source = (plugin_root / "js" / "mediahub.js").read_text()

    assert "updateI2IWidgets" in source
    assert "MediaHubImageToImage" in source
    assert 'widget.hidden' not in source


def test_i2i_example_workflow_widget_values_match_contract():
    plugin_root = Path(__file__).resolve().parents[1]
    workflow = json.loads(
        (plugin_root / "examples" / "minimax_cn_i2i_preview.json").read_text()
    )
    i2i = next(node for node in workflow["nodes"] if node["type"] == "MediaHubImageToImage")
    required = nodes.MediaHubImageToImage.INPUT_TYPES()["required"]
    widget_names = [
        name
        for name, config in required.items()
        if not (len(config) > 1 and config[1].get("forceInput"))
    ]

    assert widget_names == [
        "provider",
        "model",
        "aspect_ratio",
        "width",
        "height",
        "use_seed",
        "seed",
        "n",
        "response_format",
        "prompt_optimizer",
        "aigc_watermark",
        "use_style",
        "style_type",
        "style_weight",
    ]
    assert len(i2i["widgets_values"]) == len(widget_names)
    assert dict(zip(widget_names, i2i["widgets_values"])) == {
        "provider": "MiniMax CN",
        "model": "image-01",
        "aspect_ratio": "16:9",
        "width": 1024,
        "height": 1024,
        "use_seed": False,
        "seed": 42,
        "n": 1,
        "response_format": "url",
        "prompt_optimizer": False,
        "aigc_watermark": False,
        "use_style": False,
        "style_type": "漫画",
        "style_weight": 0.8,
    }
    prompt_input = next(item for item in i2i["inputs"] if item["name"] == "prompt")
    assert prompt_input["link"] is not None
    subject_input = next(item for item in i2i["inputs"] if item["name"] == "subject_image")
    assert subject_input["link"] is not None


def test_i2i_api_fixture_has_every_required_input():
    plugin_root = Path(__file__).resolve().parents[1]
    api_workflow = json.loads(
        (plugin_root / "tests" / "fixtures" / "minimax_cn_i2i_prompt.json").read_text()
    )
    required_names = set(nodes.MediaHubImageToImage.INPUT_TYPES()["required"])
    i2i = next(
        node
        for node in api_workflow.values()
        if node["class_type"] == "MediaHubImageToImage"
    )

    assert set(i2i["inputs"]) == required_names


# --- MediaHubT2VSubmit ---


def test_t2v_submit_contract():
    input_types = nodes.MediaHubT2VSubmit.INPUT_TYPES()
    required = input_types["required"]

    assert required["provider"][0] == ["MiniMax CN"]
    assert required["api_key"][1]["forceInput"] is True
    assert required["prompt"][1]["forceInput"] is True
    assert required["model"][0] == [
        "MiniMax-Hailuo-2.3",
        "MiniMax-Hailuo-02",
        "T2V-01-Director",
        "T2V-01",
    ]
    assert required["resolution"][0] == ["768P", "1080P"]
    assert required["duration"][0] == [6, 10]
    assert required["prompt_optimizer"][1]["default"] is True
    assert required["fast_pretreatment"][1]["default"] is False
    assert required["aigc_watermark"][1]["default"] is False
    assert nodes.MediaHubT2VSubmit.RETURN_TYPES == ("STRING", "STRING", "STRING")
    assert nodes.MediaHubT2VSubmit.RETURN_NAMES == ("provider", "task_id", "raw_json")


def test_t2v_submit_exposes_every_parameter():
    required = nodes.MediaHubT2VSubmit.INPUT_TYPES()["required"]

    assert set(required) == {
        "provider",
        "api_key",
        "prompt",
        "model",
        "resolution",
        "duration",
        "prompt_optimizer",
        "fast_pretreatment",
        "aigc_watermark",
    }


def test_t2v_submit_bypasses_cache():
    assert math.isnan(nodes.MediaHubT2VSubmit.IS_CHANGED())


def test_t2v_submit_calls_api(monkeypatch):
    captured = {}

    def fake_submit(api_key, payload):
        captured.update(api_key=api_key, payload=payload)
        return "task-999"

    monkeypatch.setattr(nodes, "submit_t2v_task", fake_submit)

    result = nodes.MediaHubT2VSubmit().submit(
        provider="MiniMax CN",
        api_key="secret",
        prompt="a cat walking",
        model="MiniMax-Hailuo-2.3",
        resolution="768P",
        duration=6,
        prompt_optimizer=True,
        fast_pretreatment=False,
        aigc_watermark=False,
    )

    assert result[0] == "MiniMax CN"
    assert result[1] == "task-999"
    assert json.loads(result[2]) == {"task_id": "task-999"}
    assert captured["api_key"] == "secret"
    assert captured["payload"]["model"] == "MiniMax-Hailuo-2.3"


def test_t2v_submit_rejects_unsupported_provider():
    try:
        nodes.MediaHubT2VSubmit().submit(
            provider="Other",
            api_key="key",
            prompt="test",
            model="MiniMax-Hailuo-2.3",
            resolution="768P",
            duration=6,
            prompt_optimizer=True,
            fast_pretreatment=False,
            aigc_watermark=False,
        )
    except ValueError as exc:
        assert "Unsupported provider" in str(exc)
    else:
        raise AssertionError("Expected unsupported provider to be rejected")


# --- MediaHubT2VQueryStatus ---


def test_t2v_query_contract():
    input_types = nodes.MediaHubT2VQueryStatus.INPUT_TYPES()
    required = input_types["required"]

    assert required["provider"][0] == "STRING"
    assert required["provider"][1]["forceInput"] is True
    assert required["api_key"][1]["forceInput"] is True
    assert required["task_id"][1]["forceInput"] is True
    assert nodes.MediaHubT2VQueryStatus.RETURN_TYPES == ("STRING", "STRING", "STRING")
    assert nodes.MediaHubT2VQueryStatus.RETURN_NAMES == (
        "file_id",
        "video_info",
        "raw_json",
    )


def test_t2v_query_exposes_every_parameter():
    required = nodes.MediaHubT2VQueryStatus.INPUT_TYPES()["required"]

    assert set(required) == {"provider", "api_key", "task_id"}
    assert required["provider"][1]["forceInput"] is True


def test_t2v_query_returns_file_id_on_success(monkeypatch):
    query_response = {
        "task_id": "task-1",
        "status": "Success",
        "file_id": "file-1",
        "video_width": 1920,
        "video_height": 1080,
        "base_resp": {"status_code": 0, "status_msg": "success"},
    }

    def fake_query(api_key, task_id):
        return query_response

    monkeypatch.setattr(nodes, "query_t2v_task", fake_query)

    result = nodes.MediaHubT2VQueryStatus().query(
        provider="MiniMax CN",
        api_key="secret",
        task_id="task-1",
    )

    file_id, video_info, raw_json = result
    assert file_id == "file-1"
    info = json.loads(video_info)
    assert info["video_width"] == 1920
    assert info["video_height"] == 1080
    assert json.loads(raw_json) == query_response


def test_t2v_query_rejects_unsupported_provider():
    try:
        nodes.MediaHubT2VQueryStatus().query(
            provider="Other",
            api_key="key",
            task_id="task-1",
        )
    except ValueError as exc:
        assert "Unsupported provider" in str(exc)
    else:
        raise AssertionError("Expected unsupported provider to be rejected")


# --- MediaHubT2VRetrieveVideo ---


def test_t2v_retrieve_contract():
    input_types = nodes.MediaHubT2VRetrieveVideo.INPUT_TYPES()
    required = input_types["required"]

    assert required["provider"][0] == "STRING"
    assert required["provider"][1]["forceInput"] is True
    assert required["api_key"][1]["forceInput"] is True
    assert required["file_id"][1]["forceInput"] is True
    assert nodes.MediaHubT2VRetrieveVideo.RETURN_TYPES == ("VIDEO",)
    assert nodes.MediaHubT2VRetrieveVideo.RETURN_NAMES == ("video",)


def test_t2v_retrieve_exposes_every_parameter():
    required = nodes.MediaHubT2VRetrieveVideo.INPUT_TYPES()["required"]

    assert set(required) == {"provider", "api_key", "file_id"}


def test_t2v_retrieve_downloads_and_wraps_video(monkeypatch, tmp_path):
    import sys
    from unittest.mock import MagicMock

    fake_url = "https://cdn.example.com/video.mp4"
    fake_video = object()

    def fake_retrieve_url(api_key, file_id):
        return fake_url

    downloaded = {}

    def fake_download(url, output_path):
        downloaded.update(url=url, path=str(output_path))
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(b"fake-video")
        return output_path

    def fake_video_from_file(path):
        return fake_video

    # Mock comfy_api.latest since it's only available in ComfyUI runtime
    mock_latest = MagicMock()
    mock_latest.InputImpl.VideoFromFile = fake_video_from_file
    monkeypatch.setitem(sys.modules, "comfy_api", MagicMock())
    monkeypatch.setitem(sys.modules, "comfy_api.latest", mock_latest)

    monkeypatch.setattr(nodes, "retrieve_video_download_url", fake_retrieve_url)
    monkeypatch.setattr(nodes, "download_video_to_file", fake_download)

    result = nodes.MediaHubT2VRetrieveVideo().retrieve(
        provider="MiniMax CN",
        api_key="secret",
        file_id="file-123",
    )

    assert result[0] is fake_video
    assert downloaded["url"] == fake_url


def test_t2v_retrieve_rejects_unsupported_provider():
    try:
        nodes.MediaHubT2VRetrieveVideo().retrieve(
            provider="Other",
            api_key="key",
            file_id="file-1",
        )
    except ValueError as exc:
        assert "Unsupported provider" in str(exc)
    else:
        raise AssertionError("Expected unsupported provider to be rejected")


# --- T2V pipeline registration and frontend ---


def test_t2v_nodes_included_in_mappings():
    assert "MediaHubT2VSubmit" in nodes.NODE_CLASS_MAPPINGS
    assert "MediaHubT2VQueryStatus" in nodes.NODE_CLASS_MAPPINGS
    assert "MediaHubT2VRetrieveVideo" in nodes.NODE_CLASS_MAPPINGS
    assert (
        nodes.NODE_DISPLAY_NAME_MAPPINGS["MediaHubT2VSubmit"]
        == "MediaHub T2V Submit"
    )
    assert (
        nodes.NODE_DISPLAY_NAME_MAPPINGS["MediaHubT2VQueryStatus"]
        == "MediaHub T2V Query Status"
    )
    assert (
        nodes.NODE_DISPLAY_NAME_MAPPINGS["MediaHubT2VRetrieveVideo"]
        == "MediaHub T2V Retrieve Video"
    )


def test_t2v_api_fixture_has_all_pipeline_nodes():
    plugin_root = Path(__file__).resolve().parents[1]
    api_workflow = json.loads(
        (plugin_root / "tests" / "fixtures" / "minimax_cn_t2v_prompt.json").read_text()
    )
    submit = next(
        node
        for node in api_workflow.values()
        if node["class_type"] == "MediaHubT2VSubmit"
    )
    required_names = set(nodes.MediaHubT2VSubmit.INPUT_TYPES()["required"])
    assert set(submit["inputs"]) == required_names

    query = next(
        node
        for node in api_workflow.values()
        if node["class_type"] == "MediaHubT2VQueryStatus"
    )
    assert "task_id" in query["inputs"]

    retrieve = next(
        node
        for node in api_workflow.values()
        if node["class_type"] == "MediaHubT2VRetrieveVideo"
    )
    assert "file_id" in retrieve["inputs"]




def test_t2v_example_workflow_widget_values_match_contract():
    plugin_root = Path(__file__).resolve().parents[1]
    workflow = json.loads(
        (plugin_root / "examples" / "minimax_cn_t2v_preview.json").read_text()
    )
    submit = next(
        node for node in workflow["nodes"] if node["type"] == "MediaHubT2VSubmit"
    )
    required = nodes.MediaHubT2VSubmit.INPUT_TYPES()["required"]
    widget_names = [
        name
        for name, config in required.items()
        if not (len(config) > 1 and config[1].get("forceInput"))
    ]

    assert widget_names == [
        "provider",
        "model",
        "resolution",
        "duration",
        "prompt_optimizer",
        "fast_pretreatment",
        "aigc_watermark",
    ]
    assert len(submit["widgets_values"]) == len(widget_names)
    assert dict(zip(widget_names, submit["widgets_values"])) == {
        "provider": "MiniMax CN",
        "model": "MiniMax-Hailuo-2.3",
        "resolution": "768P",
        "duration": 6,
        "prompt_optimizer": True,
        "fast_pretreatment": False,
        "aigc_watermark": False,
    }
    prompt_input = next(
        item for item in submit["inputs"] if item["name"] == "prompt"
    )
    assert prompt_input["link"] is not None


def test_plugin_loads_with_t2v_nodes(tmp_path):
    plugin_root = Path(__file__).resolve().parents[1]
    script = f"""
import importlib.util
import sys
spec = importlib.util.spec_from_file_location(
    "comfyui_mediahub_test",
    {str(plugin_root / "__init__.py")!r},
    submodule_search_locations=[{str(plugin_root)!r}],
)
module = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = module
spec.loader.exec_module(module)
assert "MediaHubTextToImage" in module.NODE_CLASS_MAPPINGS
assert "MediaHubImageToImage" in module.NODE_CLASS_MAPPINGS
assert "MediaHubT2VSubmit" in module.NODE_CLASS_MAPPINGS
assert "MediaHubT2VQueryStatus" in module.NODE_CLASS_MAPPINGS
assert "MediaHubT2VRetrieveVideo" in module.NODE_CLASS_MAPPINGS
assert "MediaHubAPIKey" in module.NODE_CLASS_MAPPINGS
"""

    result = subprocess.run(
        [sys.executable, "-c", script],
        cwd=tmp_path,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stderr


def test_frontend_extension_handles_t2v_submit_node():
    plugin_root = Path(__file__).resolve().parents[1]
    source = (plugin_root / "js" / "mediahub.js").read_text()

    assert "updateT2VWidgets" in source
    assert "scheduleT2VWidgetUpdate" in source
    assert "MediaHubT2VSubmit" in source
    assert "T2V_MODEL_RESOLUTIONS" in source
    assert "T2V_DURATIONS" in source
    assert "T2V_FAST_PRETREATMENT_MODELS" in source
    assert 'widget.hidden' not in source
