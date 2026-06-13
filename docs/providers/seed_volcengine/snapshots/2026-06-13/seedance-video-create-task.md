# Seedance Video Generation API — Create Task

Source: https://www.volcengine.com/docs/82379/1520757 (copied verbatim on 2026-06-13)

## Endpoint

```
POST https://ark.cn-beijing.volces.com/api/v3/contents/generations/tasks
```

## Authentication

API Key only. Obtain a long-lived API Key from the
[ARK API Key console](https://console.volcengine.com/ark/region:ark+cn-beijing/apiKey).

## Model Capabilities

- **Doubao Seedance 2.0 series** (NEW) (with audio / without audio)
  - **Multimodal reference video generation** (NEW): input reference images
    (0-9) + reference video (0-3) + reference audio (0-3) + text prompt
    (optional) → generate 1 target video. Cannot input audio alone; must have
    at least 1 reference video or image. Supports new video generation, video
    editing, video extension.
  - **I2V first-last frame**: input first frame image + last frame image + text
    prompt (optional) → generate 1 target video.
  - **I2V first frame**: input first frame image + text prompt (optional) →
    generate 1 target video.
  - **T2V**: input text prompt → generate 1 target video.

- **Doubao Seedance 1.5 pro** (with audio / without audio)
  - I2V first-last frame, I2V first frame, T2V

- **Doubao Seedance 1.0 pro**
  - I2V first-last frame, I2V first frame, T2V

- **Doubao Seedance 1.0 pro fast**
  - I2V first frame, T2V

---

## Request Parameters

### Request Body

#### model `string` (required)

Model ID. Activate model service and query Model ID. Can also use Endpoint ID.

#### content `array of objects` (required)

Input content for video generation. Supports text, images, audio, video, draft
task ID.

**Note**: Seedance 2.0 series does not support uploading reference images/videos
containing real human faces directly. Workarounds: use model-generated face
outputs, use preset virtual portraits, or use authorized real-person materials.

Supported combinations:
- Text
- Text (optional) + Image
- Text (optional) + Video
- Text (optional) + Image + Audio
- Text (optional) + Image + Video
- Text (optional) + Video + Audio
- Text (optional) + Image + Video + Audio
- Draft task ID

---

#### content — Text Object

- `type` `string` (required): must be `"text"`
- `text` `string` (required): text prompt describing desired video
  - Language: all models support Chinese/English; Seedance 2.0 series also
    supports Japanese, Indonesian, Spanish, Portuguese
  - Length: Chinese <= 500 chars, English <= 1000 words

#### content — Image Object (NEW)

- `type` `string` (required): must be `"image_url"`
- `image_url` `object` (required)
  - `url` `string` (required): image URL, Base64 encoding, or asset ID
    - URL: public image URL
    - Base64: `data:image/<format>;base64,<base64_data>` (format lowercase)
    - Asset ID: `asset://<ASSET_ID>` (from preset asset/virtual portrait library)
- `role` `string` (conditional required): image position/usage

**Single image requirements:**
- Formats: jpeg, png, webp, bmp, tiff, gif (Seedance 1.5 pro and 2.0 series
  also support heic, heif)
- Aspect ratio (w/h): (0.4, 2.5)
- Dimensions (px): (300, 6000)
- Size: < 30 MB per image; request body < 64 MB

**Image modes (mutually exclusive, cannot be mixed):**

| Mode | Models | Image count | role value |
| --- | --- | --- | --- |
| I2V first frame | All models | 1 | `first_frame` or omit |
| I2V first-last frame | Seedance 2.0 series, 1.5 pro, 1.0 pro | 2 | `first_frame` + `last_frame` |
| Multimodal reference | Seedance 2.0 series | 1-9 | `reference_image` |

Note: first-last frame images can be identical. When aspect ratios differ, first
frame takes priority; last frame is auto-cropped to match.

#### content — Video Object (NEW)

Only Seedance 2.0 series supports video input.

- `type` `string` (required): must be `"video_url"`
- `video_url` `object` (required)
  - `url` `string` (required): video URL or asset ID
    - URL: public video URL
    - Asset ID: `asset://<ASSET_ID>`
- `role` `string` (conditional required): currently only `reference_video`

**Single video requirements:**
- Formats: mp4, mov (H.264/AVC, H.265/HEVC; audio: AAC, MP3)
- Resolution: 480p, 720p, 1080p
- Duration: [2, 15] s per video; max 3 videos; total <= 15s
- Aspect ratio (w/h): [0.4, 2.5]
- Dimensions (px): [300, 6000]
- Total pixels: [409600, 2086876]
- Size: < 50 MB per video
- FPS: [24, 60]

#### content — Audio Object (NEW)

Only Seedance 2.0 series supports audio input. Cannot input audio alone; must
have at least 1 reference video or image.

- `type` `string` (required): must be `"audio_url"`
- `audio_url` `object` (required)
  - `url` `string` (required): audio URL, Base64 encoding, or asset ID
    - URL: public audio URL
    - Base64: `data:audio/<format>;base64,<base64_data>` (format lowercase)
    - Asset ID: `asset://<ASSET_ID>`
- `role` `string` (conditional required): currently only `reference_audio`

**Single audio requirements:**
- Formats: wav, mp3
- Duration: [2, 15] s per audio; max 3 audio clips; total <= 15s
- Size: < 15 MB per audio; request body < 64 MB

#### content — Draft Task Object

Only Seedance 1.5 pro supports draft (样片) feature.

- `type` `string` (required): must be `"draft_task"`
- `draft_task` `object` (required)
  - `id` `string` (required): draft task ID

Platform auto-reuses the Draft video's user inputs (model, content.text,
content.image_url, generate_audio, seed, ratio, duration, camera_fixed) to
generate the final video.

---

#### callback_url `string` (optional)

Webhook URL for task status notifications. Platform sends POST requests on
status change. Callback body structure matches the Query Task API response.

Callback statuses: `queued`, `running`, `succeeded` (retry 3x on failure),
`failed` (retry 3x on failure), `expired`.

#### return_last_frame `boolean` (default: `false`)

- `true`: return the last frame image of the generated video (png format, same
  dimensions as video, no watermark). Useful for chaining consecutive videos.
- `false`: do not return last frame.

#### service_tier `string` (default: `"default"`)

Service level. Cannot be changed after task submission. Seedance 2.0 series
only supports online inference, does not support this parameter.

- `default`: online inference, lower RPM/concurrency quota, higher timeliness.
- `flex`: offline inference, higher TPD quota, 50% price, lower timeliness
  requirements.

#### execution_expires_after `integer` (default: `172800`)

Task timeout threshold in seconds from `created_at`. Default 48 hours.
Range: [3600, 259200]. After timeout, task auto-terminated and marked `expired`.

#### generate_audio `boolean` (default: `true`)

Only for Seedance 2.0 series and Seedance 1.5 pro.

- `true`: output video includes synchronized audio (human voice, sound effects,
  background music based on prompt and visual content). Enclose dialogue in
  double quotes for better audio generation.
- `false`: output video is silent.

Note: generated audio is always mono, regardless of input audio channel count.

#### draft `boolean` (default: `false`)

Only for Seedance 1.5 pro.

- `true`: enable draft mode, generate a preview video at 480p for quick
  validation. Lower token cost. Does not support last frame return or offline
  inference.
- `false`: normal video generation.

#### tools `array of objects` (optional, NEW)

Only for Seedance 2.0 series.

- `type` `string`: tool type. `web_search` enables internet search for
  timeliness (e.g., products, weather). Adds latency.

#### safety_identifier `string` (optional, NEW)

Unique end-user identifier for policy compliance. English string, <= 64 chars,
fixed and unique per user. Recommended: hashed user ID/email.

#### priority `integer` (default: `0`, NEW)

Only for Seedance 2.0 series. Execution priority in queue. Range: [0, 9],
higher = higher priority. Affects queue order only, does not interrupt running
tasks. Only effective within same Endpoint. Not supported for `service_tier=flex`.

---

#### resolution `string` (optional)

Video resolution.

- Seedance 2.0 series, 1.5 pro: default `720p`
- Seedance 1.0 pro & pro-fast: default `1080p`

Values: `480p`, `720p`, `1080p` (Seedance 2.0 fast does not support 1080p)

#### ratio `string` (optional)

Video aspect ratio.

- Seedance 2.0 series, 1.5 pro: default `adaptive`
- Other models: T2V default `16:9`, I2V default `adaptive`

Values: `16:9`, `4:3`, `1:1`, `3:4`, `9:16`, `21:9`, `adaptive`

**adaptive rules:**
- T2V: model selects best ratio based on prompt
- I2V first/first-last frame: auto-selects based on first frame image ratio
- Multimodal reference: based on first media file (priority: video > image)
- Supported by Seedance 2.0 series, 1.5 pro; other models only for I2V

**Pixel dimensions per aspect ratio:**

| Resolution | Ratio | Seedance 1.0 series | Seedance 1.5 pro / 2.0 series |
| --- | --- | --- | --- |
| 480p | 16:9 | 864x480 | 864x496 |
| 480p | 4:3 | 736x544 | 752x560 |
| 480p | 1:1 | 640x640 | 640x640 |
| 480p | 3:4 | 544x736 | 560x752 |
| 480p | 9:16 | 480x864 | 496x864 |
| 480p | 21:9 | 960x416 | 992x432 |
| 720p | 16:9 | 1248x704 | 1280x720 |
| 720p | 4:3 | 1120x832 | 1112x834 |
| 720p | 1:1 | 960x960 | 960x960 |
| 720p | 3:4 | 832x1120 | 834x1112 |
| 720p | 9:16 | 704x1248 | 720x1280 |
| 720p | 21:9 | 1504x640 | 1470x630 |
| 1080p | 16:9 | 1920x1088 | 1920x1080 |
| 1080p | 4:3 | 1664x1248 | 1664x1248 |
| 1080p | 1:1 | 1440x1440 | 1440x1440 |
| 1080p | 3:4 | 1248x1664 | 1248x1664 |
| 1080p | 9:16 | 1088x1920 | 1080x1920 |
| 1080p | 21:9 | 2176x928 | 2206x946 |

Note: when I2V aspect ratio differs from uploaded image, image is center-cropped.

#### duration `integer` (default: `5`)

Video duration in seconds (integer only). `duration` and `frames` are
interchangeable; `frames` takes priority.

- Seedance 1.0 pro, 1.0 pro fast: [2, 12] s
- Seedance 1.5 pro: [4, 12] or `-1`
- Seedance 2.0 series: [4, 15] or `-1`

`-1`: model auto-selects appropriate duration within valid range.

#### frames `integer` (optional)

Not supported for Seedance 2.0 series or 1.5 pro. `frames` takes priority over
`duration`. Formula: frames = duration x 24. Range: [29, 289], values must
satisfy `25 + 4n` where n is a positive integer.

#### seed `integer` (default: `-1`)

Random seed. Range: [-1, 2^32 - 1]. Same seed with same request produces
similar (but not guaranteed identical) results.

#### camera_fixed `boolean` (default: `false`)

Not supported for reference image scenarios or Seedance 2.0 series.

- `true`: fix camera (platform appends "fixed camera" to prompt, effect not
  guaranteed)
- `false`: do not fix camera

#### watermark `boolean` (default: `false`)

- `false`: no watermark
- `true`: "AI生成" watermark in bottom-right corner

---

### Parameter Passing (New vs Old Style)

**New style (recommended)**: pass parameters directly in request body.
Strong validation; errors return error messages.

```json
{
  "model": "doubao-seedance-1-5-pro-251215",
  "content": [{"type": "text", "text": "A cat yawning at the camera"}],
  "resolution": "720p",
  "ratio": "16:9",
  "duration": 5,
  "seed": 11,
  "camera_fixed": false,
  "watermark": true
}
```

**Old style**: append `--[parameters]` to text prompt. Weak validation;
invalid parameters are ignored or trigger errors.

```json
{
  "model": "doubao-seedance-1-5-pro-251215",
  "content": [{"type": "text", "text": "A cat yawning at the camera --rs 720p --rt 16:9 --dur 5 --seed 11 --cf false --wm true"}]
}
```

---

## Response Parameters

### Response Body

#### id `string`

Video generation task ID. Saved for 7 days from `created_at`, auto-deleted
after. Use Query Task API to check status. On success, response includes
`video_url`.

- With `draft: true`: draft video task ID
- With `draft: false`: normal video task ID

This is an async interface. After obtaining the ID, use the
[Query Video Generation Task API](https://www.volcengine.com/docs/82379/1521309)
to check task status and retrieve the generated video URL.
