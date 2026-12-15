# Fliq

Reviewed on 2026-12-16 against the [API guide](https://letsfliq.com/docs)
and the API tabs of the [model catalog](https://letsfliq.com/models).
The service host is `https://api.letsfliq.com`. All requests to the API use
the user's Fliq bearer token. Media downloads use the returned URL without
an Authorization header. Every queue action can create a billable request.

## Images

| Model family and API reference | Accepted inputs | Output controls |
| --- | --- | --- |
| [Seedream 5.5](https://letsfliq.com/models/seedream-5.5/api), [5.0 Pro](https://letsfliq.com/models/seedream-5.0-pro/api), [Flash](https://letsfliq.com/models/seedream-5.0-flash/api) | Prompt and up to 10 images | 1K, 1.5K, 2K, custom dimensions, opaque or transparent |
| [Seedream 5.0 Lite](https://letsfliq.com/models/seedream-5.0-lite/api) | Prompt and up to 14 images | 2K, 3K, 4K, custom dimensions |
| [Nano Banana 2.1](https://letsfliq.com/models/gemini-nano-banana-2.1/api), [2](https://letsfliq.com/models/gemini-3.1-flash-image/api), [2 Lite](https://letsfliq.com/models/gemini-3.1-flash-lite-image/api), [Pro](https://letsfliq.com/models/gemini-3-pro-image/api) | Prompt | Aspect ratio and resolution. 1K for Lite, 1K/2K/4K for others, also 0.5K for 2 |
| GPT Image 2.6 [Sunburst](https://letsfliq.com/models/gpt-image-2.6-sunburst/api) and [Flare](https://letsfliq.com/models/gpt-image-2.6-flare/api), 2.5 [Sunburst](https://letsfliq.com/models/gpt-image-2.5-sunburst/api) and [Flare](https://letsfliq.com/models/gpt-image-2.5-flare/api) | Prompt | Size, quality, background, moderation and 2.6 complexity |

Seedream uses a synchronous POST to `/api/v3/images/generations` with
`model`, `prompt`, `size` (default 2K) and optional `image` string or array.
Use dimensions near a supported preset, for example `2816x1584`. The service
normalizes dimensions to a supported ratio. MediaHub previews RGB. Save the
original file from the result URL to retain transparency.

Nano Banana and GPT Image use POST `/v1/images/generations` with 1–10 outputs
(default 1). Only Seedream documents image references on these endpoints.
Both routes return `data[].url`. Generate Image downloads the files immediately.

## Video

| Model family and API reference | Duration | Resolution | References |
| --- | --- | --- | --- |
| [Seedance 2.5](https://letsfliq.com/models/seedance-2.5/api), [Draft](https://letsfliq.com/models/seedance-2.5-draft/api) | 4–30 s | 480p to 4K, draft 480p | 30 images, 10 videos, 10 audio |
| [Seedance 2.5 Flash](https://letsfliq.com/models/seedance-2.5-flash/api) | 4–30 s | 480p, 720p | 10 images, 5 videos, 5 audio |
| [Seedance 2.0](https://letsfliq.com/models/seedance-2.0/api), [Fast](https://letsfliq.com/models/seedance-2.0-fast/api), [Mini](https://letsfliq.com/models/seedance-2.0-mini/api) | 4–15 s | 480p to 4K, Fast and Mini up to 720p | 9 images, 3 videos, 3 audio, 12 total. Include a visual reference |
| [HappyWan](https://letsfliq.com/models/happywan/api), [Prime](https://letsfliq.com/models/happywan-prime/api) | 2–45 s | 480p to 1080p | 50 images, 10 videos, 10 audio |
| [Gemini Omni Flash](https://letsfliq.com/models/gemini-omni-1.2-flash/api) | 3–15 s | 360p, 720p, 1080p, 4k | 6 images |
| [Kling 4.0](https://letsfliq.com/models/kling-4.0/api), [Flash](https://letsfliq.com/models/kling-4.0-flash/api) | 3–30 s, Flash 3–20 s | 720p to 4K, Flash 720p | 10 images, 5 videos. Flash takes a first frame only in frame mode |
| [Veo 3.1](https://letsfliq.com/models/veo-3.1-generate-001/api), [Fast](https://letsfliq.com/models/veo-3.1-fast-generate-001/api), [Lite](https://letsfliq.com/models/veo-3.1-lite-generate-001/api) | 4, 6, 8 s | 720p, 1080p, also 4K for standard | 3 images for standard and Fast. Lite supports text input |

Select a Fliq configuration node under `MediaHub/Provider/Fliq/Video`.
Use Image to Video for a first frame and optional last frame. For each
frame, connect one IMAGE or supply one URL. Reference to Video accepts a
batch of images and one URL per line for each supported media type. Local
images use inline JPEG data URLs. HTTP(S) links are the documented input
form. Inline acceptance per model still needs live verification.

Seedance posts to `/api/v3/contents/generations/tasks`. The default config
uses 720p, 5 seconds and audio. Frame inputs use adaptive ratio. Draft sets
`draft=true` on the 2.5 model. Optional callbacks receive status changes
and result links. Use a trusted callback address. Resolve Video still polls.
Other models post to `/v1/videos`. HappyWan edit and extend require a video
URL and adaptive ratio. Edit preserves input duration with `-1`. Check
HappyWan audio and video lengths before submission (2–45 seconds per clip,
45 seconds total per kind). Referenced video seconds can incur charges.

Both endpoints return an ID. Resolve Video polls GET on the original path
with the ID appended. Seedance moves through queued/running to succeeded
with `content.video_url`. The other models use queued/in_progress and
completed with `url`. Failed, expired and cancelled end polling. Save the
result with SaveVideo. Seedance and Seedream result links expire after 24
hours. Seedance 2.5 and draft links allow 100 downloads. V1 file retention
depends on plan (7–30 days).

## Verification and errors

Check the API error code and message. 400 usually indicates invalid inputs
or moderation, 401 a key problem, 403 balance or permissions, 404 model or
task availability, and 429 quota or concurrency. Check Usage before
resubmitting a timed-out job. Submission is never retried automatically.

Run `python scripts/smoke_comfyui.py --fliq` against a fresh ComfyUI with
`example.png` in its input directory. For **five paid requests**, put
`FLIQ_API_KEY` in a private, ignored `.api_env` and append `--live`.
Use only images you intend to send to the provider. Remove keys from
workflows and generated metadata before sharing.
