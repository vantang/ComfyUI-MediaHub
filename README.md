# ComfyUI-MediaHub

ComfyUI-MediaHub 将多个云端生成式媒体 API 接入 ComfyUI，并保持各 Provider
实现互相隔离。

## 已支持

- MiniMax CN：T2I、I2I、T2V、I2V、FL2V、S2V
- Agnes Image 2.1：T2I、I2I
- Agnes Video 2.0：T2V、I2V、Multi-Image、Keyframes
- 图片输出直接连接 `Preview Image`
- 视频输出直接连接 `SaveVideo`
- API Key 密码输入和显示切换
- 每个 Provider 的文档参数显式输入，不使用 `extra_params`

Agnes Image 2.0 不在支持范围内。

## 节点流

图片：

```text
普通 STRING Prompt -> Provider Image Config -> MediaHub Generate Image -> Preview Image
API Key -------------------------------------> MediaHub Generate Image
```

视频：

```text
普通 STRING Prompt -> Provider Video Config -> MediaHub Submit Video
API Key -------------------------------------> MediaHub Submit Video

MediaHub Submit Video -> MediaHub Resolve Video -> SaveVideo
API Key -------------> MediaHub Resolve Video
```

Provider Config 节点拥有该 Provider 的完整参数。通用执行节点不包含 Provider
下拉框，也不包含 Provider 专属字段。

## 安装

开发环境推荐将仓库软链接到 ComfyUI：

```bash
ln -s /path/to/ComfyUI-MediaHub ~/ComfyUI/custom_nodes/ComfyUI-MediaHub
~/ComfyUI/.venv/bin/python -m pip install -r requirements.txt
```

重启 ComfyUI 后，从 `MediaHub` 分类添加节点。`examples/` 包含每个已支持路径的
可导入 UI workflow。示例统一按左侧 Prompt/源媒体、中间可移植的 MediaHub
配置与执行块、右侧 Preview/Save 输出排列；`tests/fixtures/` 中的 API workflow
仅用于自动化测试。

## API Key 风险

密码控件只负责屏幕遮罩。API Key 仍可能被 ComfyUI 序列化到 workflow JSON 或
生成媒体元数据中。分享 workflow 前必须清空 API Key。安全本地凭据存储尚未实现。

## 测试

```bash
.venv/bin/python -m pytest -q
node --check js/mediahub.js
.venv/bin/python -m compileall -q .
.venv/bin/python scripts/smoke_comfyui.py
```

显式 Agnes 实际接口探测：

```bash
.venv/bin/python scripts/probe_agnes.py --image
.venv/bin/python scripts/probe_agnes.py --video
```

探测脚本从 Git 忽略的 `.api_env` 读取 `AGNES_API_KEY`，不会输出 Key。

## Provider 隔离规则

- Provider 包不得互相导入。
- Provider 包不得导入 ComfyUI。
- 通用服务和通用执行节点不得按 Provider 名称分支。
- 新 Provider 通过注册独立 operation adapter 接入。
- 修改某个 Provider 不应要求修改其他 Provider 文件。
- 图片、视频、未来音频分别作为独立能力切片实现；新增音频不得修改图片或视频
  服务来复用流程。

详细规范见 `AGENTS.md`、`docs/DEVELOPMENT.md` 和
`docs/HANDOFF_NEXT_PROVIDER.md`。
