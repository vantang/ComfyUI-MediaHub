# MiniMax CN I2I Handoff

## Goal

Implement a separate `MediaHub Image to Image` node for the **MiniMax CN**
provider. Do not add I2I as a mode inside `MediaHub Text to Image`, and do not
introduce a generic provider framework during this task.

## First Task: Official API Research

Before writing code, locate and record the current official MiniMax CN I2I API
documentation or OpenAPI schema. Do not assume it shares the T2I endpoint,
models, fields, limits, or response shape.

Resolve these questions from official evidence:

- Endpoint, authentication, request method, and provider-level error contract.
- Supported models and whether they differ from T2I.
- Accepted source-image transport: URL, base64, upload ID, multipart file, or
  another mechanism.
- Source-image count, formats, dimensions, size limits, and URL accessibility
  requirements.
- Prompt fields and any negative-prompt support.
- Transformation strength, image weight, reference controls, or model-specific
  parameters.
- Output size controls, response formats, result count, seed behavior, and
  temporary URL lifetime.
- Whether identical unseeded requests are expected to produce new results.

If official MiniMax CN I2I documentation cannot be found, stop implementation
and record that blocker in `docs/CURRENT_STATE.md`; do not infer the API from
MiniMax Global or another provider.

## Reuse From T2I

Reuse only behavior already proven provider-independent:

- `MediaHubAPIKey` and its real DOM password widget.
- Native ComfyUI text nodes for prompt input.
- `mediahub/images.py` for returned image loading and tensor conversion when
  the response format matches its supported inputs.
- HTTP/provider-error conventions from `mediahub/minimax_cn.py`.
- Dynamic-widget serialization technique in `js/mediahub.js`.
- Explicit `IS_CHANGED` handling for random versus deterministic generation.
- User workflow under `examples/` and deterministic API fixture under
  `tests/fixtures/`.

Do not force T2I payload builders or model assumptions into I2I.

## Expected Node Contract

The final input list must be based on official research. At minimum, the node
will need:

- `provider`
- `api_key` as a connectable `STRING`
- source `IMAGE`
- prompt as a connectable `STRING` if the provider supports or requires it
- every useful documented MiniMax CN I2I control

Expected outputs:

- `IMAGE`, directly connectable to `Preview Image`
- returned media URL or source identifier as `STRING`
- `raw_json` as `STRING`

## Required Tests

- I2I request payload construction and validation.
- Conversion of ComfyUI `IMAGE` input to the provider's required transport.
- HTTP and provider-level error handling without credential leakage.
- Returned media download and ComfyUI tensor output.
- Node input/output contract and isolated package loading.
- Random/fixed-seed cache behavior where applicable.
- User UI workflow alignment and deterministic API prompt fixture.

## Acceptance Criteria

- Official MiniMax CN I2I behavior is documented in the handoff or provider
  module.
- All useful documented I2I parameters are exposed and validated explicitly.
- The node connects from a normal ComfyUI `IMAGE` source and directly to
  `Preview Image`.
- Dynamic controls preserve workflow serialization.
- Full verification in `docs/DEVELOPMENT.md` passes.
- A restarted ComfyUI backend accepts the I2I smoke workflow.
- `docs/CURRENT_STATE.md` records paid-live-test status and remaining gaps.

## Known Environment Notes

Use the development environment and commands in `docs/DEVELOPMENT.md`. The
current NumPy/OpenCV startup warning and Manager network failures are known
unrelated environment noise; verify MediaHub's custom-node import separately.
