# Next Provider Handoff

## Current Standard

Add a provider as an isolated package under `mediahub/providers/<provider>/`.
It must register operation adapters without importing ComfyUI or another
provider. Add provider-specific config nodes, but reuse `MediaHub Generate
Image`, `MediaHub Submit Video`, and `MediaHub Resolve Video`.

## Required Work

1. Save dated official documentation under `docs/providers/<provider>/`.
2. Probe ambiguous live behavior through an explicit script using `.api_env`.
3. Implement and validate every useful documented field explicitly.
4. Add provider adapter tests and architecture-boundary tests.
5. Add UI examples and API smoke fixtures for each supported path.
6. Restart ComfyUI and run `scripts/smoke_comfyui.py`.

## Do Not Repeat

- Do not add a provider dropdown to generic execution nodes.
- Do not build a union schema containing fields from multiple providers.
- Do not add `extra_params`.
- Do not serialize API keys into `MediaRequest` or `MediaJob`.
- Do not assume “OpenAI compatible” means payload-compatible without probing.
