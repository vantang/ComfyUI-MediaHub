# Agent Execution Protocol

This document is the stable execution standard for extending
ComfyUI-MediaHub. Volatile implementation status belongs in
`docs/CURRENT_STATE.md`.

## Roles

### Lead Agent

The lead agent owns work where incorrect assumptions are expensive:

- Research the provider's current official documentation and OpenAPI schema.
- Distinguish regional products, endpoints, accounts, models, and field
  behavior.
- Define the task-node contract, parameter matrix, validation rules, cache
  behavior, and acceptance criteria.
- Decide whether existing abstractions are proven reusable.
- Perform final integration review and live verification.
- Update this protocol when a newly verified lesson should govern future work.

### Executor Agent

Executor agents implement a bounded provider/task contract:

- Read `AGENTS.md`, this protocol, `docs/DEVELOPMENT.md`,
  `docs/CURRENT_STATE.md`, and the task handoff before editing.
- Implement every approved useful documented parameter explicitly.
- Add focused tests and user/API workflow fixtures.
- Report unsupported or ambiguous provider behavior instead of guessing.
- Do not introduce a generic provider framework unless the lead agent has
  approved it from evidence across multiple completed providers.

## Provider Delivery Gate

A provider/task path is complete only after these stages:

1. **Official research**
   - Record the official API reference, endpoint, authentication, model list,
     parameters, accepted values, defaults, response formats, errors, and URL
     lifetime.
   - Treat MiniMax CN and MiniMax Global as separate products.
2. **Contract definition**
   - Keep media operations separate: T2I, I2I, and video are different nodes.
   - Define provider-dependent widget choices, ranges, defaults, visibility,
     validation, and cache semantics.
   - Do not use `extra_params`.
3. **Implementation**
   - Keep provider request/validation code outside the ComfyUI node contract.
   - Check HTTP and provider-level application errors.
   - Download temporary media immediately and convert it to the required
     ComfyUI media type.
4. **Regression coverage**
   - Test payload construction, validation, provider errors, media conversion,
     node contracts, package loading, and cache behavior.
   - Keep user workflows under `examples/`.
   - Keep deterministic API smoke fixtures under `tests/fixtures/`.
5. **Verification**
   - Run targeted tests, then the full static and test suite.
   - Restart ComfyUI after Python schema changes and refresh after JavaScript
     changes.
   - Run `scripts/smoke_comfyui.py` against the restarted backend.
   - Run paid live tests only through the explicit live command.
6. **Handoff**
   - Update `docs/CURRENT_STATE.md` with exact evidence and remaining gaps.
   - Write or update the next bounded task handoff.

## ComfyUI Failure-Prevention Rules

- UI workflow widget values are positional. A missing, inserted, or omitted
  widget can shift every later argument.
- `forceInput: true` inputs do not appear in UI workflow `widgets_values`.
- Numeric seed controls may add `control_after_generate`; disable it explicitly
  when the node contract does not include that extra widget.
- Never use `widget.hidden` for provider-dependent controls. Some frontend
  versions omit hidden widgets from serialization and shift later values.
- Dynamic controls must preserve serialization while changing type, drawing,
  and computed size. Reapply their state after workflow configuration, because
  `nodeCreated` alone is insufficient for imported workflows.
- Use native `PrimitiveString` or `PrimitiveStringMultiline` nodes for ordinary
  text instead of creating MediaHub-specific text nodes.
- Inline API-key masking requires a real DOM password input. Masking is visual
  only; workflow JSON and image metadata may still contain the key.
- Provider generation nodes must implement ComfyUI cache semantics explicitly.
  Random provider generation must bypass cache; fixed deterministic inputs may
  remain cacheable.
- Unit tests cannot prove workflow/schema compatibility. A restarted-backend
  smoke test is mandatory.

## Local Development Baseline

- Repository: `/Users/vantang/Projects/02_Study/ComfyUI-MediaHub`
- Development symlink:
  `/Users/vantang/ComfyUI/custom_nodes/ComfyUI-MediaHub`
- ComfyUI code:
  `/Users/vantang/ComfyUI-Installs/ComfyUI/ComfyUI`
- ComfyUI Python: `/Users/vantang/ComfyUI/.venv/bin/python3`
- ComfyUI URL: `http://127.0.0.1:8000`
- Primary startup log: `/Users/vantang/ComfyUI/user/comfyui_8000.log`
- Credentials: repository-local `.api_env`, git-ignored, mode `0600`

The current machine uses macOS/MPS and has a known unrelated NumPy/OpenCV
startup warning. Confirm that MediaHub loads independently before attributing
environment startup noise to this plugin.

## Abstraction Rule

The project deliberately starts with concrete provider/task implementations.
Extract shared code only after at least two completed implementations prove the
same contract. Similar-looking APIs are not sufficient evidence.
