# Current State

Last updated: 2026-06-13

## Product Status

- Implemented: MiniMax CN Text-to-Image.
- Not implemented: MiniMax Global, Agnes, OpenAI Compatible, Gemini, Kling,
  I2I, video, secure local credential storage.
- MiniMax CN endpoint:
  `https://api.minimaxi.com/v1/image_generation`.

## Current UI Contract

- Prompt is a required `STRING` connection on `MediaHub Text to Image`.
- The user example connects ComfyUI's native `PrimitiveStringMultiline` node.
- API key is a required `STRING` connection from `MediaHub API Key`.
- Dynamic provider parameters are preserved in serialization while unavailable
  fields are visually collapsed.
- Dynamic visibility and node height are recalculated after workflow
  configuration, not only when a new node is created.
- The MiniMax CN node exposes every currently documented T2I request field:
  `model`, `prompt`, `style`, `aspect_ratio`, `width`, `height`,
  `response_format`, `seed`, `n`, `prompt_optimizer`, and `aigc_watermark`.
- `use_seed` defaults to `false` for normal random-generation behavior. The API
  smoke fixture deliberately keeps a fixed seed for deterministic validation.

## Verification Status

Verified on the user's running ComfyUI environment on 2026-06-13:

- `23` pytest tests passed.
- Python compilation, JavaScript syntax checks, the UI workflow JSON check, and
  the API prompt fixture JSON check passed.
- ComfyUI backend was restarted and loaded the new `INPUT_TYPES`.
- `scripts/smoke_comfyui.py` passed against
  `http://127.0.0.1:8000`.
- `examples/minimax_cn_t2i_preview.json` was actually imported into the
  ComfyUI frontend and queued.
- Both API and UI workflow smoke tests reached only the expected empty-key
  error:

  ```text
  ValueError: MiniMax CN API key is required
  ```

- No parameter-validation or positional widget-alignment errors remained.
- The live API Key input was confirmed to render as an HTML password input.

Verified after the latest prompt-decoupling and dynamic-layout changes:

- MiniMax CN's current official OpenAPI document was checked again. The node
  exposes every documented request property.
- `24` pytest tests, JavaScript syntax, Python compilation, and both workflow
  JSON checks passed.
- A fresh ComfyUI `0.24.0` backend loaded the plugin.
- `scripts/smoke_comfyui.py` passed against the fresh backend and `/prompt`
  reached only the expected empty-key execution error.
- The user workflow was imported into the actual ComfyUI frontend.
- The prompt is connected from native `PrimitiveStringMultiline`.
- `image-01` aspect-ratio and custom-width/height states resize correctly.
- `image-01-live` exposes `use_style`, and only exposes `style_type` and
  `style_weight` after the style switch is enabled.
- No dynamic parameter renders outside the T2I node boundary.

The remaining unverified boundary is a paid MiniMax CN request using a real API
key after these UI changes.

## Random Generation Cache Behavior

Confirmed from the live ComfyUI log:

- A normal MiniMax request took about 20 seconds.
- Re-queuing the identical workflow with `use_seed=false` completed in
  `0.00s`, proving ComfyUI returned its cached node output and did not make a
  second provider request.

The T2I node now implements ComfyUI's `IS_CHANGED` contract:

- `use_seed=false`: returns a non-cacheable fingerprint so every Queue action
  sends a fresh MiniMax request.
- `use_seed=true`: permits normal ComfyUI caching when all inputs remain
  unchanged.

Verification:

- A regression test confirms the random mode produces a non-cacheable
  fingerprint while fixed-seed mode remains cacheable.
- `25` pytest tests and all static/workflow checks passed.
- A fresh isolated ComfyUI backend loaded the updated node and accepted the
  API smoke workflow.
- No paid MiniMax request was made for this verification.

User verification after restart:

- Repeated `use_seed=false` queue actions each made a new provider request.
- Repeated fixed-seed queue actions remained eligible for ComfyUI caching.

Final default-value verification:

- `use_seed` now defaults to `false` in the node schema and user workflow.
- The deterministic API smoke fixture intentionally remains `use_seed=true`.
- `25` pytest tests, JavaScript syntax, Python compilation, and both workflow
  JSON checks passed after the default change.
- A new isolated backend restart was attempted, but the final restart/smoke
  pass was blocked by the local Codex execution-approval usage limit.
- The existing `http://127.0.0.1:8000` smoke request was also blocked by the
  current sandbox's localhost-network restriction.
- Therefore, restart ComfyUI and run `scripts/smoke_comfyui.py` before making
  further Python schema changes. No paid request is required.

## Known Unrelated Environment Errors

ComfyUI startup currently logs:

```text
AttributeError: _ARRAY_API not found
```

This is caused by `numpy 2.4.1` with old
`opencv-python-headless 4.7.0.72`. It occurs before custom-node imports and is
not caused by MediaHub.

ComfyUI Manager also logs network failures reaching Registry/GitHub. These
affect Manager metadata refresh, not MediaHub node loading.

## Handoff Checklist

The next bounded task is MiniMax CN I2I. Follow
`docs/HANDOFF_MINIMAX_CN_I2I.md` and `docs/AGENT_EXECUTION_PROTOCOL.md`.

1. Read the latest `~/ComfyUI/user/comfyui_8000.log`.
2. Run the repository verification commands in `docs/DEVELOPMENT.md`.
3. Restart ComfyUI after Python schema changes.
4. Run `.venv/bin/python scripts/smoke_comfyui.py`.
5. Import and queue the relevant user example.
6. Update this file with exact evidence before handing off.
