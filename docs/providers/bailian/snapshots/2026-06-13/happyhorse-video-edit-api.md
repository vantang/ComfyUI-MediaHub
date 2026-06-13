# HappyHorse 视频编辑模型

Source: https://bailian.console.aliyun.com/cn-beijing?tab=api#/api/?type=model&url=3030779
(copied verbatim on 2026-06-13)

HappyHorse 视频编辑模型支持输入视频与参考图，结合文本指令完成风格变换、
局部替换等编辑任务。

## 模型

- `happyhorse-1.0-video-edit`

## 端点

与所有 Bailian 视频模型共用同一端点和查询接口。

```
POST https://dashscope.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis
GET  https://dashscope.aliyuncs.com/api/v1/tasks/{task_id}
```

### 请求头

- `Content-Type: application/json`（必选）
- `Authorization: Bearer sk-xxxx`（必选）
- `X-DashScope-Async: enable`（必选）

---

## 请求体

### model `string`（必选）

`happyhorse-1.0-video-edit`

### input `object`（必选）

- `prompt` `string`（必选）：编辑意图描述。支持任何语言，不超过5000个非中文字符或2500个中文字符。
- `media` `array`（必选）：媒体素材列表。
  - 必须包含 1 个 `video` 类型元素
  - 可选包含 0-5 个 `reference_image` 类型元素

#### media 元素

- `type` `string`（必选）：`video` 或 `reference_image`
- `url` `string`（必选）：素材URL或Base64

##### 视频限制（type=video）

- 格式：MP4、MOV（建议H.264编码）
- 时长：3-60秒
- 分辨率：长边不超过4096像素，短边不小于360像素
- 宽高比：1:2.5 ~ 2.5:1
- 大小：不超过100MB
- 帧率：大于8fps

输出视频时长：3-15秒。
- 输入 <= 15秒：输出与输入一致
- 输入 > 15秒：自动截取前15秒

##### 图像限制（type=reference_image）

- 格式：JPEG、JPG、PNG、WEBP
- 分辨率：宽高不小于300像素
- 宽高比：1:2.5 ~ 2.5:1
- 大小：不超过20MB

### parameters `object`（可选）

- `resolution` `string`（可选）：`720P`、`1080P`（默认）。
- `watermark` `boolean`（可选）：默认true。水印文案："Happy Horse"。
- `audio_setting` `string`（可选）：声音控制。
  - `auto`（默认）：模型自行控制
  - `origin`：保留输入视频的原始声音
- `seed` `integer`（可选）：[0, 2147483647]。

### 注意

- 不支持 `ratio` 参数（跟随输入视频）
- 不支持 `duration` 参数（由输入视频时长决定，截取前15秒）
- 支持 `audio_setting` 参数（其他模型不支持）

---

## 响应

与所有 Bailian 视频模型完全相同的响应格式。

### 查询成功

```json
{
  "request_id": "c11018a8-3f83-9591-a636-xxxxxx",
  "output": {
    "task_id": "051c7b40-b2c5-4341-aee4-xxxxxx",
    "task_status": "SUCCEEDED",
    "submit_time": "2026-04-26 14:13:14.373",
    "scheduled_time": "2026-04-26 14:13:14.419",
    "end_time": "2026-04-26 14:14:13.679",
    "orig_prompt": "让视频中的马头人身角色穿上图片中的条纹毛衣",
    "video_url": "https://dashscope-result.oss-cn-beijing.aliyuncs.com/xxxx.mp4"
  },
  "usage": {
    "duration": 13.24,
    "input_video_duration": 6.62,
    "output_video_duration": 6.62,
    "video_count": 1,
    "SR": 720
  }
}
```
