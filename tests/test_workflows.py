import json
from pathlib import Path

import nodes


ROOT = Path(__file__).resolve().parents[1]


def test_every_api_fixture_has_a_user_workflow():
    fixtures = {path.name.replace("_prompt.json", "") for path in (ROOT / "tests/fixtures").glob("*_prompt.json")}
    examples = {path.name.replace("_preview.json", "") for path in (ROOT / "examples").glob("*_preview.json")}
    assert fixtures == examples
    assert len(fixtures) == 8


def test_user_workflow_widget_values_match_custom_node_contracts():
    for path in (ROOT / "examples").glob("*_preview.json"):
        workflow = json.loads(path.read_text())
        for item in workflow["nodes"]:
            cls = nodes.NODE_CLASS_MAPPINGS.get(item["type"])
            if cls is None:
                continue
            input_types = cls.INPUT_TYPES()
            widget_names = []
            for section in ("required", "optional"):
                for name, config in input_types.get(section, {}).items():
                    if not (len(config) > 1 and config[1].get("forceInput")):
                        widget_names.append(name)
            assert len(item["widgets_values"]) == len(widget_names), (
                path.name,
                item["type"],
                widget_names,
                item["widgets_values"],
            )


def test_all_provider_workflows_use_generic_execution_nodes():
    for path in (ROOT / "tests/fixtures").glob("*_prompt.json"):
        classes = {item["class_type"] for item in json.loads(path.read_text()).values()}
        if "image" in path.name:
            assert "MediaHubGenerateImage" in classes
        if "video" in path.name or "t2v" in path.name or "i2v" in path.name:
            assert {"MediaHubSubmitVideo", "MediaHubResolveVideo"} <= classes


def test_user_workflows_follow_three_region_layout():
    for path in (ROOT / "examples").glob("*_preview.json"):
        workflow = json.loads(path.read_text())
        groups = {group["title"]: group for group in workflow["groups"]}
        assert set(groups) == {"Inputs / 输入", "Provider Config / 配置", "Outputs / 输出"}

        by_type = {item["type"]: item for item in workflow["nodes"]}
        assert by_type["MediaHubAPIKey"]["pos"][0] < 500
        assert by_type["MediaHubAPIKey"]["size"][1] <= 90

        config = next(
            item
            for item in workflow["nodes"]
            if item["type"].endswith("Config")
        )
        assert 500 <= config["pos"][0] < 1050

        execution_types = {
            "MediaHubGenerateImage",
            "MediaHubSubmitVideo",
            "MediaHubResolveVideo",
            "PreviewImage",
            "SaveVideo",
        }
        execution_nodes = [
            item for item in workflow["nodes"] if item["type"] in execution_types
        ]
        assert execution_nodes
        assert all(item["pos"][0] >= 1050 for item in execution_nodes)
