# Development Guide

## Scope

The current implementation is a single `MediaHub Text to Image` task node with
the `MiniMax CN` provider. Do not introduce a provider framework, video nodes,
or `extra_params` before the current provider path is complete and live-tested.
Future provider/task implementations must follow
`docs/AGENT_EXECUTION_PROTOCOL.md`. The next bounded task is described in
`docs/HANDOFF_MINIMAX_CN_I2I.md`.

## Local Environment

- Repository:
  `/Users/vantang/Projects/02_Study/ComfyUI-MediaHub`
- Development symlink:
  `~/ComfyUI/custom_nodes/ComfyUI-MediaHub`
- ComfyUI Python:
  `~/ComfyUI/.venv/bin/python`
- ComfyUI URL:
  `http://127.0.0.1:8000`
- ComfyUI log:
  `~/ComfyUI/user/comfyui_8000.log`
- ComfyUI source:
  `/Users/vantang/ComfyUI-Installs/ComfyUI/ComfyUI`
- Local API credentials:
  `.api_env` (git-ignored)

Changing Python `INPUT_TYPES` requires a ComfyUI backend restart. Changing
`js/mediahub.js` requires a browser refresh.

## Important ComfyUI Serialization Rules

ComfyUI UI workflow JSON stores widget values positionally. Changing widget
order or allowing ComfyUI to insert an extra widget can shift all later values.

- Inputs with `forceInput: true` are not represented in `widgets_values`.
- Numeric seed widgets create an extra `control_after_generate` widget unless
  it is explicitly disabled.
- Do not use `widget.hidden`; some frontend versions omit hidden widgets during
  prompt serialization.
- Prefer an API-format test fixture for deterministic prompt validation.
- Keep API smoke fixtures deterministic even when the user-facing node default
  is random generation.
- A UI workflow sample must be re-imported and queued after widget-contract
  changes.

## Architecture

- `nodes.py`: ComfyUI node contracts and task dispatch.
- `mediahub/minimax_cn.py`: MiniMax CN payload validation and HTTP request.
- `mediahub/images.py`: URL/base64 image loading and ComfyUI tensor conversion.
- `js/mediahub.js`: provider-dependent UI and API-key password widget.
- `examples/minimax_cn_t2i_preview.json`: user-importable UI workflow.
- `tests/fixtures/minimax_cn_t2i_prompt.json`: deterministic API prompt fixture.
- `scripts/smoke_comfyui.py`: live schema and `/prompt` validation.

## Verification Layers

Run all layers after changing node inputs, frontend widgets, or example
workflows:

```bash
.venv/bin/python -m pytest -q
node --check js/mediahub.js
.venv/bin/python -m compileall -q .
.venv/bin/python -m json.tool examples/minimax_cn_t2i_preview.json >/dev/null
.venv/bin/python -m json.tool tests/fixtures/minimax_cn_t2i_prompt.json >/dev/null
```

After restarting ComfyUI:

```bash
.venv/bin/python scripts/smoke_comfyui.py
```

The smoke test uses an empty API key. A passing smoke test means ComfyUI
accepted the full prompt structure; the queued execution is expected to stop at
the empty-key validation without making a paid MiniMax request.

For an explicit paid live test, fill `MINIMAX_CN_API_KEY` in `.api_env` and
run:

```bash
.venv/bin/python scripts/smoke_comfyui.py --live
```

Never print `.api_env`, include its values in logs, or commit it. Live mode must
only run when explicitly requested because it consumes provider credits. Keep
the local file permission at `0600`.

## Completion Criteria

A node/schema change is complete only when:

1. Unit and static checks pass.
2. The live smoke test passes against a restarted backend.
3. The UI example is imported and queues without parameter-validation errors.
4. `docs/CURRENT_STATE.md` reflects the result and any remaining gap.
