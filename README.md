# ComfyUI-MediaHub

ComfyUI-MediaHub 将云端生成式媒体 API 接入 ComfyUI。当前 MVP 仅实现
MiniMax CN Text-to-Image。

## 功能

- `MediaHub API Key` 输入节点，带密码遮罩和显示切换按钮
- `MediaHub Text to Image` 节点
- Provider 下拉，第一版仅包含 `MiniMax CN`
- 支持 MiniMax CN `image-01` 和 `image-01-live`
- 支持官方完整 T2I 参数，不使用 `extra_params`
- 支持 URL 和 base64 返回格式
- 支持一次生成 1-9 张图片，并转换为 ComfyUI `IMAGE` batch
- 根据模型和尺寸模式动态显示有效参数
- 可直接连接 `Preview Image`
- 输出图片 URL 和原始 JSON

## 安装

将本项目放入 ComfyUI 的 `custom_nodes` 目录：

```text
ComfyUI/
└── custom_nodes/
    └── ComfyUI-MediaHub/
```

在 ComfyUI Python 环境中安装依赖：

```bash
cd ComfyUI/custom_nodes/ComfyUI-MediaHub
python -m pip install -r requirements.txt
```

重启 ComfyUI，在 `MediaHub` 分类中添加 `MediaHub Text to Image`。

## 使用

1. 添加 `MediaHub API Key`，填写 MiniMax CN API Key。
2. 使用普通文本节点提供 prompt。
3. 将 API Key 和 prompt 连接到 `MediaHub Text to Image`。
4. 选择模型、尺寸和生成参数。
5. 将 `image` 输出连接到 `Preview Image` 并 Queue workflow。

可以导入 [`examples/minimax_cn_t2i_preview.json`](examples/minimax_cn_t2i_preview.json)
作为测试 workflow。

### API Key 风险

`MediaHub API Key` 使用密码样式输入，并提供显示切换按钮，但真实值仍可能被
ComfyUI 序列化到 workflow JSON 或生成图片的 workflow 元数据中。不要分享
包含真实 API Key 的 workflow 或生成图片。分享前清空 API Key。

安全本地凭据存储不在当前 MVP 范围内。

## 节点输入

| 输入 | 说明 |
| --- | --- |
| `provider` | 当前仅支持 `MiniMax CN` |
| `model` | `image-01` 或 `image-01-live` |
| `size_mode` | `aspect_ratio` 或 `custom` |
| `aspect_ratio` | 官方比例；`21:9` 仅支持 `image-01` |
| `width` / `height` | 自定义尺寸，仅支持 `image-01`；512-2048，8 的倍数 |
| `use_seed` | 是否发送 seed；默认关闭，由 MiniMax CN 随机生成 |
| `seed` | MiniMax CN int64 随机种子 |
| `n` | 一次生成 1-9 张图片 |
| `response_format` | `url` 或 `base64` |
| `prompt_optimizer` | 是否启用提示词自动优化 |
| `aigc_watermark` | 是否添加 AIGC 水印 |
| `use_style` | 是否发送 style 对象；仅支持 `image-01-live` |
| `style_type` | 漫画、元气、中世纪、水彩；仅支持 `image-01-live` |
| `style_weight` | `(0, 1]`；仅支持 `image-01-live` |

`api_key` 和 `prompt` 都是强制连接的普通 `STRING` 输入。示例工作流使用
`MediaHub API Key` 和 ComfyUI 原生 `Text String (Multiline)` 节点。任意输出
标准 `STRING` 的节点都可以连接 prompt。模型切换时，无效的比例、自定义尺寸和
风格参数会自动隐藏；后端也会验证所有组合。

关闭 `use_seed` 时，节点会主动绕过 ComfyUI 输出缓存，确保每次 Queue 都向
MiniMax 发起新的随机生成请求。开启 `use_seed` 且所有输入不变时，ComfyUI 可以
复用缓存结果。

## 节点输出

- `image`: ComfyUI `IMAGE` batch，形状为 `[B, H, W, 3]`
- `image_urls`: URL 响应时返回全部 URL 的 JSON 数组；base64 模式返回 `[]`
- `raw_json`: MiniMax CN 原始响应的格式化 JSON

## 测试

```bash
python -m pip install -e ".[test]"
python -m pytest -v
```

修改节点输入或示例 workflow 后，重启 ComfyUI，并运行真实 prompt 冒烟测试：

```bash
python scripts/smoke_comfyui.py
```

该测试使用空 API Key，不会发起付费 MiniMax 请求。它用于确认运行中的 ComfyUI
节点定义、API workflow 和 `/prompt` 参数校验完全对齐。

需要执行真实 MiniMax 请求时，在 Git 忽略的 `.api_env` 中填写
`MINIMAX_CN_API_KEY`，然后显式运行：

```bash
python scripts/smoke_comfyui.py --live
```

## 当前边界

- 未实现 I2I、视频、安全本地凭据存储或其他 Provider
- MiniMax Global 将作为独立 Provider 实现

MiniMax CN API 文档：
<https://platform.minimaxi.com/docs/api-reference/image-generation-t2i>

## Provider 命名

- `MiniMax CN`: 中国区开放平台，API 域名为 `api.minimaxi.com`，本 MVP 已实现
- `MiniMax Global`: 国际开放平台，API 域名为 `api.minimax.io`，本 MVP 未实现

两者作为独立 Provider 维护，避免账户、模型和 API 差异被错误混用。
