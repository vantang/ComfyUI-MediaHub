# Release Metadata

Last reviewed: 2026-12-16

This file records the public metadata and decisions required before publishing
ComfyUI-MediaHub to Comfy Registry. It must never contain publishing tokens or
provider API keys.

## Release snapshot (2026-12-16 11:51 UTC+8)

| Field | Value |
| --- | --- |
| Public repository | `https://github.com/vantang/ComfyUI-MediaHub` |
| Git remote | `git@github.com:vantang/ComfyUI-MediaHub.git` |
| Registry publisher ID | `vantang` |
| Registry publisher status | Active |
| Display name | `ComfyUI MediaHub` |
| Immutable Registry node ID | `mediahub-cloud` |
| Project version | `0.1.1` |
| GitHub Release | [v0.1.1](https://github.com/vantang/ComfyUI-MediaHub/releases/tag/v0.1.1) |
| Registry submission | [0.1.1](https://api.comfy.org/nodes/mediahub-cloud/versions/0.1.1) · `NodeVersionStatusPending` |
| Registry node | [mediahub-cloud](https://api.comfy.org/nodes/mediahub-cloud) · `NodeStatusActive` |
| Latest active Registry version | `0.1.0` · `NodeVersionStatusActive` |
| ComfyUI-Manager PR | `https://github.com/Comfy-Org/ComfyUI-Manager/pull/2986` merged on 2026-06-16 |
| Registry extraction follow-up | `https://github.com/Comfy-Org/registry-backend/issues/185` |
| Manager extraction symptom follow-up | `https://github.com/Comfy-Org/ComfyUI-Manager/issues/3044` |
| License | MIT |
| Python requirement | `>=3.10` |
| Documentation URL | `https://github.com/vantang/ComfyUI-MediaHub#readme` |
| Issue tracker | `https://github.com/vantang/ComfyUI-MediaHub/issues` |
| OS support claim | OS independent |

## Post-Publish Follow-Up

The [0.1.1 submission](https://github.com/vantang/ComfyUI-MediaHub/actions/runs/49711744846)
succeeded. Check for activation before verifying a clean Manager installation
of 0.1.1. Record the installed version and whether Manager lists the nodes.

### 0.1.0 history

On 2026-06-13, GitHub Actions run `27470314727` published 0.1.0. Registry
scanning flagged the video download request with the informational
`any-network-requests` tag. After manual review, the version was confirmed
active on 2026-06-17. Node extraction was still pending on 2026-07-03
(Registry #185, Manager #3044, "No nodes found"). The current extraction
status has not been verified.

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
The Registry still showed "Cloud generative media API nodes for ComfyUI" on
2026-12-16. The revised description below is a local change made after the
0.1.1 release. Include it in the next version and verify the public listing.

## Required Accounts and Secrets

- Create a Registry publishing API key scoped to publisher `vantang`.
- Store it as the GitHub Actions secret `COMFYUI_REGISTRY_ACCESS_TOKEN`.
- Never commit the token or place it in this file.

## Repository Metadata

Recommended GitHub description:

```text
Local ComfyUI extension for direct provider API calls. No MediaHub proxy server involved.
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

- Exact supported provider/operation matrix
- Provider account and API-key acquisition links
- Installation through ComfyUI Manager/Registry and manual fallback
- Minimum tested ComfyUI/frontend/Python versions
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

Increment the version for each new submission. Registry versions are immutable.
