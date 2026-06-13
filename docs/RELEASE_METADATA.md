# Release Metadata

Last reviewed: 2026-06-13

This file records the public metadata and decisions required before publishing
ComfyUI-MediaHub to Comfy Registry. It must never contain publishing tokens or
provider API keys.

## Confirmed

| Field | Value |
| --- | --- |
| Public repository | `https://github.com/vantang/ComfyUI-MediaHub` |
| Git remote | `git@github.com:vantang/ComfyUI-MediaHub.git` |
| Registry publisher ID | `vantang` |
| Registry publisher status | Active |
| Display name | `ComfyUI MediaHub` |
| Immutable Registry node ID | `mediahub-cloud` |
| Current version | `0.1.0` |
| License | MIT |
| Python requirement | `>=3.10` |
| Documentation URL | `https://github.com/vantang/ComfyUI-MediaHub#readme` |
| Issue tracker | `https://github.com/vantang/ComfyUI-MediaHub/issues` |
| OS support claim | OS independent |

## Decisions Required Before First Publish

The immutable Registry node ID is `mediahub-cloud`. Recheck availability
immediately before publishing.

### Compatibility Floor

Set `[tool.comfy].requires-comfyui` only after clean-install verification
establishes the oldest supported ComfyUI version. The plugin relies on the
built-in `VIDEO` type and `comfy_api.latest.InputImpl`, so this must not be
guessed.

If frontend compatibility also has a tested floor, express it with a
`comfyui-frontend-package` dependency.

### First-Release Positioning

Decide whether `0.1.0` is explicitly described as beta. Keep `0.1.0` for the
first publish unless a prior Registry version is published.

The first release includes Bailian CN. Every advertised provider/media-family
path must have fresh live verification evidence.

### Brand Assets

The initial assets are hosted from this repository:

- Icon: `assets/mediahub-logo.png` (`400x400`)
- Banner: `assets/mediahub-banner.png`

### Publisher Profile

Complete the public Registry publisher profile:

- Short publisher description
- Logo
- Source-code repository or GitHub profile
- Support URL
- Website, if applicable

## Required Accounts and Secrets

- Create a Registry publishing API key scoped to publisher `vantang`.
- Store it as the GitHub Actions secret `REGISTRY_ACCESS_TOKEN`.
- Never commit the token or place it in this file.

## Repository Metadata

Recommended GitHub description:

```text
Cloud generative media API nodes for ComfyUI
```

Recommended topics:

```text
comfyui
comfyui-custom-nodes
generative-ai
image-generation
video-generation
minimax
volcengine
```

Add provider topics only for providers included in the first public release.

## Metadata Still Needed in User Documentation

- English and Chinese one-paragraph product description
- Exact supported provider/operation matrix
- Provider account and API-key acquisition links
- Installation through ComfyUI Manager/Registry and manual fallback
- Minimum tested ComfyUI/frontend/Python versions
- API-key serialization warning
- One image quick-start workflow and one video quick-start workflow
- Troubleshooting for regional endpoints, provider errors, and network access
- Support and issue-reporting route
- Changelog/release notes with live-verification dates

## Publish-Time Checks

1. Confirm the immutable node ID and version.
2. Confirm the Registry publisher ID remains active.
3. Confirm Repository, Documentation, Bug Tracker, License, DisplayName, Icon,
   Banner, and compatibility metadata.
4. Inspect the Registry package generated with `.comfyignore`.
5. Confirm the package contains no credentials, output media, unfinished
   provider code, or accidental local files.
6. Publish only from a clean, tagged, fully verified commit.
