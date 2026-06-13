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
| Registry status | Node active; `0.1.0` accepted and initially pending Registry processing |
| GitHub Release | `https://github.com/vantang/ComfyUI-MediaHub/releases/tag/v0.1.0` |
| ComfyUI-Manager PR | `https://github.com/Comfy-Org/ComfyUI-Manager/pull/2986` |
| License | MIT |
| Python requirement | `>=3.10` |
| Documentation URL | `https://github.com/vantang/ComfyUI-MediaHub#readme` |
| Issue tracker | `https://github.com/vantang/ComfyUI-MediaHub/issues` |
| OS support claim | OS independent |

## Post-Publish Follow-Up

The immutable Registry node ID is `mediahub-cloud`. Version `0.1.0` is
published and immutable. Its CDN package is available; complete the clean
installation check after the version status leaves `NodeVersionStatusPending`.

### Compatibility Floor

`[tool.comfy].requires-comfyui` is set to `>=0.24.0`, matching the clean-install
and restarted-backend verification environment. The plugin relies on the
built-in `VIDEO` type and `comfy_api.latest.InputImpl`.

If frontend compatibility also has a tested floor, express it with a
`comfyui-frontend-package` dependency.

### First-Release Verification

The first release includes Bailian CN. A real-key image-generation sample
succeeded on 2026-06-13; this does not establish live coverage for every
provider or video path. Expand paid live verification as credentials and quota
allow.

### Brand Assets

The initial assets are hosted from this repository:

- Icon: `assets/mediahub-logo.png` (`400x400`)
- Banner: `assets/mediahub-banner.png`

### Registry Metadata Ownership

The Registry publisher page currently only exposes the publisher display name.
Node description, source, documentation, support, icon, and banner metadata are
owned by `pyproject.toml` and become visible on the Node page after publishing.

## Required Accounts and Secrets

- Create a Registry publishing API key scoped to publisher `vantang`.
- Store it as the GitHub Actions secret `COMFYUI_REGISTRY_ACCESS_TOKEN`.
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
6. Publish only from a clean, fully verified commit. Create a Git tag and
   GitHub Release after confirming the immutable Registry version.

Version `0.1.0` completed these checks and was published by GitHub Actions
workflow run `27470314727` on 2026-06-13. Future releases must increment the
version because Registry versions are immutable.
