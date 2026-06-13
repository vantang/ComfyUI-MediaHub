import ast
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def imports(path):
    tree = ast.parse(path.read_text())
    values = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            values.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            values.append(node.module or "")
    return values


def test_nodes_do_not_import_concrete_provider_modules():
    assert not any("mediahub.providers." in name for name in imports(ROOT / "nodes.py"))


def test_provider_packages_do_not_cross_import_or_import_comfyui():
    provider_root = ROOT / "mediahub" / "providers"
    for path in provider_root.rglob("*.py"):
        names = imports(path)
        assert not any(name == "nodes" or name.startswith("comfy") for name in names)
        if "agnes" in path.parts:
            assert not any("minimax_cn" in name for name in names)
        if "minimax_cn" in path.parts:
            assert not any("agnes" in name for name in names)


def test_provider_media_modules_do_not_import_sibling_media_modules():
    provider_root = ROOT / "mediahub" / "providers"
    for path in provider_root.rglob("*.py"):
        if not (path.stem.startswith("image") or path.stem.startswith("video")):
            continue
        sibling_prefix = "video" if path.stem.startswith("image") else "image"
        assert not any(
            name == sibling_prefix or name.startswith(f"{sibling_prefix}_")
            for name in imports(path)
        ), path
