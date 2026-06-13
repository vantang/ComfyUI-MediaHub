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
- Provider-specific configuration nodes expose complete provider parameters.
- Provider-neutral execution nodes consume stable MediaHub request/job
  contracts. Do not put provider dropdowns or provider-specific fields into
  generic execution nodes.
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
- Provider packages must not import one another or import ComfyUI.
- Generic core/services and ComfyUI execution nodes must not contain
  provider-name branching.
- Adding or modifying a provider must not require modifying another provider.
- Register adapters by provider and operation through the minimal registry;
  do not introduce inheritance-heavy provider frameworks.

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
- Keep the API Key password input and visibility toggle on one compact row.
  User-facing examples should size this node to approximately one line.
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
- User-facing workflows must use a clear left-to-right three-region layout:
  user-owned prompt/source media inputs on the left; a portable integration
  block containing API Key, provider config, and execution nodes in the middle;
  preview/save outputs on the right. API-format smoke fixtures are not UI
  layout templates.
- Provider-specific config nodes belong under
  `MediaHub/Provider/<Provider>/<Media Family>`. Keep the `MediaHub` top level
  limited to provider-neutral media execution categories and shared inputs.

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

## ComfyUI Video Contract

ComfyUI core (since 0.3.x) provides a built-in `VIDEO` type with these nodes
in `comfy_extras/nodes_video.py`:

- `CreateVideo` — IMAGE frames + fps → VIDEO
- `SaveVideo` — VIDEO → file + preview (terminal, `OUTPUT_NODE = True`)
- `LoadVideo` — file → VIDEO
- `GetVideoComponents` — VIDEO → IMAGE frames + audio + fps

Lessons learned from T2V implementation:

- **Reuse built-in nodes.** Do not create a custom `SaveVideo` node.
  ComfyUI's `SaveVideo` already handles saving, format selection, and video
  preview in the UI.
- **Output VIDEO, not file paths.** When a node downloads or generates a video
  file, wrap it as a `VIDEO` object using `InputImpl.VideoFromFile(path)` so it
  connects directly to `SaveVideo` and other video-aware nodes.
- **Do not decode and re-encode.** If the downloaded file is already a valid
  video (MP4, etc.), pass the file directly to `InputImpl.VideoFromFile`.
  Decoding into frames and re-encoding through `CreateVideo` is wasteful and
  loses quality.
- **Import path for VIDEO types.** The correct import is
  `from comfy_api.latest import InputImpl`. This module is only available
  within ComfyUI's runtime — it is NOT importable in standalone test
  environments. Use lazy imports inside node methods, not top-level imports.
- **Async video APIs → composable pipeline.** Video generation APIs are
  typically async (submit → poll → download). Split these into separate nodes
  (e.g. Submit → QueryStatus → RetrieveVideo) rather than a single blocking
  node. ComfyUI's dataflow model handles the sequencing naturally.
- **Pipeline binding with forceInput.** Shared state like `provider` should
  flow from the first node through `RETURN_TYPES` to downstream nodes whose
  `provider` input uses `forceInput: True`. This prevents users from creating
  invalid provider combinations across the pipeline.
- **Terminal output nodes.** A workflow with no output node produces
  `prompt_no_outputs`. Use `OUTPUT_NODE = True` and `RETURN_TYPES = ()` for
  pure sink nodes. But prefer connecting to ComfyUI's built-in `SaveVideo`
  rather than creating custom terminal nodes.
- **INT vs COMBO for constrained dynamic values.** When valid values depend on
  another widget (e.g., duration depends on model+resolution), use COMBO not
  INT. INT spinners respect min/max/step and may allow invalid intermediate
  values (e.g., step=4 from min=6 produces 6,8,10 when only 6,10 are valid).
  COMBO values can be updated dynamically with `setComboValues` in JS.
- **Test mocking for ComfyUI-only imports.** Modules like `comfy_api` do not
  exist outside ComfyUI. Mock them in tests with
  `monkeypatch.setitem(sys.modules, "comfy_api.latest", mock_module)`.
- **PyAV (`av`) availability.** ComfyUI depends on PyAV for video operations.
  It is available in the ComfyUI venv but may not be in the development venv.
  Use it for frame extraction when needed, but do not assume it is always
  available at test time.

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
- Architecture tests must enforce provider isolation and prevent nodes from
  importing concrete provider modules.
- Video provider integrations use the stable default flow:
  provider config -> `MediaHub Submit Video` -> `MEDIAHUB_JOB` ->
  `MediaHub Resolve Video`.
- Treat each media family as an independent vertical capability slice. A new
  audio/music family must add its own result contract, service, typed request,
  nodes, workflows, and tests; it must not branch inside or modify image/video
  services merely to reuse their flow.

## Current Status Source

- Do not duplicate volatile implementation status here.
- Use `docs/CURRENT_STATE.md` as the source of truth for current verification
  status and open issues.
