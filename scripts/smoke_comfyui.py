#!/usr/bin/env python3
"""Validate MediaHub's live ComfyUI node schema and API workflow alignment."""

import argparse
import json
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
API_WORKFLOW = ROOT / "tests" / "fixtures" / "minimax_cn_t2i_prompt.json"
API_ENV = ROOT / ".api_env"


def request_json(url: str, payload: dict | None = None) -> dict:
    data = None if payload is None else json.dumps(payload).encode()
    request = Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="GET" if payload is None else "POST",
    )
    with urlopen(request, timeout=10) as response:
        return json.load(response)


def load_api_env(path: Path) -> dict[str, str]:
    values = {}
    if not path.exists():
        return values
    for line_number, raw_line in enumerate(path.read_text().splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            raise RuntimeError(f"Invalid {path.name} line {line_number}")
        name, value = line.split("=", 1)
        values[name.strip()] = value.strip().strip("'\"")
    return values


def wait_for_prompt(base_url: str, prompt_id: str, timeout: int = 180) -> dict:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        history = request_json(f"{base_url}/history/{prompt_id}")
        result = history.get(prompt_id)
        if result:
            return result
        time.sleep(1)
    raise RuntimeError(f"Timed out waiting for ComfyUI prompt {prompt_id}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://127.0.0.1:8000")
    parser.add_argument(
        "--live",
        action="store_true",
        help="Use MINIMAX_CN_API_KEY from .api_env and wait for a real result.",
    )
    args = parser.parse_args()
    base_url = args.base_url.rstrip("/")

    try:
        api_key = ""
        if args.live:
            api_key = load_api_env(API_ENV).get("MINIMAX_CN_API_KEY", "")
            if not api_key:
                raise RuntimeError("MINIMAX_CN_API_KEY is empty or missing in .api_env")

        object_info = request_json(f"{base_url}/object_info/MediaHubTextToImage")
        live_required = set(
            object_info["MediaHubTextToImage"]["input"]["required"]
        )
        workflow = json.loads(API_WORKFLOW.read_text())
        if args.live:
            workflow["1"]["inputs"]["api_key"] = api_key
        t2i = next(
            node
            for node in workflow.values()
            if node["class_type"] == "MediaHubTextToImage"
        )
        example_required = set(t2i["inputs"])
        if live_required != example_required:
            missing = sorted(live_required - example_required)
            extra = sorted(example_required - live_required)
            raise RuntimeError(
                f"API workflow/schema mismatch: missing={missing}, extra={extra}"
            )

        result = request_json(f"{base_url}/prompt", {"prompt": workflow})
        node_errors = result.get("node_errors") or {}
        if node_errors:
            raise RuntimeError(
                "ComfyUI rejected the API workflow:\n"
                + json.dumps(node_errors, ensure_ascii=False, indent=2)
            )
        if args.live:
            prompt_id = result.get("prompt_id")
            if not prompt_id:
                raise RuntimeError("ComfyUI did not return a prompt_id")
            history = wait_for_prompt(base_url, prompt_id)
            status = history.get("status") or {}
            if status.get("status_str") != "success":
                messages = status.get("messages") or []
                raise RuntimeError(
                    "Live ComfyUI prompt failed:\n"
                    + json.dumps(messages, ensure_ascii=False, indent=2)
                )
            outputs = history.get("outputs") or {}
            if not outputs:
                raise RuntimeError("Live ComfyUI prompt completed without outputs")
    except (HTTPError, URLError, KeyError, RuntimeError) as exc:
        print(f"FAIL: {exc}")
        return 1

    print(
        "PASS: live node schema matches the API example and ComfyUI accepted "
        "the prompt structure."
    )
    if args.live:
        print("PASS: live MiniMax CN request completed successfully.")
    else:
        print(
            "The queued job is expected to stop at the empty MiniMax CN API key; "
            "no paid API request is made."
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
