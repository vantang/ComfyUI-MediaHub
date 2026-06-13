# Next Provider Handoff

## Current Standard

Add a provider as an isolated package under `mediahub/providers/<provider>/`.
It must register operation adapters without importing ComfyUI or another
provider. Add provider-specific config nodes, but reuse `MediaHub Generate
Image`, `MediaHub Submit Video`, and `MediaHub Resolve Video`.
Put provider-specific config nodes under
`MediaHub/Provider/<Provider>/<Media Family>` so new providers do not crowd
the `MediaHub` top level.

## Required Work

1. Save dated official documentation under `docs/providers/<provider>/`.
2. Probe ambiguous live behavior through an explicit script using `.api_env`.
3. Implement and validate every useful documented field explicitly.
4. Add provider adapter tests and architecture-boundary tests.
5. Add UI examples and API smoke fixtures for each supported path.
6. Restart ComfyUI and run `scripts/smoke_comfyui.py`.

## User Workflow Layout

- Put only user-owned prompt/source media inputs on the left.
- Put the complete portable integration block in the middle: API Key, provider
  config, and generic Generate/Submit/Resolve execution nodes.
- Put only Preview/Save output nodes on the right.
- Use the exact groups `Inputs / 输入`, `Provider Config / 配置`, and
  `Outputs / 输出`.
- Keep `MediaHub API Key` compact, with its password input and visibility
  control on one row.
- Do not use the row-major API fixture structure as a user-facing layout.
- Run `scripts/layout_examples.py` and keep the workflow layout test passing.
- The middle block should be understandable and reusable as the part a user
  copies into an existing workflow.
- Keep every sample connection flowing left to right; do not introduce
  backwards or looping wires for internal execution steps.

## Adding a New Media Family

- Image owns `ImageResult`, `generate_image`, `MEDIAHUB_IMAGE_REQUEST`, and
  `MediaHub Generate Image`.
- Video owns `VideoResult`, submit/resolve services, `MEDIAHUB_VIDEO_REQUEST`,
  `MEDIAHUB_JOB`, and the video execution nodes.
- Media families share only provider-neutral request/job routing and the
  operation registry.
- Add music/audio as an independent vertical slice with its own result,
  service, typed request, nodes, workflows, and tests.
- `mediahub/providers/__init__.py` and `nodes.py` are shared composition roots.
  Keep changes there limited to registration and exports.

## Do Not Repeat

- Do not add a provider dropdown to generic execution nodes.
- Do not build a union schema containing fields from multiple providers.
- Do not add `extra_params`.
- Do not serialize API keys into `MediaRequest` or `MediaJob`.
- Do not assume “OpenAI compatible” means payload-compatible without probing.
- Do not implement a new media family by branching inside image/video services
  or importing one provider media module from another.
