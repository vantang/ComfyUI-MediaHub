# ComfyUI MediaHub

[English](README.md) ·
[问题与支持](https://github.com/vantang/ComfyUI-MediaHub/issues) ·
[参与贡献](CONTRIBUTING.md)

ComfyUI MediaHub 是用于直连 Provider API 的本地 ComfyUI 扩展，不经过
MediaHub 中转服务器。

## 隐私与安全边界

MediaHub Cloud 是在用户本地运行的 ComfyUI 扩展，不是 SaaS 服务。MediaHub
不运营用于处理用户请求的代理、中转或托管后端。

API 请求和 API Key 由用户本地 ComfyUI runtime 直接发送到所选 Provider，例如
MiniMax、Agnes、火山引擎或阿里云百炼；它们不会发送到任何 MediaHub 自有服务器。

但在节点中填写 API Key 并不等于安全凭据存储。ComfyUI 可能会把节点输入值写入
workflow JSON 或生成媒体的元数据。分享 workflow 或媒体文件前，请清空 API Key
并检查导出内容。环境变量或其他安全本地凭据输入目前尚未实现。

## 项目目标

MediaHub 的目标是把全世界主流、好用、受欢迎的生成式媒体 API 接入
ComfyUI，并通过清晰、可组合的节点提供给用户。

由于当前作者拥有的 Provider 账号和 API 权限有限，目前支持的 Provider 数量还不
够多。我们诚恳欢迎更多朋友提交 Pull Request、提出 Issue、补充文档和测试；也
欢迎 Coding Agent 参与开发，只要遵守项目结构、解耦规则和验证要求。

## 0.1.1 版支持的供应商

| Provider | 图片 | 视频 |
| --- | --- | --- |
| MiniMax CN | T2I、I2I | T2V、I2V、首尾帧、主体参考 |
| Agnes | Image 2.1 T2I、I2I | Video 2.0 T2V、I2V、多图、关键帧 |
| Seed Volcengine | Seedream T2I、I2I | Seedance T2V、I2V、首尾帧 |
| [Fliq](docs/providers/fliq/README.md) | Seedream 文生图和图生图，Nano Banana 和 GPT Image 文生图 | Seedance、HappyWan、Gemini Omni、Kling 和 Veo 文生视频，部分型号支持图片与参考素材输入 |
| 阿里云百炼 CN | Wan 图片生成/编辑 | Wan T2V/I2V、HappyHorse T2V/I2V |

实际可用模型、区域、价格、账号权限和参数由 Provider 决定。Fliq 工作流已通过
结构校验，付费生成与下载仍待实测。

## 架构

```text
Prompt / 源图片 -> Provider Config -> MediaHub Generate/Submit/Resolve -> Preview/Save
API Key ---------------------------> Provider-neutral execution nodes
```

- Provider Config 节点显式暴露 Provider 文档中的参数。
- 通用执行节点不包含 Provider 下拉框或 Provider 专属参数。
- Provider 包不能互相导入，也不能导入 ComfyUI。
- 图片、视频以及未来的音频分别作为独立能力切片。

## 安装

可以通过 ComfyUI Registry / Manager 搜索节点 ID
[`mediahub-cloud`](https://registry.comfy.org/nodes/mediahub-cloud) 安装。

截至 2026-12-16，Registry 最新激活版本为 0.1.0，0.1.1 仍待审核。
详见[发布状态](docs/RELEASE_METADATA.md)。

手动安装时，请进入包含 `custom_nodes/` 的 ComfyUI 目录，激活 ComfyUI 使用的
Python 环境，再执行以下命令。

```bash
cd custom_nodes
git clone https://github.com/vantang/ComfyUI-MediaHub.git
python -m pip install -r ComfyUI-MediaHub/requirements.txt
```

重启 ComfyUI 后，从 `MediaHub` 分类添加节点。可导入工作流位于
[`examples/`](examples/)。

## 使用 Fliq

导入[文生图](examples/fliq_t2i_preview.json)、[图生图](examples/fliq_i2i_preview.json)、
[文生视频](examples/fliq_t2v_preview.json)、[图生视频](examples/fliq_i2v_preview.json)
或[参考素材生成视频](examples/fliq_r2v_preview.json)示例。按 [Fliq 文档](https://letsfliq.com/docs)
创建自己的密钥，在 `MediaHub API Key` 节点填写密钥，在 `MediaHub/Provider/Fliq` 下选择模型。
示例中的密钥为空，使用有余额的密钥运行时会[按量计费](https://letsfliq.com/models)。
使用本地图片时，请在 Load Image 节点选择文件。使用图片网址时，请断开 Load Image
连接，在 Fliq 配置节点填写网址。

## API Key 风险

密码控件只负责屏幕遮罩。请求会从用户本地 ComfyUI runtime 直达所选 Provider，
但 ComfyUI 仍可能把 API Key 写入 workflow JSON 或生成媒体元数据。分享 workflow
或媒体文件前请清空 Key、检查导出内容，并在怀疑泄漏时立即吊销和轮换 Key。

环境变量或其他安全本地凭据输入目前尚未实现。

## 参与贡献

新增 Provider 前必须：

1. 使用当前官方 API 文档作为事实来源。
2. 在 `docs/providers/<provider>/` 保存带日期的接口证据。
3. 遵循现有结构和 Provider/媒体类型解耦规则。
4. 添加测试、用户 workflow、API smoke fixture 和验证证据。
5. 永远不要提交或输出 API Key。

详细要求见 [`CONTRIBUTING.md`](CONTRIBUTING.md)、[`AGENTS.md`](AGENTS.md)
和 [`docs/AGENT_EXECUTION_PROTOCOL.md`](docs/AGENT_EXECUTION_PROTOCOL.md)。

## 给 Coding Agent 的提示词

```text
为 ComfyUI-MediaHub 添加 <provider> 的 <operation> 支持。

修改前阅读 AGENTS.md、docs/CURRENT_STATE.md、docs/DEVELOPMENT.md、
docs/AGENT_EXECUTION_PROTOCOL.md 和最新 ComfyUI 日志。

使用 Provider 当前官方 API 文档作为唯一事实来源，并在
docs/providers/<provider>/ 保存带日期的接口文档证据。明确记录 endpoint、
鉴权、模型、参数、可接受值、错误、响应格式和临时 URL 行为，不要根据其他区域
或 Provider 猜测。

遵循现有架构：Provider 代码放在 mediahub/providers/<provider>/；Provider 包
不得导入 ComfyUI 或其他 Provider；图片、视频和未来媒体类型保持独立；Provider
专属参数放进 Provider Config 节点；复用通用执行节点和稳定 request/job contract；
不要添加 extra_params，也不要在通用服务中按 Provider 名称分支。

添加 payload、验证、错误、节点契约测试；在 examples/ 添加用户 workflow；
在 tests/fixtures/ 添加确定性的 API fixture；实现必要的前端动态行为。运行目标
测试、完整测试、静态检查、JSON 校验、重启后的 ComfyUI smoke test，以及经过
明确授权的真实 Provider 验证。更新 docs/CURRENT_STATE.md，记录可复现证据和
剩余缺口。永远不要输出或提交 API Key。
```

## 支持

请通过 [GitHub Issues](https://github.com/vantang/ComfyUI-MediaHub/issues)
提交 Bug、Provider 请求、兼容性报告和实现建议。

## License

本项目使用 [MIT License](LICENSE)。
