# NervGate Image 2.5 生图接口说明

[返回题目](../README.md) · [返回资料目录](README.md)

## 候选人使用入口

本文替换此前的通用 API 接入说明。测试 Key 由招聘对接人单独发放，请通过人事提供的微信联系方式领取，备注“实操测试＋姓名＋TECH-001”。不要将真实 Key 提交到 GitHub。

- [单次生成脚本 generate_once.py](image-api/generate_once.py)
- [请求模板 request.json](image-api/request.json)
- [2026-11-29 公开模型目录快照](image-api/catalog-snapshot.json)
- [环境变量模板](.env.example)

请下载脚本与请求模板并放在同一目录。脚本运行时隐藏输入图片 Key；不会自动读取 `.env`。正文中的脚本与本目录版本一致。脚本会把响应正文及排障用响应头保存到本地运行目录；其中可能包含图片数据或私有领取链接，请勿直接提交整个运行目录。文中提到的来源摘要、HTML 和 SHA256SUMS 属于原始资料包，不在本仓库提供。

Claude Code、Codex、DSH 等工具均可用于开发和运行调用脚本，或将接口封装成自己的 Agent 工具；无需将图片模型设置为编程工具的主聊天模型。本文仅说明 Image 2.5 生图，推理模型的配置和权限请另向招聘对接人确认。

**本题需要商品参考图与商品主体一致性。本文的最小脚本是纯文生图示例，参考图接入边界见第 8 节，不代表已经验证参考图流程。参数或权限不明确时联系招聘对接人确认，不要将未经验证的示例当作实测成功记录。**

核对日期：2026-11-29（北京时间）。对象：用户指定的 NervGate 中转站 `https://www.nervgate.com/v1`。本文件供开发者、接手 AI 和接口排障使用，重点是 Image 2.5 文生图。

**验证状态：2026-11-29 已使用临时图片 Key 实际提交两次 Flare 单图请求，均返回 HTTP 503，未取得图片。当前示例不能作为已验证可用的接入方案。正式 API 文档正文仍要求站点登录，未取得正文。本文不是 NervGate 官方发布的文档。**

### 2026-11-29 实测故障记录

测试时间：北京时间 15:52–15:54。地址均为 `POST https://www.nervgate.com/v1/images/generations`，模型均为 `GPT-Image-2.5-Flare`，同一临时 Key，`n=1`，红色杯子的简单提示词，`response_format=b64_json`。未自动重试。

| 测试 | 参数格式 | HTTP | 服务端 X-Request-Id |
|---|---|---|---|
| 公开目录像素格式 | `size=1024x1024` | 503 | `b72d1a77-dae6-4048-80d3-93f973d7ab81` |
| 当前站内工作室格式 | `image_size=1K`、`aspect_ratio=1:1`、当时目录 revision 对应的报价头 | 503 | `f07f06c0-f724-4bc7-a1b8-51ee0f15c107` |

两次均返回 `X-Should-Retry: false`，未返回 `X-Nerv-Image-Receipt`，错误正文相同：

```json
{"error":{"message":"NERV 服务暂时无法完成请求，请凭请求编号联系客服；生成类请求请先查询原任务，不要自动重复提交。"}}
```

两个预先保存的 `Idempotency-Key` 分别为 `nerv-studio-00e9223c-39d1-4829-8716-0ab7deef16fd` 和 `nerv-studio-001f4e2d-e493-4785-8e56-cbfa9f6e5515`。使用原 Key 对 `/v1/images/requests/{Idempotency-Key}` 查询均为 404。把第一条响应的 `X-Request-Id` 或 `X-Client-Request-Id` 放入该任务查询路径均为 400；它们应保留供客服定位日志，不能当作已验证可用于任务查询的 ID。

同一 Key 调用 `GET /v1/models` 返回 200，列表含 Flare；公开图片目录也标为可用。这只能证明目录可读且列有该模型，不能证明生成路由、上游健康或实际计费权限正常。两种参数格式均失败，尚不能认定尺寸字段就是根因，也不能确定是 Key 分组、模型映射、网关内部错误还是上游故障。需要服务商凭上述服务端请求编号检查后台日志及扣费记录；404 不证明未扣费。

**当前处置：暂停重复生成，先由服务商定位故障。以下参数和脚本保留作排障资料，修复后须重新验证出图；参考图流程也未通过实测。**

## 1. 先看结论

- Image 2.5 不是一个统一的 `image2.5` 模型 ID。当前有 Exact、Flare、Sunburst 和各自的 4K、全参等变体，必须使用实际目录的 `model` 值。
- 文生图使用 Images API：`POST https://www.nervgate.com/v1/images/generations`。不要把它当聊天模型发到 `/chat/completions` 或 `/responses`。
- 使用具有目标图片模型权限的 API Key。OpenCode 里已有的 GPT/Gemini 文本 Key 不自动拥有图片路由权限。
- 当前公开目录把这些 Image 2.5 型号的 `size_parameter` 标为 `pixels`。站内工作室的新报价流程却发送 `image_size` 档位和 `aspect_ratio`；两者是不同接入路径，不能混为一份通用参数契约。
- 对外部接入，先按目录的像素参数路径做一张小图验证；若服务要求站内报价流程，应完整核对其扩展契约。不要同时盲传 `size`、`image_size`、`aspect_ratio` 来碰运气。
- 必须处理 `b64_json`、URL、HTTP 202 和原任务查询。超时不等于未生成，不能自动换新的请求 ID 重做。

## 2. 基础地址与认证

| 项目 | 值 / 状态 |
|---|---|
| 本文采用的 API Base URL | `https://www.nervgate.com/v1`，用户原先指定的地址 |
| 文生图地址 | `https://www.nervgate.com/v1/images/generations` |
| 通常的编辑地址 | `https://www.nervgate.com/v1/images/edits`，见编辑边界说明 |
| 认证 | HTTP `Authorization: Bearer <API_KEY>` |
| JSON 请求格式 | `Content-Type: application/json`，UTF-8 |
| 请求防重标识 | `Idempotency-Key`，站内生图真实使用的头 |
| 原任务查询 | `GET /v1/images/requests/{request_id}`，站内前端使用 |
| 结果领取 | `GET /v1/images/results/{receipt_id}`，站内前端使用 |

注意：若 SDK 的 `base_url` 已带 `/v1`，只调用其 `images.generate` 方法；手工请求则把 `/images/generations` 拼到 Base URL。不要重复得到 `/v1/v1/images/generations`，也不要漏掉 `/v1`。

公开设置的 `api_base_url` 还出现了另一个域名 `https://superbaiss.duckdns.org/v1`，而本站工作室前端向当前站点同源地址发请求。**这是地址配置不一致的证据，不是确认它造成了本次故障。** 本文继续使用用户授权的 `www.nervgate.com`；没有把用户 Key 发到这个其他域名，也没有验证它的路由等价性。服务商应明确对外推荐哪个入口。

密钥只放后端环境变量或本地权限受控文件，不放前端页面、仓库、文档或请求截图。图片下载遇到其他域名时，不要把 NervGate 的 Authorization 头一并转发过去。

## 3. Image 2.5 的精确型号

来源：2026-11-29 公开图片目录，`schema_version=2`、`revision=330`、`activated=true`。以下记录属于当时公开的 `NERV 生图 · 全模型` 分组（group_id 56），不是对任意 Key 的权限承诺。

| 应发送的 `model` | 网页显示名（不同时列出） | 目录可用 | 可选分辨率档位 | 当时公开单价，元/张 |
|---|---|---|---|---|
| `GPT-Image-2.5-Exact` | 同名 | 是 | 1K / 2K / 4K | 均 0.05 |
| `GPT-Image-2.5-Flare` | 同名 | 是 | 1K / 2K / 4K | 均 0.05 |
| `GPT-Image-2.5-Sunburst` | 同名 | 是 | 1K / 2K / 4K | 均 0.05 |
| `GPT-Image-2.5-Flare-4K` | 同名 | 是 | 4K | 0.15 |
| `GPT-Image-2.5-Sunburst-4K` | 同名 | 是 | 4K | 0.15 |
| `GPT-Image-2.5-Flare-全参` | `GPT-Image-2.5-Flare-AD` | 是 | 1K / 2K / 4K | 均 0.20 |
| `GPT-Image-2.5-Sunburst-全参` | `GPT-Image-2.5-Sunburst-AD` | 是 | 1K / 2K / 4K | 均 0.20 |
| `GPT-Image-2.5-Flare-原生4K` | 同名 | 是 | 4K | 0.12 |
| `GPT-Image-2.5-Sunburst-原生4K` | 同名 | 是 | 4K | 0.12 |
| `GPT-Image-2.5-Flare-官转4K` | 同名 | **否** | 4K | 目录标价 0.20；不可据此提交 |
| `GPT-Image-2.5-Sunburst-官转4K` | 同名 | **否** | 4K | 目录标价 0.20；不可据此提交 |

价格是公开快照，可能因用户特价、分组、计费方式和后续调整不同。生成前使用当前账户实际报价，不按本表承诺扣费金额。`available=true` 也不证明上游此刻健康。

不要把 `display_name` 当请求 ID。例如网页中的 `...-AD`，当前目录 `model` 实际为 `...-全参`。站内前端还保留小写、点号/连字符不同的旧别名；本文不假定后台接受全部别名，外部调用优先复制当前目录的精确 `model`。

“Exact”“全参”“原生4K”等是服务商的路由名称，不能仅据名称断言上游来源、图片能力或尺寸精度。必须实际检查生成文件。

### 3.1 现有 Key 的只读检查

本次在本机内存中读取已有 Key，仅向用户指定的 `/v1/models` 发送 GET，不打印 Key：

| 已有配置 | HTTP | 返回模型数 | 是否列出 Image 2.5 |
|---|---|---|---|
| `nervgate-gpt` | 200 | 6 | 否 |
| `nervgate-gemini` | 200 | 5 | 否 |

这证明现有两类文本 Key 的模型目录没有列出 Image 2.5，**不能单独据此断言它们调用 Images API 一定被拒绝**。站点前端明确存在“生图专用分组仅支持 generations / edits”的限制提示，因此 `/models` 也不一定适用于所有生图专用 Key。应在账户密钥页面核对实际分组，并使用正确图片 Key 做一次最小真实请求。

## 4. 文生图请求参数

### 4.1 已实测返回 503 的最小模板：像素参数路径

下面是基于公开目录和 Images 兼容接口整理的模板，**2026-11-29 实测返回 503，未出图**。保留它用于复现问题；当前不建议候选人反复提交此请求。

```http
POST /v1/images/generations HTTP/1.1
Host: www.nervgate.com
Authorization: Bearer <从本地安全读取的图片API Key>
Content-Type: application/json
Idempotency-Key: nerv-studio-<本次预先生成并保存的UUID>
```

```json
{
  "model": "GPT-Image-2.5-Flare",
  "prompt": "A simple red ceramic mug on a white background, studio product photography, no text.",
  "n": 1,
  "size": "1024x1024",
  "response_format": "b64_json"
}
```

其他型号的可用性需单独验证，不能把换模型视为已验证的解决办法。**`1024x1024` 的完整支持契约尚未取得；本次请求返回 503，不能证明该值被接受或被拒绝。** 如果响应明确拒绝尺寸，保留错误码并按服务商契约修正，不自动改成其他分辨率冒充成功。

| 参数 | 模板用法 | 已知程度 / 注意点 |
|---|---|---|
| `model` | 精确目录 ID | 当前公开目录可直接核对 |
| `prompt` | 非空提示词字符串 | 站内请求实际使用；最大长度未核实 |
| `n` | 首次固定 `1` | 站内单次请求固定 1；未确认外部接口允许的最大值 |
| `size` | 如 `1024x1024` | 目录声明 pixels；完整尺寸/比例约束待登录文档或真实响应确认 |
| `response_format` | 优先 `b64_json` | 站内新流程实际使用；旧流程使用 url；每个外部型号两者是否都支持待测 |
| `image_size` | 最小模板中不传 | 为档位值的另一条路径，不等同于像素 size |
| `aspect_ratio` | 最小模板中不传 | 站内新流程使用，如 1:1；完整可选值待核对 |
| `quality`、`background`、`output_format`、`moderation`、`seed` | 最小模板不传 | 没有证据证明所有 Image 2.5 路由支持；“全参”不是通用参数授权 |
| `stream` | 不传 | 本次站内生图按非 SSE JSON 读取，不照搬文本模型 stream=true |

### 4.2 站内工作室的新报价路径

当前部署代码 `generateStudioImage` 在存在目录选择时，实际构造的无参考图请求是：

```http
Authorization: Bearer <图片Key>
Content-Type: application/json
Idempotency-Key: nerv-studio-<UUID>
X-Nerv-Image-Price-Revision: <刚取得的目录revision>
```

```json
{
  "model": "GPT-Image-2.5-Flare",
  "prompt": "A simple red ceramic mug on a white background.",
  "n": 1,
  "image_size": "1K",
  "aspect_ratio": "1:1",
  "response_format": "b64_json"
}
```

请求地址仍是 `/v1/images/generations`。其中 revision 必须取当前实际报价，不可永久硬编码为 330。公开报价是默认公开视图，已登录用户报价可能不同，不能把公开版本号当成当前用户一定有效的授权报价。

这是对**站内前端行为的直接观察**，不是证实“所有外部 Key 均可照用”的正式保证。2026-11-29 按此格式和当时公开目录版本 330 做的对照请求也返回 503，未出图。公开目录对 Image 2.5 声明 pixels，而前端统一改为档位，仍应向服务商澄清契约差异；没有后端实现或日志证据，不能把这个差异认定为故障根因。

生产接入应选定并验证一种参数路径：外部像素式，或服务商正式支持的报价档位式。不要将两套字段拼成未经验证的大请求。

## 5. Python 最小调用示例

这是可复制的协议示例，不是已经联网验收的生产 SDK。仅依赖 Python 标准库。代码单次提交、禁自动重发与重定向；最多读取 72 MiB JSON，避免无限制响应。Key 由本地隐藏输入，不打印。

先把请求模板保存为 `request.json`（包内已有），再把下列示例保存为 `generate_once.py`，与 JSON 放在同一目录执行。**运行会产生真实生成和计费。**

```python
import base64
import getpass
import json
import pathlib
import urllib.error
import urllib.request
import uuid

BASE = "https://www.nervgate.com/v1"
LIMIT = 72 * 1024 * 1024

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

root = pathlib.Path(__file__).resolve().parent
body = json.loads((root / "request.json").read_text(encoding="utf-8-sig"))
key = getpass.getpass("NervGate image API key (hidden): ").strip()
if not key:
    raise SystemExit("Empty API key")

# 在发送前持久保存。超时后用它查原任务，不重新生成 UUID 再 POST。
request_id = "nerv-studio-" + str(uuid.uuid4())
run_dir = root / request_id
run_dir.mkdir()
(run_dir / "request-id.txt").write_text(request_id, encoding="utf-8")
(run_dir / "request.json").write_text(
    json.dumps(body, ensure_ascii=False, indent=2), encoding="utf-8"
)
opener = urllib.request.build_opener(NoRedirect)
request = urllib.request.Request(
    BASE + "/images/generations",
    data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
    headers={
        "Authorization": "Bearer " + key,
        "Content-Type": "application/json",
        "Idempotency-Key": request_id,
    },
    method="POST",
)
print("Request ID:", request_id)
print("Local record:", run_dir)

try:
    try:
        response = opener.open(request, timeout=1200)
    except urllib.error.HTTPError as error:
        response = error  # 保留状态、领取编号及有限错误体；不重新提交。
    with response:
        status = response.code
        diagnostic_headers = {
            name: response.headers.get(name)
            for name in (
                "X-Request-Id", "X-Client-Request-Id", "X-Nerv-Image-Receipt",
                "X-Should-Retry", "Retry-After", "Date",
            )
            if response.headers.get(name)
        }
        (run_dir / "response-headers.json").write_text(
            json.dumps({"http_status": status, **diagnostic_headers}, indent=2),
            encoding="utf-8",
        )
        for name, value in diagnostic_headers.items():
            print(name + ":", value)
        receipt = response.headers.get("X-Nerv-Image-Receipt", "")
        (run_dir / "receipt-id.txt").write_text(receipt, encoding="utf-8")
        raw = response.read(LIMIT + 1)
except (OSError, urllib.error.URLError, TimeoutError):
    raise SystemExit("Transport result unknown. Query the saved original request; do not POST again.")

if len(raw) > LIMIT:
    raise SystemExit("Response too large; recover the original result instead of generating again.")
(run_dir / "response.json").write_bytes(raw)
try:
    result = json.loads(raw)
except (ValueError, UnicodeError):
    raise SystemExit("Incomplete/non-JSON response; query original request. Do not generate again.")
if not isinstance(result, dict):
    raise SystemExit("Unexpected JSON shape; query original request.")
if not receipt and isinstance(result.get("receipt_id"), str):
    receipt = result["receipt_id"]
    (run_dir / "receipt-id.txt").write_text(receipt, encoding="utf-8")
print("HTTP:", status)
if status == 202 or result.get("status") == "processing":
    raise SystemExit("Still processing. Use saved request/receipt ID to GET the original result.")
if result.get("needs_review") or result.get("status") == "needs_review":
    raise SystemExit("Needs review. Keep the original identifiers and contact support; do not regenerate.")
if status != 200 or result.get("error") or result.get("status") == "failed":
    error = result.get("error") or {}
    if isinstance(error, dict):
        print("Error code:", error.get("code") or error.get("type") or "unspecified")
    print("Billing state:", result.get("billing_status", "unknown"))
    raise SystemExit("Request not accepted as a delivered image. Verify original task/billing before retry.")

items = result.get("data")
if not isinstance(items, list) or not items:
    raise SystemExit("Empty image result; query original task. Do not regenerate automatically.")
for index, item in enumerate(items, 1):
    if not isinstance(item, dict):
        raise SystemExit("Invalid image item; recover the original result.")
    if item.get("b64_json"):
        try:
            image = base64.b64decode(item["b64_json"], validate=True)
        except (ValueError, TypeError):
            raise SystemExit("Invalid base64; recover the original result.")
        if image.startswith(b"\x89PNG\r\n\x1a\n"):
            extension = ".png"
        elif image.startswith(b"\xff\xd8\xff"):
            extension = ".jpg"
        elif image[:4] == b"RIFF" and image[8:12] == b"WEBP":
            extension = ".webp"
        else:
            raise SystemExit("Unrecognized file bytes; do not mark generation as delivered.")
        target = run_dir / ("image-" + str(index) + extension)
        target.write_bytes(image)
        print("Saved:", target)
    elif item.get("url"):
        # 不打印含领取能力的链接，不自动携带 API Key 下载任意域名。
        target = run_dir / ("image-url-" + str(index) + ".private.txt")
        target.write_text(item["url"], encoding="utf-8")
        print("Image URL saved locally; download and verify bytes before marking delivered:", target)
    else:
        raise SystemExit("No image data; recover the original result.")
```

说明：`timeout=1200` 参照站内 20 分钟等待尺度，是 Python 网络操作超时值，不是承诺总任务耗时；生产程序应另设整体期限。示例不自动轮询、不自动重试，避免在接口尚未厘清时产生重复图片。原图 URL 文件可能具有临时访问能力，要放在私有本地目录。提示词和参考图也应按业务保密要求保存。

生产 SDK 常有默认重试逻辑；接入前必须检查并关闭生成请求的无条件自动重试，随后按服务商的幂等契约实现恢复。不能因为 HTTP 客户端抛异常就把同一业务任务当成全新任务。

## 6. 响应格式与验收

### 6.1 Base64 图片

下面是结构示意，`created` 等字段是否出现按实际响应；省略的 Base64 不可解码：

```json
{
  "data": [
    { "b64_json": "<图片二进制的Base64>" }
  ]
}
```

解码 `data[i].b64_json`，不要误读成 `data[i].base64`，也不要把整段 JSON 保存成 PNG。用文件魔数确认 PNG/JPEG/WebP，再用图片解码器读取真实宽高。没有看到明确格式字段时，不能仅凭扩展名判断。

### 6.2 图片 URL

```json
{
  "data": [
    { "url": "https://<服务商真实返回的图片地址>" }
  ]
}
```

URL 只是交付位置，客户端还需下载原文件并验证可解码。站内代码接受某些同源 `/api/image-results/...`、`/api/media-results/...`、`/i/...` 路径；这是页面自己的白名单，不是外部 SDK 一概只允许这些路径的通用契约。

不要将一个会过期的图片链接当永久资产，不要跟着任意重定向发送 API Key。下载失败先重新领取原结果，不立即重新生图。

### 6.3 HTTP 202 / 待处理

站内代码将 HTTP 202 或 JSON `status=processing` 视为仍在处理，可有 `receipt_id`。即使请求是所谓“同步生图”，客户端也不能只接受 200，否则可能把已接收任务当失败。

`status=failed`、`needs_review=true` 或 `status=needs_review` 需要结合账务状态处理；不能仅因返回 JSON 或 HTTP 2xx 就标记图片成功。

### 6.4 业务完成标准

1. 请求使用目标精确型号且权限通过。
2. 获得实际图片二进制，而不只是响应码或一个未下载的 URL。
3. 图片能被解码，检查实际像素宽高、格式、数量和输出路径。
4. 记录请求 ID、领取编号、HTTP、最终状态与账务状态；不记录 Key。
5. 图片提示词效果与业务要求另行验收；参数 `4K` 不自动证明产物是目标 4K 尺寸。

## 7. 超时、处理中与恢复原任务

### 7.1 标识保存

站内生成请求使用：

```text
Idempotency-Key: nerv-studio-<UUID>
```

客户端应在发出 POST 前生成并保存该 ID。这个格式与当前站内恢复函数的校验相容；并不意味着服务端只接受这一种格式。不要把它当 API Key。

读取并保存响应头：

```text
X-Nerv-Image-Receipt: nervr_<数字>
```

响应体中的 `receipt_id` 也可能提供领取编号。服务端还可能返回 `X-Request-Id` 供排障，其用途和 Idempotency-Key、receipt_id 不同，三者不可混用。

### 7.2 只查询原任务，不重发 POST

使用**原来同一把图片 Key**：

```http
GET https://www.nervgate.com/v1/images/requests/nerv-studio-<原UUID>
Authorization: Bearer <原图片API Key>
```

有领取编号时：

```http
GET https://www.nervgate.com/v1/images/results/nervr_<原数字>
Authorization: Bearer <原图片API Key>
```

这两个是从当前站内前端直接确认的扩展路径，不是所有 OpenAI 兼容站点共有。当前前端大约每 10 秒查一次，单次查询约 30 秒超时，整体等待窗口约 10 分钟。可把它作为有上限的恢复参考，不无限轮询，不承诺服务端保留期或 SLA。

| 原任务查询结果 | 正确处理 |
|---|---|
| 200 且有可用图片 data | 领取、解码/下载、校验并保存原图 |
| 202 / processing | 继续有限 GET 轮询，保持原 ID |
| failed 且 billing_status=released | 站内将其视为已释放预占；结合使用记录核对后，由业务决定是否发起新一轮 |
| failed 但账务未知 | 停止新生成，核查原任务账务 |
| needs_review | 保留 ID，交由服务商核对，不换 Key 重做 |
| 401 / 403 | 核对原 Key、权限，不能用另一把无权 Key 的失败查询推断原任务不存在 |
| 404 | 可能记录尚未可见或 ID 不匹配；当前前端对新 request 查询有短暂等待，不据此立即认定没有扣费 |
| 网络失败、无完整 JSON、5xx | 状态未知，保留证据并恢复查询，别无条件自动重新 POST |

即使保存了 Idempotency-Key，也未核实服务器的去重保留期限、重复请求返回语义及跨路由范围。因此本文件不建议依赖“相同 Key 重 POST 肯定不会再次计费”的假设；优先 GET 原任务。

## 8. 参考图 / 编辑的边界

用户本次重点是文生图；有参考图时再增加此路径。站内旧流程使用 `multipart/form-data` 发 `/v1/images/edits`，字段包括 model、prompt、n、尺寸、response_format，以及重复的 `image[]` 文件字段。让 HTTP 客户端自动写 multipart boundary，不手工仅写一个裸 Content-Type。

当前站内新报价流程有特殊行为：即使上传文件，也可能将 multipart 发到 `/v1/images/generations`，同时附带 `image_size`、`aspect_ratio` 和报价 revision。因此不能只根据“有图”就断言站内一定调用 edits；也不能把这个前端兼容特性宣称为所有外部型号统一支持的契约。

站内前端检查参考文件合计不超过 128 MiB。这只是所观察到的页面限制，不能替代后端限制、单图尺寸、格式、张数或具体 Image 2.5 型号能力。首次排障先去掉参考图和扩展参数，先验证纯文生图。

不要把另一个 Gemini 批量生图教程的参考图上限、200 张任务规则或 `/images/batches` 直接套到 Image 2.5。那是另一套接口和分组。

## 9. 常见错误及当前前端的处理依据

| HTTP / 错误码 | 含义与排查 |
|---|---|
| 401 | Key 失效、错误或认证方式不对；站内登录 Token 不等于模型 Key |
| 402 | 图片余额/额度不足；查图片计费和实际分组，不只查文本模型额度 |
| 403 | 分组、模型、IP 等权限；公开可见型号不等于 Key 可用 |
| 404 | 基址/路径/型号或原任务 ID；注意不能重复 /v1 |
| 409 / idempotency_conflict | 原请求或报价发生冲突；查询旧请求，不换 ID 自动重做 |
| image_price_changed | 获取当前报价并重新确认；核查旧请求是否已提交 |
| image_price_unavailable | 当前分组/型号/档位不可售或报价不可用；别按旧快照提交 |
| billing_mode_changed | 计费方式变化，重新确认账户设置 |
| image_protocol_not_supported | 图片参数组合或型号协议不兼容，简化到最小模板排查 |
| invalid_request_error | 参数、尺寸、比例或上传内容不合要求；保留脱敏详细错误 |
| 413 | 参考图/请求体过大；先验证无参考图 |
| 429 | 并发或速率，遵循 Retry-After 并减少并发；不要无限自动重试 |
| 503 / image_upstream_cooling_down | 上游冷却；前端停止后续轮次，并核对原任务预占是否已释放 |
| image_result_unverified | 结果未能确认；通过原任务/领取编号恢复，不立即重生成 |
| 200 但 data=[] 或字段缺失 | 不是图片成功；检查原任务与实际返回结构 |
| JSON 解析失败或 Base64 截断 | 返回可能过大、代理截断或超时；恢复原文件，不用新 POST 补救 |
| 能返回 URL 但网页打不开 | 下载地址过期、域名/CORS/页面白名单等；先区分 API 成功与展示失败 |

服务商错误信息可能比 HTTP 状态更具体。排障留存精确 error.code/type、脱敏 message 和请求标识；本文最小代码只打印错误码，以免把任意上游响应当成可公开日志。

## 10. 本次找到的问题线索与待确认项

| 发现 | 已有证据 | 结论边界 |
|---|---|---|
| Image 2.5 名称/别名较多 | 公开目录与前端内置旧列表不同；AD 显示名对应全参请求 ID | 容易抄错 model，尚未证明用户当前请求一定抄错 |
| 生图 Key 与现有文本 Key 目录不同 | 本机 GPT/Gemini Key 的目录均无 Image 2.5 | 应核对生图权限，不能只凭目录断言请求必失败 |
| 参数路径不一致 | 公开目录 pixels；工作室报价流程发送 image_size / aspect_ratio | 需服务商说明外部 API 契约；可能有转换，不能直接定为 bug |
| API Base URL 配置不一致 | 用户入口、同源请求与公开设置的其他域名不同 | 需确认推荐入口；本次不向其他域名发 Key |
| 有原图领取和任务恢复流程 | 当前前端实际使用请求/领取 API、202、账务状态 | 客户端若只认同步 200 或超时重做，可能误判或重复提交 |
| 部分官转4K 路由不可用 | 快照 available=false | 不应按目录标价判断可调用 |

尚缺：正式登录文档的完整参数表、用户当前失败请求的脱敏内容、具体使用的 Image 2.5 变体和图片 Key 分组、一次计费生成的请求/响应与原图。缺这些证据，不能定位“这次接口问题”的唯一根因，也不能声称问题已修复。

建议拿到以下信息即可继续定位，不需要用户贴明文 Key：具体 model、调用路径、请求字段（隐去认证/敏感 prompt）、HTTP 状态、error.code/type、Idempotency-Key、receipt_id、是否有扣费记录、是否实际返回原图。引用图片内容只限用户授权的业务范围。

## 11. 给接手 AI 的执行清单

1. 阅读本文件和同包来源快照，明确哪些已核对、哪些待实测。
2. 使用 `www.nervgate.com`，Key 本地隐藏输入；先核对图片专用分组与目标精确型号。
3. 取得执行时当前目录/报价；不要用旧 revision、旧可用状态或显示名。
4. 一次只测一张纯文生图，先不带参考图、质量/背景/流式等扩展字段。用 request.json 模板前先核对 size 契约。
5. 提交前持久保存请求 ID，关闭客户端无条件自动重试，保存响应领取编号。
6. 响应不确定时只查原任务；处理中有限轮询；账务未知或 needs_review 停止新任务。
7. 有文件后检查魔数、解码和像素尺寸，写入实际调用记录，才可标“此型号实测出图成功”。
8. 未经用户要求，不修改 OpenCode 现有文本模型 provider、不把图片模型简单塞进聊天模型列表就宣称完成图片接入。Images API 需要工具/脚本/支持图片的客户端来调用。

## 12. 来源与复核方法

以下均为 2026-11-29 从 NervGate 当前部署读取：

- 正式文档入口：<https://www.nervgate.com/custom/f5bdbda60043e834>，由站点 `doc_url` 与“生图API文档”菜单指向。
- 正式正文请求：<https://www.nervgate.com/api/v1/pages/nerv-image-api>，无登录请求返回 401；本次未拿到正文，不冒充已读。
- 公开设置：<https://www.nervgate.com/api/v1/settings/public>，用于核对文档入口和地址配置。
- 公开图片目录：<https://www.nervgate.com/api/v1/nerv-images/catalog/public>，用于核对 model、display_name、尺寸类型、报价与可用状态。
- 当前生图工作室前端：<https://www.nervgate.com/assets-current-20261125/NervStudioView-mvkyfCX-.js>，用于核对实际 HTTP 路径、参数构造、响应解析、领取与重试行为。
- 当前目录客户端：<https://www.nervgate.com/assets-current-20261125/imageCatalogClient-CIXDNcxP.js> 与目录校验模块 <https://www.nervgate.com/assets-current-20261125/imageCatalog-CmV-TKbj.js>。
- 已有两类 Key 的只读 `/v1/models` 检查：结果见第 3.1 节；未执行真实生图，不产生本次生成费。

同包保存了仅 Image 2.5 的公开目录快照和来源哈希记录，便于后续比对。前端静态资源名含部署哈希，站点升级后可能失效；未来应从首页当前资源重新定位，不把旧 JS 地址视为永久 API。

本文件不含真实 Key、登录 Token 或图片领取链接。不修改此前的 OpenCode 新电脑交接包，以免把不同任务的版本和验证状态混在一起。
