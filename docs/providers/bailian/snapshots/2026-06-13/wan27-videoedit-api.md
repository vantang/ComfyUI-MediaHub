# 万相2.7 视频编辑模型

Source: https://bailian.console.aliyun.com/cn-beijing?tab=api#/api/?type=model&url=3021842
(copied verbatim on 2026-06-13)

万相2.7-视频编辑模型，支持输入多模态（文本/图像/视频），可完成指令编辑
和视频迁移任务。

## 模型

- `wan2.7-videoedit`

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

`wan2.7-videoedit`

### input `object`（必选）

- `prompt` `string`（可选）：编辑描述，不超过5000字符。
- `negative_prompt` `string`（可选）：反向提示词，不超过500字符。
- `media` `array`（必选）：媒体素材列表。
  - 1个 `video`（必传）：待编辑的视频
  - 0-4个 `reference_image`（可选）：参考图像

#### 视频限制（type=video）

- 格式：mp4、mov
- 时长：2-10s
- 分辨率：宽高 [240, 4096] 像素
- 宽高比：1:8 ~ 8:1
- 大小：不超过100MB

#### 图像限制（type=reference_image）

- 格式：JPEG、JPG、PNG（不支持透明通道）、BMP、WEBP
- 分辨率：宽高 [240, 8000] 像素
- 宽高比：1:8 ~ 8:1
- 大小：不超过20MB

### parameters `object`（可选）

- `resolution` `string`（可选）：`720P`、`1080P`（默认）。
- `ratio` `string`（可选）：宽高比。不传则以输入视频比例为准。
  - `16:9`、`9:16`、`1:1`、`4:3`、`3:4`
- `duration` `integer`（可选）：默认0（使用输入视频时长）。
  - 传入指定值时从0秒截取至该长度。
  - 取值范围：[2, 10]
- `audio_setting` `string`（可选）：声音控制。
  - `auto`（默认）：模型智能判断
  - `origin`：强制保留输入视频原声
- `prompt_extend` `boolean`（可选）：prompt 智能改写，默认true。
- `watermark` `boolean`（可选）：水印，默认false。水印文案："AI生成"。
- `seed` `integer`（可选）：[0, 2147483647]。

### 与其他视频编辑模型的对比

| 参数 | Wan VideoEdit | HappyHorse VideoEdit |
| --- | --- | --- |
| reference_image | 0-4张 | 0-5张 |
| negative_prompt | 支持 | 不支持 |
| ratio | 支持（5种） | 不支持（跟随视频） |
| duration | [2, 10]，默认0（不截断） | 无参数（自动截取前15秒） |
| prompt_extend | 支持（默认true） | 不支持 |
| watermark 默认 | false | true |
| watermark 文案 | "AI生成" | "Happy Horse" |

---

## 响应

与所有 Bailian 视频模型完全相同的响应格式。

计费：`duration = input_video_duration + output_video_duration`
