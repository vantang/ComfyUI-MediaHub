# HappyHorse 参考生视频模型

Source: https://bailian.console.aliyun.com/cn-beijing?tab=api#/api/?type=model&url=3030778
(copied verbatim on 2026-06-13)

HappyHorse-参考生视频模型支持传入多张参考图像，通过文本提示词描述场景，
将图像中的主体角色融合生成一段流畅的视频。

## 模型

- `happyhorse-1.0-r2v`

## 端点

与所有 Bailian 视频模型共用同一端点和查询接口。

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

`happyhorse-1.0-r2v`

### input `object`（必选）

- `prompt` `string`（必选）：文本提示词。支持任何语言，不超过5000个非中文字符或2500个中文字符。
  - **参考指代**：在 prompt 中通过 `[Image 1]`、`[Image 2]` 标识指代 media 数组中对应位置的参考图像。
  - 需要指明参考图中的具体对象，如 `[Image 1]中身着红色旗袍的女性`。
- `media` `array`（必选）：媒体素材列表。

#### media 数组

- `type` `string`（必选）：固定 `reference_image`。
- `url` `string`（必选）：参考图像URL或Base64编码。
- 数量：1-9张。
- 按数组顺序对应 prompt 中的 `[Image 1]`、`[Image 2]` 等。

##### 图像限制

- 格式：JPEG、JPG、PNG、WEBP
- 分辨率：短边不低于400像素，推荐720P以上
- 大小：不超过20MB

##### Base64 格式

`data:{MIME_type};base64,{base64_data}`

### parameters `object`（可选）

- `resolution` `string`（可选）：`720P`、`1080P`（默认）。
- `ratio` `string`（可选）：宽高比。
  - `16:9`（默认）、`9:16`、`3:4`、`4:3`、`4:5`、`5:4`、`1:1`、`9:21`、`21:9`
- `duration` `integer`（可选）：[3, 15]，默认5。单位秒。
- `watermark` `boolean`（可选）：默认true。水印文案："Happy Horse"。
- `seed` `integer`（可选）：[0, 2147483647]。

---

## 响应

与所有 Bailian 视频模型完全相同的响应格式。

### 查询成功

```json
{
  "request_id": "35137489-2862-96cb-b6f2-xxxxxx",
  "output": {
    "task_id": "1469cfc3-3004-4d9e-ab10-xxxxxx",
    "task_status": "SUCCEEDED",
    "submit_time": "2026-04-25 15:03:25.848",
    "scheduled_time": "2026-04-25 15:03:25.884",
    "end_time": "2026-04-25 15:04:05.882",
    "orig_prompt": "...",
    "video_url": "https://dashscope-result.oss-cn-beijing.aliyuncs.com/xxxx.mp4"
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
