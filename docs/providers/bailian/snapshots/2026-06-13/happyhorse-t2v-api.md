# HappyHorse 文生视频模型

Source: https://bailian.console.aliyun.com/cn-beijing?tab=api#/api/?type=model&url=3029820
(copied verbatim on 2026-06-13)

HappyHorse文生视频模型，输入文本提示词生成物理真实、运动流畅的视频内容。

## 模型

- `happyhorse-1.0-t2v`

## 端点

与 Wan 2.7 T2V/I2V 共用同一端点和查询接口。

### 北京

```
POST https://dashscope.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis
```

### 新加坡

```
POST https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis
```

### 美国（弗吉尼亚）

```
POST https://dashscope-us.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis
```

### 德国（法兰克福）

```
POST https://{WorkspaceId}.eu-central-1.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis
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

`happyhorse-1.0-t2v`

### input `object`（必选）

- `prompt` `string`（必选）：文本提示词。支持任何语言，不超过5000个非中文字符或2500个中文字符。

### parameters `object`（可选）

- `resolution` `string`（可选）：`720P`、`1080P`（默认）。
- `ratio` `string`（可选）：宽高比。
  - `16:9`（默认）、`9:16`、`1:1`、`4:3`、`3:4`、`4:5`、`5:4`、`9:21`、`21:9`
  - 比 Wan 2.7 多了 `4:5`、`5:4`、`9:21`
- `duration` `integer`（可选）：[3, 15]，默认5。单位秒。
  - 注意：最小值是3（Wan 2.7是2）
- `watermark` `boolean`（可选）：默认true。
  - 水印文案："Happy Horse"（Wan 2.7是"AI生成"）
- `seed` `integer`（可选）：[0, 2147483647]。

### 与 Wan 2.7 T2V 的参数差异

| 参数 | Wan 2.7 T2V | HappyHorse 1.0 T2V |
| --- | --- | --- |
| duration 范围 | [2, 15] | [3, 15] |
| watermark 默认 | false | true |
| watermark 文案 | "AI生成" | "Happy Horse" |
| prompt_extend | 支持（默认true） | 不支持 |
| negative_prompt | 支持 | 不支持 |
| audio_url | 支持 | 不支持 |
| ratio | 5种 | 9种（多了4:5, 5:4, 9:21） |

---

## 响应

与 Wan 2.7 T2V 完全相同的响应格式。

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
  "request_id": "99243b47-ec5f-9413-9993-xxxxxx",
  "output": {
    "task_id": "4673458e-28be-4a05-bf2a-xxxxxx",
    "task_status": "SUCCEEDED",
    "submit_time": "2026-04-20 17:55:17.075",
    "scheduled_time": "2026-04-20 17:55:17.129",
    "end_time": "2026-04-20 17:56:36.658",
    "orig_prompt": "原始prompt",
    "video_url": "https://dashscope-result.oss-cn-beijing.aliyuncs.com/xxx.mp4?Expires=xxx"
  },
  "usage": {
    "duration": 5,
    "input_video_duration": 0,
    "output_video_duration": 5,
    "video_count": 1,
    "SR": 720,
    "ratio": "16:9"
  }
}
```

### 任务状态

PENDING → RUNNING → SUCCEEDED / FAILED / CANCELED / UNKNOWN

- `output.video_url`：视频URL，MP4（H.264），24小时有效。
