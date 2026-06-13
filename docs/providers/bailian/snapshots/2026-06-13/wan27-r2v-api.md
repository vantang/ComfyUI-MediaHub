# 万相2.7 参考生视频模型

Source: https://bailian.console.aliyun.com/cn-beijing?tab=api#/api/?type=model&url=3001146
(copied verbatim on 2026-06-13)

万相-参考生视频模型支持多模态输入（图片、视频、音频），生成保持角色形象
和音色一致性的视频，适用于单角色表演或多角色互动场景。

## 模型

- `wan2.7-r2v`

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

`wan2.7-r2v`

### input `object`（必选）

- `prompt` `string`（必选）：文本提示词，不超过5000字符。
  - **参考指代**：中文用"图1"、"图2"指代参考图像，"视频1"、"视频2"指代参考视频。
  - 英文用 "Image 1"、"Video 1"（首字母大写，有空格）。
  - 图和视频分别计数。
  - 仅一张图或一个视频时可简化为"参考图片"或"参考视频"。
  - 多宫格图片时按分镜描述，模型自动识别宫格逻辑。
- `negative_prompt` `string`（可选）：反向提示词，不超过500字符。
- `media` `array`（必选）：媒体素材数组。

#### media 数组

元素属性：
- `type` `string`（必选）：`reference_image`、`reference_video` 或 `first_frame`
- `url` `string`（必选）：素材URL或Base64
- `reference_voice` `string`（可选）：音频URL，用于指定参考素材中主体的音色

素材限制：
- 首帧图像：最多1张
- 参考图像 + 参考视频 <= 5
- 每个参考素材仅包含单一角色

##### reference_image 图像限制

- 格式：JPEG、JPG、PNG（不支持透明通道）、BMP、WEBP
- 分辨率：宽高 [240, 8000] 像素
- 宽高比：1:8 ~ 8:1
- 大小：不超过20MB

##### reference_video 视频限制

- 格式：mp4、mov
- 时长：1-30s
- 分辨率：宽高 [240, 4096] 像素
- 宽高比：1:8 ~ 8:1
- 大小：不超过100MB

##### reference_voice 音频限制

- 格式：wav、mp3
- 时长：1-10s
- 大小：不超过15MB
- 仅参考音色，与说话内容无关
- 若 reference_video 有音频但未指定 reference_voice，默认使用视频原声
- 若同时传入 reference_video（含音频）和 reference_voice，优先使用 reference_voice

### parameters `object`（可选）

- `resolution` `string`（可选）：`720P`、`1080P`（默认）。
- `ratio` `string`（可选）：宽高比。
  - `16:9`（默认）、`9:16`、`1:1`、`4:3`、`3:4`
  - 若传入首帧图像，ratio 被忽略，以首帧比例为准。
- `duration` `integer`（可选）：默认5。
  - 参考素材包含视频：[2, 10]
  - 参考素材不包含视频：[2, 15]
- `prompt_extend` `boolean`（可选）：prompt 智能改写，默认true。
- `watermark` `boolean`（可选）：水印，默认false。水印文案："AI生成"。
- `seed` `integer`（可选）：[0, 2147483647]。

### 与其他 Bailian 视频模型的参数差异

| 参数 | Wan R2V | HappyHorse R2V |
| --- | --- | --- |
| media type | reference_image, reference_video, first_frame | reference_image |
| reference_voice | 支持 | 不支持 |
| first_frame | 支持（联合控制） | 不支持 |
| negative_prompt | 支持 | 不支持 |
| prompt_extend | 支持（默认true） | 不支持 |
| watermark 默认 | false | true |
| watermark 文案 | "AI生成" | "Happy Horse" |
| duration（含视频） | [2, 10] | [3, 15] |
| duration（不含视频） | [2, 15] | [3, 15] |
| ratio | 5种 | 9种 |

---

## 响应

与所有 Bailian 视频模型完全相同的响应格式。

### 查询成功

```json
{
  "request_id": "52cade0d-905e-9b7d-a01e-xxxxxx",
  "output": {
    "task_id": "18814247-f944-4102-aa4a-xxxxxx",
    "task_status": "SUCCEEDED",
    "submit_time": "2026-04-02 22:53:19.537",
    "scheduled_time": "2026-04-02 22:53:30.427",
    "end_time": "2026-04-02 23:00:39.287",
    "orig_prompt": "...",
    "video_url": "https://dashscope-a717.oss-accelerate.aliyuncs.com/xxx.mp4?xxxx"
  },
  "usage": {
    "duration": 15,
    "input_video_duration": 5,
    "output_video_duration": 10,
    "video_count": 1,
    "SR": 720,
    "ratio": "16:9"
  }
}
```

- 计费：`duration = input_video_duration + output_video_duration`
