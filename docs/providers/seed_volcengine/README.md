# Seed Volcengine API Documentation Snapshots

This directory stores local snapshots of Seed Volcengine (火山方舟 ARK) API
documentation for architecture research and implementation verification.

Provider name: **Seed Volcengine**
API platform: [火山方舟 (Volcano Ark)](https://www.volcengine.com/docs/82379/)
Authentication: `ARK_API_KEY` (Bearer token)
Base URL: `https://ark.cn-beijing.volces.com/api/v3`

## Snapshot Index

Snapshot date: **2026-06-13**

| Local snapshot | Original documentation |
| --- | --- |
| `snapshots/2026-06-13/seedream-image-api.md` | <https://www.volcengine.com/docs/82379/1541523> (Seedream image generation API) |
| `snapshots/2026-06-13/seedance-video-create-task.md` | <https://www.volcengine.com/docs/82379/1520757> (Seedance create video task API) |
| `snapshots/2026-06-13/seedance-video-query-task.md` | <https://www.volcengine.com/docs/82379/1521309> (Seedance query video task API) |

The snapshot files preserve the copied documentation verbatim. Do not silently
edit them to match implementation behavior. Add a newer dated snapshot when the
official documentation changes.

## Provider Overview

Seed Volcengine is ByteDance's developer-facing AI platform (火山方舟/ARK) for
visual generation. It exposes Seedream (image) and Seedance (video) models
through a unified REST API with OpenAI-compatible response patterns.

### Image Generation (Seedream)

- Endpoint: `POST /images/generations`
- Models: `doubao-seedream-5-0-260128`, `doubao-seedream-4-5-251128`, `doubao-seedream-4-0-250828`
- Supports T2I and I2I through the same endpoint (image parameter presence)
- Supports multi-image reference (up to 14 images) for 5.0-lite/4.5/4.0
- Supports image series (组图) generation for 5.0-lite/4.5/4.0
- Synchronous response (not async)

### Video Generation (Seedance)

- Create task: `POST /contents/generations/tasks`
- Query task: `GET /contents/generations/tasks/{id}`
- Models: `doubao-seedance-1-0-pro-250528`, `doubao-seedance-1-0-pro-fast-251015`, `doubao-seedance-1-5-pro-251215`, `doubao-seedance-2-0-260128`, `doubao-seedance-2-0-fast-260128`
- Supports T2V, I2V (first frame), I2V (first-last frame), multimodal reference
  (Seedance 2.0 series: images + video + audio)
- Content array with text/image_url/video_url/audio_url types
- Asynchronous workflow: create task → poll status → download video URL
- Task statuses: `queued`, `running`, `succeeded`, `failed`, `expired`, `cancelled`
- Video URL valid for 24 hours; task record saved for 7 days
- Key parameters: `resolution` (480p/720p/1080p), `ratio` (16:9/4:3/1:1/3:4/9:16/21:9/adaptive),
  `duration` (model-dependent), `seed`, `watermark`, `generate_audio` (2.0/1.5 pro only)
- Seedance 2.0 series supports: multimodal reference (images+video+audio),
  web search tool, priority queue, audio generation
- Seedance 1.5 pro supports: draft (样片) mode, audio generation
- Two parameter passing styles: new (request body, strong validation) and
  old (prompt suffix `--params`, weak validation)

## Verification Warning

Documentation snapshots are research evidence, not proof of live API behavior.
Before implementation, verify request placement, response shape, and task
lifecycle with focused API probes, then record the verified contract separately
from these raw snapshots.
