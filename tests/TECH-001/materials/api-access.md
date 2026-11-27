# TECH-001 · 测试 API 接入说明

[返回题目](../README.md) · [返回资料目录](README.md)

## 领取访问参数

请添加招聘对接人的微信，备注 **“实操测试＋姓名＋TECH-001”**，领取个人专属测试 API Key 和连接参数。微信二维码待上传至本仓库；暂时请通过人事获取微信联系方式。

本次使用 Nerv 中转站。**当前尚未取得该站的实际接口说明，下面是通用接入方法，不代表已确认 Nerv 支持所有列出的协议。** 开始前请向招聘对接人确认以下信息：

| 信息 | 需要确认的内容 |
|---|---|
| 推理接口 | SDK Base URL、协议（Chat Completions / Responses / Anthropic Messages）、准确的模型 ID |
| 图片理解 | 该模型是否支持图片，图片使用 URL 还是 Base64，以及数量与大小限制 |
| 图像生成 | 完整端点、协议、模型 ID、参考图输入格式、输出格式，是否异步轮询 |
| 测试 Key | 推理与图像接口是否共用 Key、鉴权请求头 |
| 使用限制 | 额度、有效期、限流，以及故障或额度不足时的联系人 |

请勿根据“兼容 OpenAI”自行推断同时支持 Chat Completions、Responses、Images 或 Anthropic Messages；这些接口需要分别确认。

## 两种使用方式

**方式一：让你开发的 Agent 调用测试 API。** 可以继续使用自己的 Claude Code、Codex、DSH 或其他编程工具编写代码，仅在项目运行时调用测试 API。这是完成本题最通用的方式，不要求更换编程工具的模型供应商。

**方式二：将编程工具本身连接到中转站。** 需要站点支持该工具使用的协议、工具调用和流式输出，同时测试 Key 获准调用对应模型。不要将图像生成模型配置为编程工具的主对话模型。

## 项目配置模板

将同目录的 [`.env.example`](.env.example) 复制为自己项目的 `.env`，填入单独发放的参数。`.env` 不会被所有工具或程序自动加载，需要在程序入口显式加载或使用环境变量注入。

```gitignore
.env
.env.*
!.env.example
```

不要将真实 Key 写入源码、仓库、生成记录或报错截图；示例文件只保留空值。日志应隐藏鉴权请求头。

## 自编 Agent：Python 调用示例

以下示例**仅适用于已确认支持 OpenAI Chat Completions 的推理接口**。安装依赖：

```bash
python -m pip install openai python-dotenv
```

```python
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(
    base_url=os.environ["REASONING_BASE_URL"],
    api_key=os.environ["REASONING_API_KEY"],
    timeout=120.0,
    max_retries=0,
)

result = client.chat.completions.create(
    model=os.environ["REASONING_MODEL"],
    messages=[{"role": "user", "content": "请回复：连接成功"}],
    max_tokens=64,
)
print(result.choices[0].message.content)
```

Base URL 填 SDK 要求的前缀，例如是否包含 `/v1`，以发放说明为准；不要填完整的 `/chat/completions` 路径。某些模型不接受 `max_tokens`，需按该模型文档调整。

若明确支持 OpenAI 格式的图片 URL 输入，可将消息内容替换为：

```python
messages = [{
    "role": "user",
    "content": [
        {"type": "text", "text": "描述商品可确认的外观，不推测尺寸、材质或功能。"},
        {"type": "image_url", "image_url": {"url": "实际可访问的商品图片URL"}},
    ],
}]
```

该示例需接口服务器能访问图片地址。1688 图片可能受访问限制；下载图片后传 Base64 或上传文件的方式，需按接口实际支持情况选择。只有文本调用成功，不能证明图片理解可用。

**图像生成接口待实际文档补充。** 不要默认使用 `images.generate` 或 `images.edit`：需要先确认商品参考图如何传入、返回 URL 或 Base64、是否轮询等信息，再接入程序。参考图输入能力与模型的商品保真效果也需实际验证。

## Claude Code

如果仅用 Claude Code 编写项目，请使用上面的项目配置即可；项目中的 `REASONING_*` 变量不会自动改变 Claude Code 的模型。

如果希望 Claude Code 本身通过 Nerv 调用模型，需要先确认提供的是 **Anthropic Messages 兼容入口**及可用于 Claude Code 的模型，而不是普通 OpenAI Chat Completions 入口。

在支持该鉴权方式的服务上，可在当前 PowerShell 会话设置：

```powershell
$env:ANTHROPIC_BASE_URL = '招聘对接人提供的 Anthropic 兼容入口'
$env:ANTHROPIC_AUTH_TOKEN = '单独发放的测试 Key'
$env:ANTHROPIC_MODEL = '已授权的准确模型 ID'
claude
```

这里是配置格式示例，请在自己的本地终端填入凭证，不要将含真实 Key 的命令记录提交到仓库。若站点要求 `ANTHROPIC_API_KEY` 等不同鉴权方式，应以该站文档和所用 Claude Code 版本为准；避免同时保留相互冲突的鉴权变量。不要直接把 OpenAI 的 `/v1` 地址当作 Anthropic 入口。

## Codex

如果仅用 Codex 开发项目，无需更换 Codex 自己的模型配置。

如果希望 Codex 本身使用 Nerv，需要先确认站点提供 **Responses 兼容接口**、流式响应及工具调用能力，并获准使用对应模型。单纯支持 Chat Completions 不足以证明可以直接接入 Codex。

支持自定义 provider 的 Codex 版本可参考以下 `config.toml` 结构，将参数替换为实际值；请合并到自己的本地配置，不要覆盖既有配置：

```toml
model = "实际授权的模型ID"
model_provider = "nerv_test"

[model_providers.nerv_test]
name = "Nerv test"
base_url = "实际提供的Responses接口前缀"
env_key = "NERV_TEST_API_KEY"
wire_api = "responses"
```

在启动 Codex 的同一个终端进程中提供 `NERV_TEST_API_KEY`。配置位置和支持字段以安装版本为准。桌面应用未必继承终端环境变量，应按客户端提供的自定义供应商功能设置。不要在模板中写真实 Key。

## DSH（DeepSeek Harness）及其他 Agent 工具

DSH 的不同版本、CLI 与桌面客户端可能采用不同的供应商配置格式。请通过当前版本的“模型／供应商”设置或官方配置说明添加自定义供应商，不要直接套用 Claude Code 的变量或 Codex 的 TOML。

| 配置项 | 填写方式 |
|---|---|
| 协议／Provider 类型 | 与站点实际提供的协议一致；如只提供 Chat Completions，选择支持该协议的入口 |
| Base URL | 对应协议的实际前缀，按界面说明决定是否包含 `/v1` |
| API Key | 单独发放的测试 Key，保存在本地凭证或环境变量中 |
| 模型 ID | 发放说明中的完整 ID，不是自己起的显示名称 |
| 图片、工具调用、流式能力 | 只启用接口与模型实际支持的能力 |

本仓库暂未取得当前 DSH 版本的精确配置规范，因此不提供未经验证的配置文件。如果工具不支持该站协议，可以继续用原有工具编程，让项目代码按受支持协议调用 API。

## 连接验证与错误排查

建议按顺序完成一次简短验证：文字请求 → 商品图片理解 → 带参考图生成一张图片 → 保存结果。不要在参数尚未确认时批量生图。

| 现象 | 优先核对 |
|---|---|
| 401 / 403 | Key 是否正确、是否过期，以及模型与端点权限；具体含义以响应为准 |
| 404 | Base URL、协议路径或模型 ID 是否正确，避免重复拼接 `/v1` |
| 400 / 422 | 参数、图片格式、模型支持范围；不要原样无限重试 |
| 429 | 限流或额度不足，查看错误正文，按服务要求退避或联系对接人 |
| 超时 / 5xx | 保存脱敏错误和请求 ID；生图超时可能仍已执行，确认任务状态后再决定是否重试 |
| 文字成功但图片失败 | 图片模型能力、URL 可访问性、格式与大小限制 |
| 对话成功但 Agent 无法运行 | 流式、工具调用或协议兼容性，不能只凭一次文字回复判断 |

反馈问题时提供时间、客户端版本、协议、模型 ID、HTTP 状态码、请求 ID 和脱敏错误信息。不要发送完整 Key 或带凭证的配置截图。

成果完成后，将自己的 GitHub 仓库链接发送至 **1535185616@qq.com**。领取 API Key 不等于提交成果。
