# ComfyUI-MediaHub Development Contract

## Agent Startup Checklist

- Before investigating or editing, read:
  - `docs/CURRENT_STATE.md` for the latest verified status, active issue, and
    known local-environment noise.
  - `docs/DEVELOPMENT.md` for architecture, test layers, and live smoke-test
    commands.
  - `docs/AGENT_EXECUTION_PROTOCOL.md` for role boundaries, provider delivery
    gates, and failure-prevention rules.
- Read the latest ComfyUI log before forming a hypothesis:
  `~/ComfyUI/user/comfyui_8000.log`.
- Do not claim a workflow/schema fix from unit tests alone. A live
  `scripts/smoke_comfyui.py` pass against a restarted ComfyUI backend is
  required.
- Update `docs/CURRENT_STATE.md` whenever verified status, active blockers, or
  known failure signatures change.
- Local provider credentials live in the git-ignored `.api_env`. Never print,
  commit, or expose its values. Run paid live tests only through an explicit
  live-test command.

## Product Direction

- ComfyUI-MediaHub integrates cloud generative-media APIs into ComfyUI.
- Keep task nodes separate by media operation. T2I and I2I are different nodes.
- A task node may switch between providers, but provider-specific behavior must
  remain explicit.
- MiniMax CN and MiniMax Global are separate providers:
  - `MiniMax CN`: `api.minimaxi.com`
  - `MiniMax Global`: `api.minimax.io`
- Do not treat providers as interchangeable merely because their APIs look
  similar. Accounts, API keys, models, fields, accepted values, and behavior
  may differ.

## Provider Implementation Standard

- A provider implementation should support the useful capabilities documented
  by that provider's current official API, not only the smallest happy path.
- Expose commonly used documented parameters as clear node inputs.
- Do not ship provider implementations with an `extra_params` escape hatch.
  Implement and validate the provider's documented parameters explicitly before
  release.
- Validate provider-specific fields and accepted values before making requests.
- Check both HTTP errors and provider-level application errors.
- Error messages must be actionable and must never expose API keys.
- Download returned media immediately when URLs are temporary.

## Agent Roles

- The lead agent owns high-uncertainty work: official API research, provider
  difference analysis, node contracts, acceptance criteria, standards changes,
  and final live verification.
- Executor agents receive a bounded provider/task handoff and implement it
  against the approved contract. They must not invent a provider framework,
  silently reduce documented capability, or generalize from another provider.
- Every agent must leave evidence that another agent can reproduce: official
  references, request/response assumptions, tests, live verification results,
  and remaining gaps.
- Follow `docs/AGENT_EXECUTION_PROTOCOL.md` for the complete delivery sequence.

## Node UX Contract

- Inputs should be composable with ordinary ComfyUI nodes.
- Prompt and similar text fields must remain connectable from normal `STRING`
  outputs while retaining a convenient inline widget when practical.
- Do not add provider-specific text input nodes when ComfyUI's native
  `PrimitiveString` or `PrimitiveStringMultiline` nodes satisfy the contract.
  User-facing workflow examples should prefer the native multiline text node
  for prompts.
- API Key inputs must remain connectable from a `STRING` output.
- Inline API Key widgets should provide an eye control that toggles between
  visible text and masked `******` display.
- Implement inline API Key masking with a real DOM password input. Do not rely
  only on a `password` option in the Python input schema; current ComfyUI
  frontends may ignore it.
- Warn users that an inline API Key can be serialized into workflow JSON or
  generated-image metadata. Secure local credential storage is a separate
  future feature.
- When the selected provider changes, provider-dependent model choices,
  parameter widgets, accepted ranges, defaults, and visibility must update with
  it.
- Do not expose invalid provider/parameter combinations in the UI when they can
  be prevented.
- Do not use `widget.hidden` for dynamically unavailable parameter widgets.
  Current ComfyUI frontends may omit hidden widgets from prompt serialization,
  shifting every later parameter. Collapse widgets visually with `computeSize`
  and a non-drawing hidden widget type while preserving serialization.

## ComfyUI Media Contract

- ComfyUI `IMAGE` output must be an RGB `torch.float32` tensor in the `0..1`
  range with shape `[B, H, W, C]`.
- Generated image outputs must connect directly to `Preview Image`.
- Custom-node package loading must work when ComfyUI imports the plugin as an
  isolated package.
- Provider generation nodes must account for ComfyUI output caching. When the
  provider is expected to choose a new random seed, repeated Queue actions with
  unchanged visible inputs must still execute a new provider request. Fixed
  deterministic inputs may remain cacheable.

## Verified Development Workflow

- During local development, symlink this repository into
  `~/ComfyUI/custom_nodes/ComfyUI-MediaHub`.
- Install runtime dependencies using the Python environment that runs ComfyUI.
- Use official provider documentation as the source of truth.
- Add tests for:
  - request payload construction and validation
  - provider-level error responses
  - media download and ComfyUI tensor conversion
  - node input/output contracts
  - isolated ComfyUI package loading
- Provide an importable example workflow for each completed task/provider path.
- Provide both:
  - a UI workflow JSON for users
  - an API-format fixture under `tests/fixtures/` for deterministic `/prompt`
    smoke testing
- Run targeted tests first, then the full test suite, Python compilation, and
  workflow JSON validation before claiming completion.
- After changing Python `INPUT_TYPES`, restart the ComfyUI backend. After
  changing frontend JavaScript, refresh the ComfyUI page before live testing.

## Current Status Source

- Do not duplicate volatile implementation status here.
- Use `docs/CURRENT_STATE.md` as the source of truth for current verification
  status and open issues.
