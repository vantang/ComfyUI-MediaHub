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
