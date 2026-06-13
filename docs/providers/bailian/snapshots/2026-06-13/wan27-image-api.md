# 万相2.7图像生成与编辑模型

Source: https://bailian.console.aliyun.com/cn-beijing?tab=api#/api/?type=model&url=3026980
(copied verbatim on 2026-06-13)

万相2.7图像生成与编辑模型支持文生图、文生组图、图生组图、图像编辑和多图参考生成。

## 模型概览

| 模型名称 | 模型简介 | 输出图像规格 |
| --- | --- | --- |
| wan2.7-image-pro | 万相2.7 image专业版，文生图（非组图生成）支持4K高清输出 | 图片格式：PNG。图像分辨率和尺寸请参见size参数。 |
| wan2.7-image | 万相2.7 image，生成速度更快 | |

调用前，请查阅各地域支持的模型列表与价格。

## 前提条件

您需要已获取API Key并配置API Key到环境变量。

**重要**：北京和新加坡地域拥有独立的 API Key 与请求地址，不可混用，跨地域调用将导致鉴权失败或服务报错。

**重要**：新加坡地域的旧版域名 `https://dashscope-intl.aliyuncs.com` 即将下线，请及时迁移到新版域名 `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`。

---

## HTTP同步调用

一次请求即可获得结果，流程简单，推荐大多数场景使用。

### 北京

```
POST https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation
```

### 新加坡

```
POST https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation
```

### 请求头（Headers）

- `Content-Type` `string`（必选）：`application/json`
- `Authorization` `string`（必选）：`Bearer sk-xxxx`

### 请求体（Request Body）

#### model `string`（必选）

模型名称。可选值：`wan2.7-image-pro`、`wan2.7-image`。

#### input `object`（必选）

##### messages `array`（必选）

请求内容数组。当前仅支持单轮对话。

###### role `string`（必选）：固定 `user`

###### content `array`（必选）

- `text` `string`：提示词，支持中英文，长度不超过5000字符。
- `image` `string`：输入图像的URL或Base64编码字符串。
  - 格式：JPEG、JPG、PNG（不支持透明通道）、BMP、WEBP
  - 分辨率：宽高范围 [240, 8000] 像素，宽高比 [1:8, 8:1]
  - 大小：不超过20MB
  - 数量：0-9张
  - Base64格式：`data:{MIME_type};base64,{base64_data}`

#### parameters `object`（可选）

- `bbox_list` `array[array[array[integer]]]`（可选）：交互式编辑框选区域。
  - 坐标格式：`[x1, y1, x2, y2]`（左上角x, 左上角y, 右下角x, 右下角y）
  - 单张图片最多支持2个边界框。

- `enable_sequential` `boolean`（可选）：控制生图模式。
  - false：默认值。
  - true：启用组图输出模式。

- `size` `string`（可选）：输出图片分辨率。
  - 方式一：指定分辨率规格。`wan2.7-image-pro` 支持 1K、2K（默认）、4K；`wan2.7-image` 支持 1K、2K（默认）。
    - wan2.7-image-pro：文生图支持1K/2K/4K；其他场景支持1K/2K。
    - 各规格总像素：1K=1024*1024, 2K=2048*2048, 4K=4096*4096
  - 方式二：指定宽高像素值 `WxH`。
    - wan2.7-image-pro 文生图：总像素 [768*768, 4096*4096]，宽高比 [1:8, 8:1]
    - wan2.7-image-pro 其他：总像素 [768*768, 2048*2048]
    - wan2.7-image：总像素 [768*768, 2048*2048]

- `n` `integer`（可选）：生成图像数量。
  - 关闭组图：1-4，默认1。
  - 开启组图：1-12，默认12。实际数量由模型决定且不超过n。

- `thinking_mode` `boolean`（可选）：是否开启思考模式，默认true。仅在关闭组图且无图片输入时生效。

- `color_palette` `array`（可选）：自定义颜色主题，3-10种颜色。
  - `hex` `string`（必选）：HEX格式色值。
  - `ratio` `string`（必选）：颜色占比，如 `"25.00%"`。所有ratio总和必须为100.00%。
  - 仅当 `enable_sequential=false` 时可用。

- `watermark` `bool`（可选）：是否添加水印，默认false。

- `seed` `integer`（可选）：随机数种子，[0, 2147483647]。

### 响应参数（同步成功）

```json
{
  "output": {
    "choices": [
      {
        "finish_reason": "stop",
        "message": {
          "content": [
            {
              "image": "https://dashscope-xxx.oss-xxx.aliyuncs.com/xxx.png?Expires=xxx",
              "type": "image"
            }
          ],
          "role": "assistant"
        }
      }
    ],
    "finished": true
  },
  "usage": {
    "image_count": 1,
    "input_tokens": 10867,
    "output_tokens": 2,
    "size": "1488*704",
    "total_tokens": 10869
  },
  "request_id": "71dfc3c6-f796-9972-97e4-bc4efc4faxxx"
}
```

- `output.choices[].message.content[].image`：生成图像URL，PNG格式，24小时有效。
- `output.choices[].message.content[].type`：固定 `image`。
- `output.finished`：任务是否结束。
- `usage.image_count`：生成图像张数。
- `usage.size`：生成图像分辨率。
- `request_id`：请求唯一标识。

### 响应参数（异常）

```json
{
  "request_id": "a4d78a5f-655f-9639-8437-xxxxxx",
  "code": "InvalidParameter",
  "message": "num_images_per_prompt must be 1"
}
```

---

## HTTP异步调用

适用于耗时较长的任务。

### 步骤1：创建任务获取任务ID

#### 北京

```
POST https://dashscope.aliyuncs.com/api/v1/services/aigc/image-generation/generation
```

#### 新加坡

```
POST https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/services/aigc/image-generation/generation
```

### 请求头（Headers）

- `Content-Type` `string`（必选）：`application/json`
- `Authorization` `string`（必选）：`Bearer sk-xxxx`
- `X-DashScope-Async` `string`（必选）：`enable`。缺少此请求头将报错。

请求体与同步调用相同。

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

### 步骤2：根据任务ID查询结果

#### 北京

```
GET https://dashscope.aliyuncs.com/api/v1/tasks/{task_id}
```

#### 新加坡

```
GET https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/tasks/{task_id}
```

请求头：仅 `Authorization: Bearer sk-xxxx`

### 响应参数（查询成功）

```json
{
  "request_id": "810fa5f5-334c-91f3-aaa4-ed89cf0caxxx",
  "output": {
    "task_id": "a81ee7cb-014c-473d-b842-76e98311cxxx",
    "task_status": "SUCCEEDED",
    "submit_time": "2026-03-26 17:16:01.663",
    "scheduled_time": "2026-03-26 17:16:01.716",
    "end_time": "2026-03-26 17:16:22.961",
    "finished": true,
    "choices": [
      {
        "finish_reason": "stop",
        "message": {
          "role": "assistant",
          "content": [
            {
              "image": "https://dashscope-xxx.oss-xxx.aliyuncs.com/xxx.png?Expires=xxx",
              "type": "image"
            }
          ]
        }
      }
    ]
  },
  "usage": {
    "size": "2976*1408",
    "total_tokens": 11017,
    "image_count": 1,
    "output_tokens": 2,
    "input_tokens": 11015
  }
}
```

### 任务状态（task_status）

- PENDING：排队中
- RUNNING：处理中
- SUCCEEDED：成功
- FAILED：失败
- CANCELED：已取消
- UNKNOWN：不存在或未知

轮询状态流转：PENDING → RUNNING → SUCCEEDED / FAILED

---

## 计费与限流

- 按成功生成的图像张数计费。
- 调用失败不产生费用。

## 错误码

参见 https://help.aliyun.com/zh/model-studio/error-code
