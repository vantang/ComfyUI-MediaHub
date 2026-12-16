<p align="center">
  <img src="assets/mediahub-logo.png" width="160" alt="ComfyUI MediaHub logo">
</p>

<h1 align="center">ComfyUI MediaHub</h1>

<p align="center">
  Local ComfyUI extension for direct provider API calls. No MediaHub proxy server involved.
</p>

<p align="center">
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="https://github.com/vantang/ComfyUI-MediaHub/issues">Support and Issues</a> ·
  <a href="CONTRIBUTING.md">Contributing</a>
</p>

![ComfyUI MediaHub banner](assets/mediahub-banner.png)

## Privacy & Security

MediaHub Cloud is a local ComfyUI extension for calling external generative
media APIs. It is not a SaaS service. MediaHub does not operate a proxy, relay,
or hosted backend for your requests.

Your API requests and API keys are sent directly from your local ComfyUI runtime
to the provider you select, such as MiniMax, Agnes, Volcengine, or Alibaba Cloud
Bailian. They are not sent to any MediaHub-owned server.

However, entering an API key in a node is not secure credential storage. ComfyUI
may serialize node input values into workflow JSON or generated-media metadata.
Before sharing a workflow or generated file, remove the API key and inspect the
exported content. Environment-variable or other secure local credential input is
not implemented yet.

## Why MediaHub

MediaHub aims to bring the world's useful, popular, and capable generative
media APIs into ComfyUI through clear, composable nodes.

The number of providers currently supported is still limited by the provider
accounts and API access available to the maintainer. This is an open invitation
to the wider community: pull requests for new providers and improvements are
welcome, issue reports are valuable, and coding agents are welcome to
contribute when they follow the project's architecture and verification rules.

MediaHub keeps provider-specific configuration separate from provider-neutral
execution. This lets workflows share a stable image/video execution pipeline
without pretending that different providers have identical APIs.

## Supported Providers

Version 0.1.1 includes the following integrations:

| Provider | Image | Video |
| --- | --- | --- |
| MiniMax CN | T2I, I2I | T2V, I2V, first/last-frame video, subject-reference video |
| Agnes | Image 2.1 T2I, I2I | Video 2.0 T2V, I2V, multi-image, keyframes |
| Seed Volcengine | Seedream T2I, I2I | Seedance T2V, I2V, first/last-frame video |
| Alibaba Cloud Bailian CN | Wan image generation/editing | Wan T2V/I2V and HappyHorse T2V/I2V |
| [Fliq](docs/providers/fliq/README.md) | Seedream T2I/I2I, Nano Banana and GPT Image T2I | Seedance, HappyWan, Gemini Omni, Kling and Veo T2V, I2V and references where supported |

Provider availability, model access, pricing, regional endpoints, and accepted
parameters are controlled by each provider. Fliq workflows have passed schema
checks. Paid generation and downloads still need live verification.

## Design

Image workflow:

```text
Prompt / source image -> Provider Image Config -> MediaHub Generate Image -> Preview Image
API Key ---------------------------------------> MediaHub Generate Image
```

Video workflow:

```text
Prompt / source image -> Provider Video Config -> MediaHub Submit Video
API Key ---------------------------------------> MediaHub Submit Video

MediaHub Submit Video -> MediaHub Resolve Video -> SaveVideo
API Key -------------> MediaHub Resolve Video
```

- Provider config nodes expose documented provider parameters and validation.
- Generic execution nodes do not contain provider dropdowns or provider fields.
- Image output connects directly to ComfyUI's `Preview Image`.
- Video output connects directly to ComfyUI's built-in `SaveVideo`.
- Provider packages are isolated from ComfyUI and from one another.

## Installation

### ComfyUI Registry / Manager

Install from the ComfyUI Registry / Manager using the node ID
[`mediahub-cloud`](https://registry.comfy.org/nodes/mediahub-cloud).

As of 2026-12-16, the latest active Registry version was 0.1.0. Version
0.1.1 was pending review. See the [release status](docs/RELEASE_METADATA.md).

### Manual Installation

Clone this repository into `ComfyUI/custom_nodes`, install its dependencies
with the Python environment used by ComfyUI, and restart ComfyUI:

```bash
cd /path/to/ComfyUI/custom_nodes
git clone https://github.com/vantang/ComfyUI-MediaHub.git
/path/to/ComfyUI/python -m pip install -r ComfyUI-MediaHub/requirements.txt
```

After restart, find nodes under the `MediaHub` category. Importable workflows
for every supported provider path are available in [`examples/`](examples/).

## Quick Start

1. Import a workflow from [`examples/`](examples/).
2. Obtain an API key and model access from the selected provider.
3. Enter the key in `MediaHub API Key`.
4. Configure the provider node.
5. Queue the workflow.

Provider-specific reference snapshots and implementation notes are stored under
[`docs/providers/`](docs/providers/).

### Using Fliq

Import a [text-to-image](examples/fliq_t2i_preview.json),
[image-to-image](examples/fliq_i2i_preview.json), [text-to-video](examples/fliq_t2v_preview.json),
[image-to-video](examples/fliq_i2v_preview.json) or [reference video](examples/fliq_r2v_preview.json)
workflow. Create a key in the [Fliq console](https://letsfliq.com/docs), enter it
in `MediaHub API Key` and select a model under `MediaHub/Provider/Fliq`.
The examples use blank keys. Running with a funded key incurs [usage charges](https://letsfliq.com/models).
For local inputs select your own image in Load Image. To use a hosted image,
disconnect Load Image and enter its URL in the Fliq config node.

## API Key Security

The inline password control masks the key on screen only. Requests go directly
from your local ComfyUI runtime to the selected provider, but ComfyUI may still
serialize the API key into workflow JSON or generated-media metadata.

Before sharing a workflow or generated file:

- Remove the API key from the workflow.
- Inspect exported workflow JSON and metadata.
- Revoke and rotate any key that may have been exposed.

Environment-variable or other secure local credential input is not implemented
yet.

## Contributing

MediaHub needs more providers, tests, documentation, and real-world validation.
Human contributors and coding agents are equally welcome.

Before implementing a provider:

1. Open or reference an issue describing the provider and operations.
2. Use current official API documentation as the source of truth.
3. Preserve provider and media-family isolation.
4. Add tests, user workflows, deterministic API fixtures, and verification
   evidence.
5. Never commit provider credentials.

Read [`CONTRIBUTING.md`](CONTRIBUTING.md), [`AGENTS.md`](AGENTS.md), and
[`docs/AGENT_EXECUTION_PROTOCOL.md`](docs/AGENT_EXECUTION_PROTOCOL.md) before
making implementation changes.

## Prompt for Coding Agents

Use this prompt when asking an agent to add a provider or operation:

```text
Contribute <provider> <operation> support to ComfyUI-MediaHub.

Before editing, read AGENTS.md, docs/CURRENT_STATE.md, docs/DEVELOPMENT.md,
docs/AGENT_EXECUTION_PROTOCOL.md, and the latest ComfyUI log.

Use the provider's current official API documentation as the source of truth.
Save dated documentation evidence under docs/providers/<provider>/ and clearly
record endpoints, authentication, models, parameters, accepted values, errors,
response formats, and temporary URL behavior. Do not infer one regional API
from another.

Follow the existing architecture:
- keep provider code isolated under mediahub/providers/<provider>/;
- do not import ComfyUI or another provider from provider packages;
- keep image, video, and future media families independent;
- expose provider-specific parameters in provider config nodes;
- reuse provider-neutral execution nodes and stable request/job contracts;
- do not add extra_params or provider-name branches to generic services.

Add payload/validation/error tests, node-contract tests, user-facing workflows
under examples/, deterministic API fixtures under tests/fixtures/, and any
required frontend behavior. Run targeted tests, the full suite, static checks,
JSON validation, a restarted-ComfyUI smoke test, and explicit live provider
verification when credentials are authorized. Update docs/CURRENT_STATE.md
with reproducible evidence and remaining gaps. Never print or commit API keys.
```

## Development Verification

```bash
.venv/bin/python -m pytest -q
node --check js/mediahub.js
.venv/bin/python -m compileall -q .
for file in examples/*.json tests/fixtures/*.json; do
  .venv/bin/python -m json.tool "$file" >/dev/null
done
```

After restarting ComfyUI:

```bash
.venv/bin/python scripts/smoke_comfyui.py
```

Live provider tests consume provider credits and must be run explicitly.

## Support

Use [GitHub Issues](https://github.com/vantang/ComfyUI-MediaHub/issues) for
bugs, provider requests, compatibility reports, and implementation proposals.
Include the provider, operation, model, ComfyUI version, relevant error output,
and a redacted workflow when possible.

## License

ComfyUI MediaHub is released under the [MIT License](LICENSE).
