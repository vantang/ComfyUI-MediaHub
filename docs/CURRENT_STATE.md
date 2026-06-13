# Current State

Last updated: 2026-06-13

## Product Status

- Implemented: MiniMax CN Text-to-Image, MiniMax CN Image-to-Image,
  MiniMax CN Text-to-Video.
- Not implemented: MiniMax Global, Agnes, OpenAI Compatible, Gemini, Kling,
  secure local credential storage.
- MiniMax CN image endpoint:
  `https://api.minimaxi.com/v1/image_generation` (shared by T2I and I2I).
- MiniMax CN video endpoints:
  - Submit: `https://api.minimaxi.com/v1/video_generation`
  - Query: `https://api.minimaxi.com/v1/query/video_generation`
  - File: `https://api.minimaxi.com/v1/files/retrieve`

## Current UI Contract

### Text to Image (T2I)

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

### Image to Image (I2I)

- A separate `MediaHub Image to Image` node, not a mode inside T2I.
- Uses the same MiniMax CN endpoint as T2I with the `subject_reference`
  parameter for character-portrait reference images.
- The `subject_image` input accepts a ComfyUI `IMAGE` tensor. Each image in the
  batch becomes a separate `subject_reference` entry
  (`{"type": "character", "image_file": "data:image/jpeg;base64,..."}`).
- The API supports multiple character references per request (verified from
  official documentation: `subject_reference` is an array).
- Source image requirements: portrait photo, < 10 MB, JPG/JPEG/PNG.
- Exposes the same generation parameters as T2I (model, aspect_ratio, seed, n,
  style, etc.) except `size_mode`/`width`/`height` (I2I always uses
  `aspect_ratio`; `width`/`height` are hidden in the UI but preserved in
  serialization).
- `use_seed` defaults to `false`; implements the same `IS_CHANGED` cache
  contract as T2I.
- Dynamic widgets: `seed` toggles with `use_seed`; `use_style` and
  `style_type`/`style_weight` toggle with model selection (`image-01-live`).

### Text to Video (T2V)

- Three composable nodes forming a pipeline:
  `MediaHubT2VSubmit` → `MediaHubT2VQueryStatus` → `MediaHubT2VRetrieveVideo`.
  The `video` output connects directly to ComfyUI's built-in `SaveVideo`
  node for saving with video preview.
- Uses MiniMax CN's async video generation API:
  - Submit: `POST /v1/video_generation` returns `task_id`.
  - Poll: `GET /v1/query/video_generation?task_id=...` returns status and
    `file_id` on success.
  - Download: `GET /v1/files/retrieve?file_id=...` returns `download_url`.
- `MediaHubT2VSubmit`: validates and submits the generation request. Outputs
  `task_id` and `raw_json`.
- `MediaHubT2VQueryStatus`: the "status indicator". Polls until the task
  succeeds or fails, then outputs `file_id`, `video_info`, and `raw_json`.
  This node acts as the trigger — downstream nodes only execute once the
  video is ready.
- `MediaHubT2VRetrieveVideo`: downloads the MP4 by `file_id`, wraps it as a
  standard `VIDEO` object via `InputImpl.VideoFromFile`. Output connects
  directly to ComfyUI's built-in `SaveVideo` (which provides video preview).
- All three nodes share the `api_key` input from a single `MediaHubAPIKey`
  node. The `provider` flows from `MediaHubT2VSubmit` to both downstream
  nodes — QueryStatus and RetrieveVideo follow the Submit node's provider
  choice and cannot be independently changed.
- Supported models: `MiniMax-Hailuo-2.3`, `MiniMax-Hailuo-02`,
  `T2V-01-Director`, `T2V-01`.
- Parameter constraints are model-dependent:
  - Hailuo-2.3/02: 768P (6s or 10s) or 1080P (6s only).
  - T2V-01-Director/01: 720P only, 6s only.
- `fast_pretreatment` is only available for Hailuo-2.3 and Hailuo-02.
- Camera control instructions (`[Pan right]`, `[Zoom in]`, etc.) are supported
  in prompts for Hailuo-2.3, Hailuo-02, and T2V-01-Director.
- No `use_seed` or `seed` input (the T2V API does not expose a seed
  parameter). `IS_CHANGED` always returns `NaN` for all T2V nodes.
- Dynamic widgets on `MediaHubT2VSubmit`: `resolution` and `duration` combo
  values update based on model selection; `fast_pretreatment` is visible only
  for Hailuo models.

## Verification Status

Verified on the user's running ComfyUI environment on 2026-06-13 (T2I):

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

Verified after I2I implementation:

- MiniMax CN I2I API documentation was researched. The endpoint, models, auth,
  and response format are identical to T2I. The additional parameter is
  `subject_reference` (array of character reference objects).
- `49` pytest tests passed (up from 25).
- JavaScript syntax, Python compilation, and all four workflow JSON checks
  passed.
- ComfyUI backend was restarted and loaded `MediaHubImageToImage`.
- `scripts/smoke_comfyui.py` validates both T2I and I2I workflows and both
  reached only the expected empty-key error:

  ```text
  ValueError: MiniMax CN API key is required
  ```

  The I2I error at `nodes.py:257` confirms the I2I execution path was exercised.
- The I2I node accepts a ComfyUI `IMAGE` input, converts each image to a JPEG
  base64 data URL, and builds the `subject_reference` array.
- Multiple images in a batch become multiple character references.

Verified after T2V pipeline implementation (2026-06-13):

- MiniMax CN T2V API documentation was researched. The submit, query, and file
  retrieval endpoints are documented. All model/resolution/duration constraints
  are validated.
- T2V is decomposed into three composable nodes: `MediaHubT2VSubmit`,
  `MediaHubT2VQueryStatus` (status indicator / trigger), and
  `MediaHubT2VRetrieveVideo`.
- `98` pytest tests passed (up from 49).
- JavaScript syntax, Python compilation, and all six workflow JSON checks
  passed.
- Submit node exposes every documented T2V request field: `model`, `prompt`,
  `duration`, `resolution`, `prompt_optimizer`, `fast_pretreatment`, and
  `aigc_watermark`.
- Frontend dynamically constrains `resolution` and `duration` combo values
  based on model selection. `fast_pretreatment` is only visible for Hailuo
  models.
- Each T2V node's contract and API interaction is covered by unit tests with
  mocked HTTP.
- T2V smoke fixture (three-node pipeline) and UI workflow were validated.

The remaining unverified boundary is a paid MiniMax CN request using a real API
key for T2I, I2I, and T2V.

## Random Generation Cache Behavior

Confirmed from the live ComfyUI log:

- A normal MiniMax request took about 20 seconds.
- Re-queuing the identical workflow with `use_seed=false` completed in
  `0.00s`, proving ComfyUI returned its cached node output and did not make a
  second provider request.

Both T2I and I2I nodes implement ComfyUI's `IS_CHANGED` contract:

- `use_seed=false`: returns a non-cacheable fingerprint so every Queue action
  sends a fresh MiniMax request.
- `use_seed=true`: permits normal ComfyUI caching when all inputs remain
  unchanged.

The T2V node always returns `NaN` from `IS_CHANGED` because the T2V API does
not expose a seed parameter. Every Queue action triggers a new video generation
request.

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

The MiniMax CN T2V task is complete. The next bounded task depends on the
user's direction. Possible next tasks:

1. Paid live verification of T2I, I2I, and T2V with a real API key.
2. MiniMax Global provider (separate endpoint, keys, and possible field
   differences).
3. Secure local credential storage.
4. I2V (Image-to-Video) or other video generation variants.
