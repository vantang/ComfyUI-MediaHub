# 万相2.7 文生视频模型

Source: https://bailian.console.aliyun.com/cn-beijing?tab=api#/api/?type=model&url=2865250
(copied verbatim on 2026-06-13)

万相2.7-文生视频模型基于文本提示词，生成一段流畅的视频。

## 适用范围

- 模型、Endpoint URL 和 API Key 均属于同一地域，跨地域调用将会失败。
- 北京和新加坡地域拥有独立的 API Key 与请求地址，不可混用。

---

## HTTP调用

此接口为新版协议，仅支持 wan2.7 模型。API采用异步调用，流程：创建任务 → 轮询获取。

### 步骤1：创建任务

#### 北京

```
POST https://dashscope.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis
```

#### 新加坡

```
POST https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis
```

### 请求头（Headers）

- `Content-Type` `string`（必选）：`application/json`
- `Authorization` `string`（必选）：`Bearer sk-xxxx`
- `X-DashScope-Async` `string`（必选）：`enable`

### 请求体（Request Body）

#### model `string`（必选）

模型名称。示例值：`wan2.7-t2v`。

#### input `object`（必选）

- `prompt` `string`（必选）：文本提示词。支持中英文，wan2.7-t2v 不超过5000字符。
- `negative_prompt` `string`（可选）：反向提示词，不超过500字符。
- `audio_url` `string`（可选）：音频文件URL。
  - 格式：wav、mp3
  - 时长：2-30s
  - 大小：不超过15MB
  - 若音频长度超过 duration，自动截取前N秒。
  - 若不提供，模型自动生成匹配的背景音乐或音效。

#### parameters `object`（可选）

- `resolution` `string`（可选）：分辨率档位。
  - wan2.7-t2v：`720P`、`1080P`。默认 `1080P`。

- `ratio` `string`（可选）：宽高比。
  - `16:9`（默认）、`9:16`、`1:1`、`4:3`、`3:4`

- 分辨率对应像素值：

| 分辨率 | 宽高比 | 输出分辨率 |
| --- | --- | --- |
| 720P | 16:9 | 1280*720 |
| 720P | 9:16 | 720*1280 |
| 720P | 1:1 | 960*960 |
| 720P | 4:3 | 1104*832 |
| 720P | 3:4 | 832*1104 |
| 1080P | 16:9 | 1920*1080 |
| 1080P | 9:16 | 1080*1920 |
| 1080P | 1:1 | 1440*1440 |
| 1080P | 4:3 | 1648*1248 |
| 1080P | 3:4 | 1248*1648 |

- `duration` `integer`（可选）：视频时长，单位秒。wan2.7-t2v：[2, 15]，默认5。
- `prompt_extend` `boolean`（可选）：是否开启prompt智能改写。默认true。
- `watermark` `boolean`（可选）：是否添加水印。默认false。
- `seed` `integer`（可选）：随机数种子，[0, 2147483647]。

### 响应参数（创建任务成功）

```json
{
  "output": {
    "task_status": "PENDING",
    "task_id": "0385dc79-5ff8-4d82-bcb6-xxxxxx"
  },
  "request_id": "4909100c-7b5a-9f92-bfe5-xxxxxx"
}
```

### 响应参数（异常）

```json
{
  "code": "InvalidApiKey",
  "message": "No API-key provided.",
  "request_id": "7438d53d-6eb8-4596-8835-xxxxxx"
}
```

---

### 步骤2：查询任务结果

#### 北京

```
GET https://dashscope.aliyuncs.com/api/v1/tasks/{task_id}
```

#### 新加坡

```
GET https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/tasks/{task_id}
```

请求头：仅 `Authorization: Bearer sk-xxxx`

轮询建议：15秒间隔。任务状态流转：PENDING → RUNNING → SUCCEEDED / FAILED。

### 响应参数（查询成功）

```json
{
  "request_id": "caa62a12-8841-41a6-8af2-xxxxxx",
  "output": {
    "task_id": "eff1443c-ccab-4676-aad3-xxxxxx",
    "task_status": "SUCCEEDED",
    "submit_time": "2025-09-29 14:18:52.331",
    "scheduled_time": "2025-09-29 14:18:59.290",
    "end_time": "2025-09-29 14:23:39.407",
    "orig_prompt": "原始prompt",
    "video_url": "https://dashscope-result-sh.oss-accelerate.aliyuncs.com/xxx.mp4?Expires=xxx"
  },
  "usage": {
    "duration": 10,
    "input_video_duration": 0,
    "output_video_duration": 10,
    "video_count": 1,
    "ratio": "16:9",
    "SR": 720
  }
}
```

- `output.video_url`：视频URL，MP4格式（H.264编码），24小时有效。
- `output.task_status`：PENDING / RUNNING / SUCCEEDED / FAILED / CANCELED / UNKNOWN
- `output.orig_prompt`：原始输入的prompt。
- `usage.duration`：输出视频时长（用于计费）。
- `usage.SR`：分辨率档位。

### 响应参数（任务失败）

```json
{
  "request_id": "e5d70b02-...",
  "output": {
    "task_id": "86ecf553-...",
    "task_status": "FAILED",
    "code": "InvalidParameter",
    "message": "The size is not match xxxxxx"
  }
}
```

### 响应参数（任务过期）

```json
{
  "request_id": "a4de7c32-...",
  "output": {
    "task_id": "502a00b1-...",
    "task_status": "UNKNOWN"
  }
}
```

---

## 多镜头叙事

通过 prompt 自然语言控制镜头结构：
- 单镜头：输入"生成单镜头视频"
- 多镜头：使用时间戳描述分镜（如 "第1个镜头[0-3秒] 全景：..."）
- 默认：未指定时模型自行理解。

## 自动配音

若不提供 audio_url，模型将根据视频内容自动生成匹配的背景音乐或音效。

## 计费

- 按输出视频时长（秒）计费。
- 调用失败不产生费用。
