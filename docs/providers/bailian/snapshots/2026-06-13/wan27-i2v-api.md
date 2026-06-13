# 万相2.7 图生视频模型

Source: https://bailian.console.aliyun.com/cn-beijing?tab=api#/api/?type=model&url=3025059
(copied verbatim on 2026-06-13)

万相2.7-图生视频模型全新升级，支持多模态输入（文本/图像/音频/视频），
可完成首帧生视频、首尾帧生视频、视频续写三大任务。

## 模型

- `wan2.7-i2v-2026-04-25`

## 端点

与 T2V 共用同一端点。

### 北京

```
POST https://dashscope.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis
```

### 查询

```
GET https://dashscope.aliyuncs.com/api/v1/tasks/{task_id}
```

### 请求头

- `Content-Type: application/json`（必选）
- `Authorization: Bearer sk-xxxx`（必选）
- `X-DashScope-Async: enable`（必选）

---

## 请求体

### model `string`（必选）

`wan2.7-i2v-2026-04-25`

### input `object`（必选）

- `prompt` `string`（可选）：文本提示词，支持中英文，不超过5000字符。
- `negative_prompt` `string`（可选）：反向提示词，不超过500字符。
- `media` `array`（必选）：媒体素材列表。

#### media 数组

每个元素包含 `type` 和 `url` 字段。

##### type 可选值

- `first_frame`：首帧图像
- `last_frame`：尾帧图像
- `driving_audio`：驱动音频
- `first_clip`：首视频片段（用于视频续写）

每种 type 最多出现一次。

##### url 支持格式

- 公网 URL（HTTP/HTTPS）
- 临时 OSS URL（需通过上传文件获取）
- Base64 编码：`data:{MIME_type};base64,{base64_data}`

##### 素材组合（互斥场景）

| 场景 | media 组合 |
| --- | --- |
| 首帧生视频 | `first_frame` |
| 首帧+音频 | `first_frame` + `driving_audio` |
| 首尾帧生视频 | `first_frame` + `last_frame` |
| 首尾帧+音频 | `first_frame` + `last_frame` + `driving_audio` |
| 视频续写 | `first_clip` |
| 视频续写+尾帧 | `first_clip` + `last_frame` |

##### 图像限制（first_frame / last_frame）

- 格式：JPEG、JPG、PNG（不支持透明通道）、BMP、WEBP
- 分辨率：宽高 [240, 8000] 像素
- 宽高比：1:8 ~ 8:1
- 大小：不超过 20MB

##### 音频限制（driving_audio）

- 格式：wav、mp3
- 时长：2-30s
- 大小：不超过 15MB
- 超过 duration 自动截取前N秒
- 不提供则模型自动生成背景音乐/音效

##### 视频限制（first_clip）

- 格式：mp4、mov
- 时长：2-10s
- 分辨率：宽高 [240, 4096] 像素
- 宽高比：1:8 ~ 8:1
- 大小：不超过 100MB

### parameters `object`（可选）

- `resolution` `string`（可选）：`720P`、`1080P`（默认）。
- `duration` `integer`（可选）：[2, 15]，默认5。单位秒。
  - 视频续写场景：输出总时长 = duration，超出部分由模型续写生成。
- `prompt_extend` `boolean`（可选）：prompt 智能改写，默认true。
- `watermark` `boolean`（可选）：水印，默认false。
- `seed` `integer`（可选）：[0, 2147483647]。

---

## 响应

### 创建任务成功

```json
{
  "output": {
    "task_status": "PENDING",
    "task_id": "0385dc79-5ff8-4d82-bcb6-xxxxxx"
  },
  "request_id": "4909100c-7b5a-9f92-bfe5-xxxxxx"
}
```

### 查询成功

```json
{
  "request_id": "2ca1c497-f9e0-449d-9a3f-xxxxxx",
  "output": {
    "task_id": "af6efbc0-4bef-4194-8246-xxxxxx",
    "task_status": "SUCCEEDED",
    "submit_time": "2025-09-25 11:07:28.590",
    "scheduled_time": "2025-09-25 11:07:35.349",
    "end_time": "2025-09-25 11:17:11.650",
    "orig_prompt": "原始prompt",
    "video_url": "https://dashscope-result-sh.oss-cn-shanghai.aliyuncs.com/xxx.mp4?Expires=xxx"
  },
  "usage": {
    "duration": 15,
    "input_video_duration": 0,
    "output_video_duration": 15,
    "video_count": 1,
    "SR": 720
  }
}
```

### 任务状态

PENDING → RUNNING → SUCCEEDED / FAILED / CANCELED / UNKNOWN

- `output.video_url`：视频URL，MP4（H.264），24小时有效。
- 视频宽高比尽量与输入素材保持一致。

---

## 宽高比说明

输出视频宽高比由输入素材（首帧或首视频片段）决定，但无法保证严格等于
输入比例。视频长宽必须为16的倍数，系统会自动微调至最接近的合法分辨率。

## 计费

- 按输出视频时长（秒）计费。
- 调用失败不产生费用。
