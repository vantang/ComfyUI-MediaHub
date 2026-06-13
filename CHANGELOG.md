# Changelog

All notable changes to ComfyUI MediaHub will be documented in this file.

The project follows semantic versioning. Comfy Registry versions are immutable,
so fixes to a published version are released under a new version number.

## [Unreleased]

- Expand paid live verification beyond the successful real-key image-generation
  sample to every advertised provider/media family.
- Verify a clean installation of the published Registry package.

## [0.1.0] - 2026-06-13

Initial public Registry release.

### Added

- Provider-neutral image generation and asynchronous video submit/resolve
  pipelines.
- MiniMax CN image and video generation support.
- Agnes Image 2.1 and Video 2.0 support.
- Seed Volcengine Seedream and Seedance support.
- Alibaba Cloud Bailian CN Wan image/video and HappyHorse video support.
- Provider-specific configuration nodes with explicit validation.
- Composable ComfyUI image/video outputs and importable example workflows.
- Masked API-key input with a clear workflow-serialization warning.
- English and Simplified Chinese documentation, contribution guide, coding
  agent prompt, Registry metadata, CI, and generated brand assets.

### Verification

- `221` pytest tests passed.
- Python compilation, JavaScript syntax, and all workflow JSON checks passed.
- A restarted ComfyUI `0.24.0` backend accepted every API workflow fixture.
- A real-key image-generation sample completed successfully.
- Comfy Registry published `mediahub-cloud` version `0.1.0` successfully.

### Known Limitations

- API keys may still be serialized into workflow JSON or generated-media
  metadata.
- Provider availability, models, pricing, and regional access are controlled by
  each provider.
- Some provider paths still require paid live verification before public
  publication.
