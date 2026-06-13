# Bailian (百炼) API Documentation Snapshots

This directory stores local snapshots of Alibaba Cloud Bailian (百炼) API
documentation for architecture research and implementation verification.

Provider name: **Bailian**
API platform: [阿里云百炼 (DashScope)](https://bailian.console.aliyun.com/)
Authentication: `DASHSCOPE_API_KEY` (Bearer token)
Base URL (Beijing): `https://dashscope.aliyuncs.com/api/v1`

## Snapshot Index

Snapshot date: **2026-06-13**

| Local snapshot | Original documentation |
| --- | --- |
| `snapshots/2026-06-13/wan27-image-api.md` | <https://bailian.console.aliyun.com/cn-beijing?tab=api#/api/?type=model&url=3026980> (万相2.7图像生成与编辑) |
| `snapshots/2026-06-13/wan27-t2v-api.md` | <https://bailian.console.aliyun.com/cn-beijing?tab=api#/api/?type=model&url=2865250> (万相2.7文生视频) |
| `snapshots/2026-06-13/wan27-i2v-api.md` | <https://bailian.console.aliyun.com/cn-beijing?tab=api#/api/?type=model&url=3025059> (万相2.7图生视频) |
| `snapshots/2026-06-13/happyhorse-t2v-api.md` | <https://bailian.console.aliyun.com/cn-beijing?tab=api#/api/?type=model&url=3029820> (HappyHorse文生视频) |
| `snapshots/2026-06-13/happyhorse-i2v-api.md` | <https://bailian.console.aliyun.com/cn-beijing?tab=api#/api/?type=model&url=3029821> (HappyHorse图生视频) |
| `snapshots/2026-06-13/happyhorse-r2v-api.md` | <https://bailian.console.aliyun.com/cn-beijing?tab=api#/api/?type=model&url=3030778> (HappyHorse参考生视频) |
| `snapshots/2026-06-13/happyhorse-video-edit-api.md` | <https://bailian.console.aliyun.com/cn-beijing?tab=api#/api/?type=model&url=3030779> (HappyHorse视频编辑) |
| `snapshots/2026-06-13/wan27-r2v-api.md` | <https://bailian.console.aliyun.com/cn-beijing?tab=api#/api/?type=model&url=3001146> (万相2.7参考生视频) |
| `snapshots/2026-06-13/wan27-videoedit-api.md` | <https://bailian.console.aliyun.com/cn-beijing?tab=api#/api/?type=model&url=3021842> (万相2.7视频编辑) |

The snapshot files preserve the copied documentation verbatim. Do not silently
edit them to match implementation behavior. Add a newer dated snapshot when the
official documentation changes.

## Provider Overview

Bailian is Alibaba Cloud's AI platform (百炼/DashScope) for generative media.
It exposes Wan (万相) image generation models through a unified REST API.

### Image Generation (Wan 2.7)

- Synchronous: `POST /services/aigc/multimodal-generation/generation`
- Async create: `POST /services/aigc/image-generation/generation`
  (header `X-DashScope-Async: enable`)
- Async query: `GET /tasks/{task_id}`
- Models: `wan2.7-image-pro` (4K T2I), `wan2.7-image` (faster, max 2K)
- T2I and I2I use the same endpoint and request structure
- Supports multi-image reference (up to 9 images)
- Supports series generation (`enable_sequential`)
- Supports interactive editing (`bbox_list`)
- Supports custom color palette (`color_palette`)

### Video Generation (Wan 2.7)

T2V and I2V share the same endpoints.

- Async create: `POST /services/aigc/video-generation/video-synthesis`
  (header `X-DashScope-Async: enable`)
- Async query: `GET /tasks/{task_id}` (same query endpoint as image)
- T2V model: `wan2.7-t2v`
- I2V model: `wan2.7-i2v-2026-04-25`
- HappyHorse T2V model: `happyhorse-1.0-t2v` (same endpoints, different params)
- HappyHorse I2V model: `happyhorse-1.0-i2v` (first_frame only, no ratio param)
- HappyHorse R2V model: `happyhorse-1.0-r2v` (multi-image reference, 1-9 images,
  prompt uses [Image N] to reference)
- HappyHorse Video Edit model: `happyhorse-1.0-video-edit` (video + optional
  reference images, audio_setting for origin audio preservation)
- Wan 2.7 R2V model: `wan2.7-r2v` (reference_image + reference_video with
  reference_voice, first_frame, negative_prompt, prompt_extend, ratio 5种)
- Wan 2.7 Video Edit model: `wan2.7-videoedit` (video + 0-4 reference_image,
  negative_prompt, ratio, audio_setting, prompt_extend, duration default 0)
- Both support: prompt, negative_prompt, resolution, duration, prompt_extend,
  watermark, seed
- T2V supports audio input (`input.audio_url`) and auto sound generation
- I2V supports `input.media[]` array with typed entries:
  - `first_frame`: first frame image
  - `last_frame`: last frame image
  - `driving_audio`: driving audio
  - `first_clip`: first video clip (video continuation)
- I2V combinations: first_frame, first_frame+audio, first_frame+last_frame,
  first_frame+last_frame+audio, first_clip, first_clip+last_frame
- Duration: 2-15 seconds, default 5
- Resolution: 720P, 1080P (default)
- Response: `output.video_url` directly (not in choices array)
- T2V ratios: 16:9 (default), 9:16, 1:1, 4:3, 3:4 (explicit)
- I2V ratio: determined by input media aspect ratio (auto)

## Verification Warning

Documentation snapshots are research evidence, not proof of live API behavior.
Before implementation, verify request placement, response shape, and task
lifecycle with focused API probes, then record the verified contract separately
from these raw snapshots.
