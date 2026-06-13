# Provider Isolation and Agnes Integration Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace provider-coupled nodes with isolated provider adapters and add Agnes Image 2.1 and Video 2.0.

**Architecture:** Provider-specific config nodes build stable request contracts. Provider-neutral image/video execution services dispatch through a minimal registry. Provider adapters own payload validation, HTTP behavior, lifecycle status interpretation, and result extraction.

**Tech Stack:** Python 3.12, requests, torch, ComfyUI custom nodes, pytest, JavaScript.

---

### Task 1: Core Contracts and Architecture Guardrails

**Files:**
- Create: `mediahub/core/contracts.py`
- Create: `mediahub/core/registry.py`
- Create: `mediahub/core/services.py`
- Create: `tests/test_architecture.py`
- Create: `tests/test_core.py`

- [ ] Write failing tests for request/job serialization, registry dispatch,
  missing adapters, secret exclusion, and forbidden imports.
- [ ] Run `pytest tests/test_core.py tests/test_architecture.py -q` and confirm
  failures are caused by missing core modules.
- [ ] Implement immutable contracts, minimal registry, and provider-neutral
  image/video services.
- [ ] Re-run the targeted tests until green.

### Task 2: Migrate MiniMax CN Behind Adapters

**Files:**
- Create: `mediahub/providers/minimax_cn/image.py`
- Create: `mediahub/providers/minimax_cn/video.py`
- Modify: `mediahub/providers/__init__.py`
- Modify: `tests/test_minimax_cn.py`

- [ ] Write failing adapter tests that preserve all verified MiniMax image and
  video behavior.
- [ ] Move MiniMax provider behavior into isolated image/video adapters.
- [ ] Register MiniMax operations without provider checks in nodes or core.
- [ ] Run MiniMax and architecture tests until green.

### Task 3: Agnes Image 2.1 Adapter

**Files:**
- Create: `mediahub/providers/agnes/image_21.py`
- Create: `tests/test_agnes_image_21.py`
- Create: `scripts/probe_agnes.py`

- [ ] Write failing tests for T2I/I2I payloads, URL/base64 extraction,
  validation, HTTP errors, and application errors.
- [ ] Implement Agnes Image 2.1 adapter only.
- [ ] Run the explicit live image probe using `.api_env` to resolve the copied
  documentation's I2I image-placement conflict.
- [ ] Record verified behavior in `docs/CURRENT_STATE.md`.

### Task 4: Agnes Video 2.0 Adapter

**Files:**
- Create: `mediahub/providers/agnes/video_20.py`
- Create: `tests/test_agnes_video_20.py`
- Modify: `scripts/probe_agnes.py`

- [ ] Write failing tests for T2V/I2V payloads, task creation, queued/running/
  completed/failed states, final URL extraction, and video download.
- [ ] Implement submit and resolve behavior behind the common video contract.
- [ ] Run an explicit live minimal video probe using `.api_env`.
- [ ] Record Data URI support and final response field behavior.

### Task 5: Replace ComfyUI Nodes and Frontend

**Files:**
- Modify: `nodes.py`
- Modify: `js/mediahub.js`
- Modify: `tests/test_nodes.py`

- [ ] Write failing tests for provider-specific config nodes and stable generic
  execution nodes.
- [ ] Replace old provider-switching task nodes; do not add compatibility
  aliases.
- [ ] Keep API key DOM password masking and provider-local dynamic widgets.
- [ ] Run node, isolated-package, JavaScript syntax, and architecture tests.

### Task 6: Workflows, Smoke Tests, and Documentation

**Files:**
- Replace: `examples/*.json`
- Replace: `tests/fixtures/*.json`
- Modify: `scripts/smoke_comfyui.py`
- Modify: `README.md`
- Modify: `AGENTS.md`
- Modify: `docs/DEVELOPMENT.md`
- Modify: `docs/CURRENT_STATE.md`
- Create: `docs/HANDOFF_NEXT_PROVIDER.md`

- [ ] Add UI workflows and API fixtures for every supported path.
- [ ] Update the smoke test for the new node contracts.
- [ ] Document the provider-isolation standard and remove obsolete guidance.
- [ ] Run the full test suite, compilation, JavaScript syntax, and JSON checks.
- [ ] Restart ComfyUI and run the live `/prompt` smoke test.
- [ ] Run paid Agnes live smoke only through the explicit live command.

