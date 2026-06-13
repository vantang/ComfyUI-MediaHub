# Seedream Image Generation API

Source: https://www.volcengine.com/docs/82379/1541523 (copied verbatim on 2026-06-13)

## Endpoint

```
POST https://ark.cn-beijing.volces.com/api/v3/images/generations
```

## Authentication

API Key only. Obtain a long-lived API Key from the
[ARK API Key console](https://console.volcengine.com/ark/region:ark+cn-beijing/apiKey).

## Model Overview

Image generation models include Seedream 5.0 lite, Seedream 4.5, Seedream 4.0,
and Seedream 3.0-t2i. Different models support different image generation
capabilities.

### doubao seedream 5.0 lite (NEW), doubao seedream 4.5/4.0

- **Image Series (组图)**: set `sequential_image_generation` to `auto`
  - Multi-image reference: input 2-14 reference images + text prompt → generate
    a series of related images (input ref count + output count <= 15)
  - Single-image reference: input 1 reference image + text prompt → generate up
    to 14 related images
  - Text-only: input text prompt → generate up to 15 related images
- **Single Image**: set `sequential_image_generation` to `disabled`
  - Multi-image reference: input 2-14 reference images + text prompt → generate
    1 image
  - Single-image reference: input 1 reference image + text prompt → generate 1
    image
  - Text-only: input text prompt → generate 1 image

### doubao seedream 3.0-t2i

- Text-to-image only (no image input)

---

## Request Parameters

### Request Body

#### model `string` (required)

The Model ID to call. Obtain from
[Model List](https://www.volcengine.com/docs/82379/1330310?lang=zh#9df4d9fd)
after activating the model service. Can also use an Endpoint ID.

#### prompt `string` (required)

Prompt for image generation. Supports Chinese and English.
Recommended: <= 300 Chinese characters or <= 600 English words.
(Prompt guide: [Seedream 4.0-5.0 Prompt Guide](https://www.volcengine.com/docs/82379/1829186))

#### image `string|array` (optional)

Input image information. Supports URL or Base64 encoding.

- doubao-seedream-5.0-lite/4.5/4.0: supports single or multiple image input
  (up to 14 reference images)
- Image URL: must be publicly accessible
- Base64: format `data:image/<format>;base64,<base64_data>` (format in
  lowercase, e.g. `data:image/png;base64,<base64_image>`)

**Single image requirements:**
- Formats: jpeg, png (5.0-lite/4.5/4.0 also support webp, bmp, tiff, gif,
  heic, heif)
- Aspect ratio (width/height): [1/16, 16] (for 5.0-lite/4.5/4.0)
- Min dimension: > 14 px
- Max size: 30 MB
- Max total pixels: 6000x6000 = 36,000,000 px (per single image)

#### size `string` (optional)

Output image size. Two modes (cannot be mixed):

**Mode 1: Resolution tier** (describe aspect ratio in prompt, model decides):
- 5.0-lite: `2K`, `3K`, `4K`
- 4.5: `2K`, `4K`
- 4.0: `1K`, `2K`, `4K`

**Mode 2: Explicit pixel dimensions** (`WxH` format):

| Model | Default | Total pixel range | Aspect ratio range |
| --- | --- | --- | --- |
| 5.0-lite | 2048x2048 | [3686400, 16777216] | [1/16, 16] |
| 4.5 | 2048x2048 | [3686400, 16777216] | [1/16, 16] |
| 4.0 | 2048x2048 | [921600, 16777216] | [1/16, 16] |
| 3.0-t2i | 1024x1024 | [262144, 4194304] (512x512 to 2048x2048) | — |

**Recommended sizes for 5.0-lite / 4.5:**

| Resolution | Aspect | Pixels |
| --- | --- | --- |
| 2K | 1:1 | 2048x2048 |
| 2K | 4:3 | 2304x1728 |
| 2K | 3:4 | 1728x2304 |
| 2K | 16:9 | 2848x1600 |
| 2K | 9:16 | 1600x2848 |
| 2K | 3:2 | 2496x1664 |
| 2K | 2:3 | 1664x2496 |
| 2K | 21:9 | 3136x1344 |
| 3K | 1:1 | 3072x3072 |
| 3K | 4:3 | 3456x2592 |
| 3K | 3:4 | 2592x3456 |
| 3K | 16:9 | 4096x2304 |
| 3K | 9:16 | 2304x4096 |
| 3K | 2:3 | 2496x3744 |
| 3K | 3:2 | 3744x2496 |
| 3K | 21:9 | 4704x2016 |
| 4K | 1:1 | 4096x4096 |
| 4K | 3:4 | 3520x4704 |
| 4K | 4:3 | 4704x3520 |
| 4K | 16:9 | 5504x3040 |
| 4K | 9:16 | 3040x5504 |
| 4K | 2:3 | 3328x4992 |
| 4K | 3:2 | 4992x3328 |
| 4K | 21:9 | 6240x2656 |

**Recommended sizes for 4.0:**

| Resolution | Aspect | Pixels |
| --- | --- | --- |
| 1K | 1:1 | 1024x1024 |
| 1K | 4:3 | 1152x864 |
| 1K | 3:4 | 864x1152 |
| 1K | 16:9 | 1280x720 |
| 1K | 9:16 | 720x1280 |
| 1K | 3:2 | 1248x832 |
| 1K | 2:3 | 832x1248 |
| 1K | 21:9 | 1512x648 |
| 2K | 1:1 | 2048x2048 |
| 2K | 4:3 | 2304x1728 |
| 2K | 3:4 | 1728x2304 |
| 2K | 16:9 | 2848x1600 |
| 2K | 9:16 | 1600x2848 |
| 2K | 3:2 | 2496x1664 |
| 2K | 2:3 | 1664x2496 |
| 2K | 21:9 | 3136x1344 |
| 4K | 1:1 | 4096x4096 |
| 4K | 3:4 | 3520x4704 |
| 4K | 4:3 | 4704x3520 |
| 4K | 16:9 | 5504x3040 |
| 4K | 9:16 | 3040x5504 |
| 4K | 2:3 | 3328x4992 |
| 4K | 3:2 | 4992x3328 |
| 4K | 21:9 | 6240x2656 |

**Recommended sizes for 3.0-t2i:**

| Aspect | Pixels |
| --- | --- |
| 1:1 | 1024x1024 |
| 4:3 | 864x1152 |
| 3:4 | 1152x864 |
| 16:9 | 1280x720 |
| 9:16 | 720x1280 |
| 2:3 | 1248x832 |
| 3:2 | 832x1248 |
| 21:9 | 1512x648 |

#### sequential_image_generation `string` (default: `disabled`)

Only for doubao-seedream-5.0-lite/4.5/4.0.

Controls whether image series (组图) generation is enabled.

- `auto`: model decides whether to return a series and how many images based
  on the prompt
- `disabled`: model generates a single image

#### sequential_image_generation_options `object` (optional)

Only for doubao-seedream-5.0-lite/4.5/4.0. Only effective when
`sequential_image_generation` is `auto`.

Properties:
- `max_images` `integer` (default: 15, range: [1, 15]): maximum number of
  images to generate. Actual count also limited by: input ref count + output
  count <= 15.

#### tools `array of object` (optional, NEW)

Only for doubao-seedream-5.0-lite.

Configure tools the model can call.

Properties:
- `type` `string`: tool type. `web_search` enables internet search to improve
  timeliness (e.g. products, weather). Adds latency. Actual search count
  available in `usage.tool_usage.web_search`.

#### stream `boolean` (default: `false`)

Only for doubao-seedream-5.0-lite/4.5/4.0.

- `false`: non-streaming, return all images after generation completes
- `true`: streaming, return each image as it is generated

#### guidance_scale `float` (optional)

NOT supported for doubao-seedream-5.0-lite/4.5/4.0.

Controls how closely the output matches the prompt (text weight). Higher values
= less freedom, stronger prompt adherence.

Range: [1, 10]

#### output_format `string` (default: `jpeg`, NEW)

Only for doubao-seedream-5.0-lite.

- `png`
- `jpeg`

doubao-seedream-4.5/4.0 default to jpeg, not configurable.

#### response_format `string` (default: `url`)

Output format for generated images.

- `url`: image download URL (valid for 24 hours after generation, download
  promptly)
- `b64_json`: Base64-encoded JSON string

#### watermark `boolean` (default: `true`)

Whether to add watermark to generated images.

- `false`: no watermark
- `true`: add "AI生成" watermark in bottom-right corner

#### optimize_prompt_options `object` (optional)

Only for doubao-seedream-5.0-lite/4.5/4.0.

Prompt optimization configuration.

Properties:
- `mode` `string` (default: `standard`): optimization mode
  - `standard`: higher quality, longer latency
  - `fast`: faster, lower quality (not supported for 5.0-lite/4.5 currently)

---

## Response Parameters

### Non-streaming Response

#### model `string`

Model ID used for this request (`model_name-version`).

#### created `integer`

Unix timestamp (seconds) when the request was created.

#### data `array`

Generated image information.

Note: for doubao-seedream-5.0-lite/4.5/4.0 image series, if one image fails:
- Content moderation failure: continues to next image (does not stop series)
- Internal service error (500): stops generating remaining images

Possible types:

**Success object:**
- `url` `string`: image URL (when `response_format` = `url`). Valid for 24
  hours.
- `b64_json` `string`: Base64 data (when `response_format` = `b64_json`).
- `size` `string`: pixel dimensions as `WxH` (only for 5.0-lite/4.5/4.0).

**Error object:**
- `error.code`: error code (see error code docs)
- `error.message`: error description

#### tools `array of object`

Configured tools for this request.

Properties:
- `type` `string`: tool type (e.g. `web_search`)

#### usage `object`

Usage information.

- `generated_images` `integer`: number of successfully generated images
  (failed images not counted; billing only for successful images)
- `output_tokens` `integer`: token count for generated images. Formula:
  `sum(image_width * image_height) / 256`, rounded up.
- `total_tokens` `integer`: total tokens consumed. Currently same as
  `output_tokens` (input tokens not counted).
- `tool_usage.web_search` `integer`: number of web search calls (only when
  web search enabled)

#### error `object`

Top-level error information (when the entire request fails).

- `error.code` `string`: error code
- `error.message` `string`: error description

### Streaming Response

See [streaming documentation](https://www.volcengine.com/docs/82379/1824137?lang=zh).

---

## Notes

- Image URLs are valid for 24 hours. Download promptly.
- For I2I, the `image` parameter accepts a single string or an array of strings.
- Total pixel constraints apply to the product of width and height, not to
  individual dimensions.
- The `size` parameter modes (resolution tier vs explicit pixels) cannot be
  mixed.
- `guidance_scale` is NOT supported for 5.0-lite/4.5/4.0 models.
- `sequential_image_generation`, `stream`, `optimize_prompt_options`, `tools`,
  and `output_format` are only available for specific model versions as noted.
