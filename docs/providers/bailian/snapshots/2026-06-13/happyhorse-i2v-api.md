# HappyHorse 图生视频模型

Source: https://bailian.console.aliyun.com/cn-beijing?tab=api#/api/?type=model&url=3029821
(copied verbatim on 2026-06-13)

HappyHorse图生视频模型，以首帧图片为基础，支持通过文本描述进行引导，
生成物理真实、运动流畅的视频。

## 模型

- `happyhorse-1.0-i2v`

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

`happyhorse-1.0-i2v`

### input `object`（必选）

- `prompt` `string`（可选）：文本提示词。支持任何语言，不超过5000个非中文字符或2500个中文字符。
- `media` `array`（必选）：输入媒体列表。

#### media 数组

- `type` `string`（必选）：仅支持 `first_frame`。有且仅有1张首帧图像。
- `url` `string`（必选）：首帧URL或Base64编码。

##### 图像限制

- 格式：JPEG、JPG、PNG、WEBP
- 分辨率：宽和高不小于300像素
- 宽高比：1:2.5 ~ 2.5:1
- 大小：不超过20MB

##### Base64 格式

`data:{MIME_type};base64,{base64_data}`

### parameters `object`（可选）

- `resolution` `string`（可选）：`720P`、`1080P`（默认）。
- `duration` `integer`（可选）：[3, 15]，默认5。单位秒。
- `watermark` `boolean`（可选）：默认true。水印文案："Happy Horse"。
- `seed` `integer`（可选）：[0, 2147483647]。

### 注意

- 不支持 `ratio` 参数。宽高比自动跟随输入首帧图像。
- 与 HappyHorse T2V 不同，I2V 不支持 ratio。

---

## 响应

与所有 Bailian 视频模型完全相同的响应格式。

### 查询成功

```json
{
  "request_id": "8ae698ba-df2d-966c-abcf-xxxxxx",
  "output": {
    "task_id": "e56d806f-76f9-4037-aefa-xxxxxx",
    "task_status": "SUCCEEDED",
    "submit_time": "2026-04-20 19:33:50.425",
    "scheduled_time": "2026-04-20 19:33:50.463",
    "end_time": "2026-04-20 19:35:34.216",
    "orig_prompt": "一只猫在草地上奔跑",
    "video_url": "https://dashscope-result.oss-cn-beijing.aliyuncs.com/xxx.mp4?Expires=xxx"
  },
  "usage": {
    "duration": 5,
    "input_video_duration": 0,
    "output_video_duration": 5,
    "video_count": 1,
    "SR": 720
  }
}
```

- 视频帧率：24fps
- 格式：MP4（H.264编码）
- URL有效期：24小时
