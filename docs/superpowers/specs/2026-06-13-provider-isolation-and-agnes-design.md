# Provider Isolation and Agnes Integration Design

Date: 2026-06-13

## Decision

ComfyUI-MediaHub will replace the current provider-switching task nodes with:

1. Provider-specific configuration nodes that expose the provider's complete,
   documented request surface.
2. Provider-neutral execution nodes that consume stable MediaHub contracts.
3. An opaque provider-neutral video job passed from submit to resolve.

Old workflow compatibility is explicitly out of scope. Agnes Image 2.0 is
archival documentation only and will not be implemented.

## Goals

- Adding or modifying a provider must not require modifying another provider.
- Provider code must not import ComfyUI.
- ComfyUI nodes must not import concrete provider modules.
- Provider-specific parameters remain explicit and fully validated.
- Images download immediately and return ComfyUI `IMAGE` tensors.
- Videos use a common `Submit -> Resolve -> VIDEO` workflow while adapters own
  their provider-specific lifecycle.
- MiniMax CN remains fully supported after migration.
- Add Agnes Image 2.1 T2I/I2I and Agnes Video 2.0 T2V/I2V.

## Non-Goals

- Agnes Image 2.0 support.
- Old node or workflow compatibility.
- A generic OpenAI-compatible adapter.
- Music generation.
- Secure credential storage.
- A class-heavy or inheritance-heavy provider framework.

## Architecture

```text
Provider Config Node -> MEDIAHUB_IMAGE_REQUEST -> Generate Image -> IMAGE

Provider Video Config -> MEDIAHUB_VIDEO_REQUEST -> Submit Video
                                              -> MEDIAHUB_JOB -> Resolve Video -> VIDEO
```

Provider configuration nodes own provider-specific widgets and build validated
request objects. Execution nodes call the registry using the provider and
operation encoded in those request objects.

The registry is deliberately small. It maps `(provider, operation)` to adapter
functions. It does not normalize provider payload fields or force unrelated
providers into a common parameter schema.

## Package Boundaries

```text
mediahub/
  core/
    contracts.py
    registry.py
    services.py
  providers/
    minimax_cn/
      image.py
      video.py
    agnes/
      image_21.py
      video_20.py
  images.py
nodes.py
```

Dependency rules:

- `mediahub/providers/agnes/**` must not import MiniMax modules.
- `mediahub/providers/minimax_cn/**` must not import Agnes modules.
- `mediahub/providers/**` must not import `nodes` or ComfyUI.
- `mediahub/core/**` must not contain provider-name conditionals.
- `nodes.py` must not import concrete modules below `mediahub.providers`.
- Provider registration happens in `mediahub/providers/__init__.py`.

## Stable Contracts

`MediaRequest` contains:

- `provider`
- `operation`
- `payload`

`MediaJob` contains:

- `provider`
- `operation`
- `task_id`
- provider-owned non-secret metadata needed to resolve the task

`ImageResult` contains:

- downloaded image sources
- source URLs when present
- raw provider response

`VideoResult` contains:

- final temporary video path
- final source URL when present
- raw provider response

API keys are execution inputs and must never be serialized into request or job
contracts.

## Provider Nodes

MiniMax CN:

- MiniMax CN T2I Config
- MiniMax CN I2I Config
- MiniMax CN T2V Config
- MiniMax CN I2V Config

Agnes:

- Agnes Image 2.1 T2I Config
- Agnes Image 2.1 I2I Config
- Agnes Video 2.0 T2V Config
- Agnes Video 2.0 I2V Config

Execution:

- MediaHub Generate Image
- MediaHub Submit Video
- MediaHub Resolve Video
- MediaHub API Key

Prompt inputs remain ordinary connectable `STRING` inputs. Image inputs remain
ordinary connectable `IMAGE` inputs.

## Agnes API Decisions

Agnes Image 2.1:

- Endpoint: `POST https://apihub.agnes-ai.com/v1/images/generations`
- T2I and I2I use `agnes-image-2.1-flash`.
- URL and base64 output are supported.
- I2I images are sent as Data URI values.
- The implementation must follow verified live behavior where the copied
  documentation conflicts about top-level `image` versus `extra_body.image`.

Agnes Video 2.0:

- Endpoint: `POST https://apihub.agnes-ai.com/v1/videos`
- Resolve prefers `GET /agnesapi?video_id=...`.
- The adapter owns Agnes statuses and final URL extraction.
- Public URL-only limitations for I2V must be reported clearly if live probing
  proves Data URI inputs unsupported.

## Testing

- Core contract and registry tests.
- Architecture boundary tests using AST/import inspection.
- Provider-specific payload, validation, response, and error tests.
- Node contract tests that prove nodes depend only on stable contracts.
- UI and API workflow fixture validation for every supported provider/task.
- Isolated ComfyUI package import.
- Live ComfyUI `/prompt` smoke test after backend restart.
- Explicit paid Agnes probe/smoke commands using `.api_env`.

## Migration

Old task nodes and old workflows will be removed. Existing MiniMax provider
logic will be moved behind the new contracts, preserving its documented
capabilities rather than preserving its previous node schemas.

