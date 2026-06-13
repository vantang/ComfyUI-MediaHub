# Development Guide

## Scope

The current implementation includes `MediaHub Text to Image`, `MediaHub Image
to Image`, `MediaHub Text to Video`, and `MediaHub Image to Video` task nodes
with the `MiniMax CN` provider. Do not introduce a provider framework or `extra_params` before the
current provider path is complete and live-tested. Future provider/task
implementations must follow `docs/AGENT_EXECUTION_PROTOCOL.md`.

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

- `nodes.py`: ComfyUI node contracts and task dispatch (T2I, I2I, T2V pipeline,
  I2V pipeline, API Key). T2V pipeline: `MediaHubT2VSubmit`,
  `MediaHubVideoQueryStatus`, `MediaHubRetrieveVideo`. I2V pipeline:
  `MediaHubI2VSubmit` (i2v/fl2v/s2v modes) reuses T2V QueryStatus + RetrieveVideo.
- `mediahub/minimax_cn.py`: MiniMax CN payload validation and HTTP request.
  T2V functions: `build_t2v_payload`, `submit_t2v_task`, `query_t2v_task`,
  `retrieve_video_download_url`, `download_video_to_file`.
  I2V functions: `build_i2v_payload`, `submit_i2v_task`.
- `mediahub/images.py`: URL/base64 image loading, tensor conversion, and
  tensor-to-base64 data URL conversion for I2I subject references.
- `js/mediahub.js`: provider-dependent UI and API-key password widget. T2V
  dynamically constrains resolution, duration, and fast_pretreatment by model.
  I2V dynamically constrains model, resolution, duration, and fast_pretreatment
  by mode (i2v/fl2v/s2v).
- `examples/minimax_cn_t2i_preview.json`: T2I user-importable UI workflow.
- `examples/minimax_cn_i2i_preview.json`: I2I user-importable UI workflow.
- `examples/minimax_cn_t2v_preview.json`: T2V user-importable UI workflow.
- `examples/minimax_cn_i2v_preview.json`: I2V user-importable UI workflow (i2v mode default).
- `tests/fixtures/minimax_cn_t2i_prompt.json`: T2I deterministic API fixture.
- `tests/fixtures/minimax_cn_i2i_prompt.json`: I2I deterministic API fixture.
- `tests/fixtures/minimax_cn_t2v_prompt.json`: T2V deterministic API fixture.
- `tests/fixtures/minimax_cn_i2v_prompt.json`: I2V deterministic API fixture.
- `scripts/smoke_comfyui.py`: live schema and `/prompt` validation for T2I,
  I2I, T2V, and I2V.

## Verification Layers

Run all layers after changing node inputs, frontend widgets, or example
workflows:

```bash
.venv/bin/python -m pytest -q
node --check js/mediahub.js
.venv/bin/python -m compileall -q .
.venv/bin/python -m json.tool examples/minimax_cn_t2i_preview.json >/dev/null
.venv/bin/python -m json.tool tests/fixtures/minimax_cn_t2i_prompt.json >/dev/null
.venv/bin/python -m json.tool examples/minimax_cn_t2v_preview.json >/dev/null
.venv/bin/python -m json.tool examples/minimax_cn_i2v_preview.json >/dev/null
.venv/bin/python -m json.tool tests/fixtures/minimax_cn_t2v_prompt.json >/dev/null
.venv/bin/python -m json.tool tests/fixtures/minimax_cn_i2v_prompt.json >/dev/null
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
