# ComfyUI-MediaHub MiniMax CN T2I Design

## Goal

Provide a complete MiniMax CN Text-to-Image implementation that exposes every
documented T2I request parameter, returns Preview Image-compatible batches, and
keeps prompt and credentials decoupled from the generation node.

## Nodes

### MediaHub API Key

- Password-style inline API Key widget
- Show/Hide API Key button supplied by the frontend extension
- Outputs a normal `STRING`
- The value may still be serialized into workflow JSON

### MediaHub Text to Image

Required connected inputs:

- `api_key`: normal `STRING`
- `prompt`: normal `STRING`, maximum 1500 characters

Provider controls:

- `provider`: `MiniMax CN`
- `model`: `image-01` or `image-01-live`

Complete MiniMax CN T2I controls:

- `size_mode`: `aspect_ratio` or `custom`
- `aspect_ratio`
- `width` and `height`
- `use_seed` and `seed`
- `n`
- `response_format`
- `prompt_optimizer`
- `aigc_watermark`
- `use_style`
- `style_type`
- `style_weight`

There is no `extra_params` input. A provider must implement its documented
parameters explicitly before release.

## Provider Rules

- `custom` size sends both width and height and is only valid for `image-01`.
- Width and height are between 512 and 2048 and multiples of 8.
- `21:9` is only valid for `image-01`.
- Style is optional and only valid for `image-01-live`.
- Style type is one of 漫画, 元气, 中世纪, or 水彩.
- Style weight is greater than 0 and at most 1.
- Seed is omitted when `use_seed` is disabled.
- `n` is between 1 and 9.
- Response format is `url` or `base64`.

The frontend hides invalid or inactive controls. The backend independently
validates every rule.

## Request And Output Flow

1. Build and validate the complete provider-specific payload.
2. POST to `https://api.minimaxi.com/v1/image_generation`.
3. Validate HTTP status and `base_resp.status_code`.
4. Read all returned URL or base64 image sources.
5. Download or decode every image.
6. Convert images to one RGB float32 `[B, H, W, C]` tensor in the `0..1` range.

Outputs:

- `image`: ComfyUI `IMAGE` batch
- `image_urls`: JSON array of all URLs, or `[]` for base64 responses
- `raw_json`: formatted provider response

## Frontend Behavior

The ComfyUI frontend extension:

- adds API Key Show/Hide behavior
- removes `21:9` when `image-01-live` is selected
- disables custom sizing for `image-01-live`
- shows width and height only for custom sizing
- shows seed only when enabled
- shows style controls only when enabled for `image-01-live`

## Verification

- Request payload and provider-rule tests
- URL and base64 response tests
- Multi-image tensor batch tests
- Node contract and isolated package-load tests
- JavaScript syntax check
- Workflow JSON validation
- Live ComfyUI `/object_info` verification after restart
