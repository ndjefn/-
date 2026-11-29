# NervGate Image 2.5 生图接口说明

[返回题目](../README.md) · [资料目录](README.md)

核对日期：2026-11-29。本文依据登录后读取的 [NervGate 官方生图 API 文档](https://www.nervgate.com/custom/f5bdbda60043e834)整理，该页面自标更新日期为 2026-11-18。本文为测试配套接入说明，不是官方发布文件。

**验证结果（2026-11-29 16:52 更新）：Flare 文生图复测成功，HTTP 200，已解码并检查一张1254×1254的PNG红色杯子图。成功请求使用本文的 image_size=1K、aspect_ratio=1:1 格式，没有额外分组请求头或分组字段。测试 Key 的允许分组已包含生图分组。参考图流程尚未实测。**

**17:02 补充：其余24个可用型号已各测一张，18个成功、6个失败；加上普通Flare，共19个型号已成功文生图。完整型号、尺寸、耗时和错误见[型号实测记录](image-model-tests.md)。带4K后缀的四款、Grok-Image-2及Seedream-5.0-Pro本次失败，请勿将目录可用当作实测通过。**

## 已验证的接入步骤

1. **先配分组**：在 NervGate「API 密钥」中找到目标 Key，进入「选择分组」或「编辑」，绑定「NERV 生图 · 全模型」。专供本题的 Key 建议仅保留该分组；由招聘方完成配置，候选人无需获得账户管理权限。
2. **使用正确的地址与参数**：Base URL 为 `https://www.nervgate.com/v1`，文生图调用 `POST /images/generations`。先用 `GPT-Image-2.5-Flare`、`image_size=1K`、`aspect_ratio=1:1`、`n=1`、`response_format=b64_json`。
3. **按成功请求调用**：只需 Bearer 图片 Key、JSON Content-Type 和预先保存的 Idempotency-Key；本次成功请求没有额外分组头，没有在生图JSON中传 `group_id`，也没有传报价版本头。分组由服务端的 Key 配置决定。
4. **运行配套脚本**：下载 [generate_once.py](image-api/generate_once.py) 和 [request.json](image-api/request.json) 放在同一目录，执行 `python generate_once.py`，按提示隐藏输入图片 Key。首次提交一次；同目录再次运行只查询原操作。
5. **检查结果再接入 Agent**：成功必须取得并解码图片，不能只看HTTP 200。失败或超时先用原操作查询，不循环重新生成。文生图通过后，再按第3节接入商品参考图并检查商品主体一致性。

完整请求头与JSON见第2节；固定分组的管理配置见第1节。不要把密钥管理接口参数复制到生图请求里。

### 已验证型号与本次失败型号

以下结果均为2026-11-29单张文生图，不代表其他档位、参考图或持续可用性也已验证。普通GPT型号（不含Exact、官渠和全参）本次实际1254×1254，其余成功型号均为1024×1024。

| 系列 | 本次成功的完整模型名 |
|---|---|
| GPT-Image-2 | `GPT-Image-2`、`GPT-Image-2-Exact`、`GPT-Image-2-官渠` |
| GPT-Image-2.5 | `GPT-Image-2.5-Flare`、`GPT-Image-2.5-Exact`、`GPT-Image-2.5-Sunburst`、`GPT-Image-2.5-Flare-全参`、`GPT-Image-2.5-Sunburst-全参` |
| GPT-Image-2.6 | `GPT-Image-2.6-Exact`、`GPT-Image-2.6-Flare`、`GPT-Image-2.6-Flare-Exact`、`GPT-Image-2.6-Sunburst`、`GPT-Image-2.6-Sunburst-Exact` |
| Nano-Banana | `Nano-Banana`、`Nano-Banana-2`、`Nano-Banana-2-Lite`、`Nano-Banana-2.1`、`Nano-Banana-Pro` |
| Seedream | `Seedream-5.5` |

| 本次失败的完整模型名 | HTTP与原因 | 接入时的处理 |
|---|---|---|
| `GPT-Image-2.5-Flare-4K`、`GPT-Image-2.5-Sunburst-4K` | 503，分组下无可用渠道 | 暂不作为默认型号，向服务商核对渠道映射 |
| `GPT-Image-2.5-Flare-原生4K`、`GPT-Image-2.5-Sunburst-原生4K` | 502，上游访问被拒绝 | 向服务商核对上游访问权限 |
| `Grok-Image-2`、`Seedream-5.0-Pro` | 503，分组下无可用渠道 | 向服务商核对对应型号渠道 |

6个失败任务均已查询确认为 failed，但未返回费用释放状态，退款需核对账单。普通型号选4K档位与名称带4K后缀是不同组合，不能用本次后缀型号失败推断所有4K请求都会失败。详细耗时及排障编号见[完整实测记录](image-model-tests.md)。

## 1. 领取凭证与配置

通过人事提供的微信联系方式领取图片 Key，备注“实操测试＋姓名＋TECH-001”。真实 Key 不得写入代码、GitHub、日志或截图。

| 项目 | 值 |
|---|---|
| Base URL | `https://www.nervgate.com/v1` |
| 鉴权 | `Authorization: Bearer <图片API Key>` |
| Key 模型权限查询 | `GET /v1/models` |
| 文生图 / 带参考图生成 | `POST /v1/images/generations` |
| 参考图编辑 | `POST /v1/images/edits` |
| 原任务查询 | `GET /v1/images/requests/{request_id}` |
| 结果领取 | `GET /v1/images/results/{receipt_id}` |

Base URL 已含 `/v1`，不要再次拼接 `/v1`。使用具有生图分组权限的 API Key，网页登录令牌不能代替图片 Key。模型列表含目标型号仅证明目录权限，不证明生成通道此刻可用。

### 生图分组检查（必读）

1. 招聘方发放 Key 前，在密钥管理页核对该 Key 绑定的分组，确认请求会走支持目标图片型号的生图分组。
2. 不要仅凭 `/v1/models` 中出现 Flare 就认定分组正确；本次错误分组下仍能读取包含 Flare 的列表。
3. 已核对的固定分组方法：进入「API 密钥」，找到目标 Key，使用该行的「选择分组」或「编辑」，将绑定分组设置为「NERV 生图 · 全模型」。若希望专供生图，应只保留该分组，保存后核对页面不再显示其他分组的自动分配。不要修改正在供其他业务使用的 Key，可另建生图专用 Key。
4. 当前测试 Key 的配置是多分组，允许分组中包含生图分组；此配置下普通 Flare 请求已成功。它证明本次无需额外分组头，但不等于任意多分组组合都能正确路由。
5. 发放候选人前先实际生成一张图并核对结果和费用；随后验证带商品参考图的完整链路。

前端部署代码确认，保存分组调用的是**站点密钥管理接口** `PUT /api/v1/keys/{key_id}`，固定单分组的数据结构为：

```json
{"group_id": 56, "group_ids": [56]}
```

56 是本次站点中「NERV 生图 · 全模型」的 ID，可能随配置变化，应以当时页面为准。这个接口需要账户管理权限，推荐通过页面操作；**这不是 `/v1/images/generations` 的请求体，不能将这两个管理字段直接加入生图JSON。** 本次只读取了分组配置，没有更改账户 Key 的绑定。

示例脚本不额外指定分组，使用服务端对该 Key 的实际路由配置。没有取得逐请求覆盖分组的官方请求头规范，不猜测 `X-Group` 等字段。若 Key 尚未配置为正确生图分组，应先完成配置。

精确模型 ID 使用 `GPT-Image-2.5-Flare`。`...-全参`、`...-4K`、`...-原生4K` 是其他型号，不可混用。当前目录中普通 Flare 支持 1K/2K/4K、默认 2K；档位与价格请读取[实时公开目录](https://www.nervgate.com/api/v1/nerv-images/catalog/public)，个人报价以账户为准。[随附快照](image-api/catalog-snapshot.json)仅供历史核对。

Claude Code、Codex、DSH 可用于开发或运行图片调用工具，无需把图片型号配置成主聊天模型。Agent 所需推理模型凭证另向招聘对接人确认。[环境变量模板](.env.example)供自编 Agent 使用。

## 2. 按官方文档构造请求

```http
POST https://www.nervgate.com/v1/images/generations
Authorization: Bearer <图片API Key>
Content-Type: application/json
Idempotency-Key: image-<预先生成并保存的UUID>
```

```json
{
  "model": "GPT-Image-2.5-Flare",
  "prompt": "A simple red ceramic mug on a white background, studio product photography, no text.",
  "image_size": "1K",
  "aspect_ratio": "1:1",
  "n": 1,
  "response_format": "b64_json"
}
```

- 新接入使用 `image_size` 与 `aspect_ratio`，不再推荐旧示例的 `size=1024x1024`。不要混填冲突的像素尺寸和档位。
- 官方对外示例不要求 `X-Nerv-Image-Price-Revision`。站内报价流程的头不是本示例的必填项。
- 通用首次请求 `n=1`，省略 `stream` 或设置为 `false`。
- 普通 Flare 的 1K/2K/4K 是档位，成品像素读取 `actual_size` 或实际文件；不套用 Exact 型号的精确尺寸表。
- `quality`、`seed`、`background`、`mask` 等不是所有型号共享能力，首次接入不添加未经确认的字段。

## 3. 商品参考图

官方文档规定 `/images/generations` 和 `/images/edits` 均可带参考图；编辑接口至少需要一张。JSON 使用 `image` 字符串数组：

```json
{
  "model": "GPT-Image-2.5-Flare",
  "prompt": "保持参考图商品的形状、颜色和结构，只替换为浅灰背景，不增加配件。",
  "image_size": "1K",
  "aspect_ratio": "1:1",
  "n": 1,
  "response_format": "b64_json",
  "image": ["https://your-domain.example/product.png"]
}
```

地址必须替换成可直接下载、无需登录的真实 HTTPS 图片文件，不能使用商品网页或网盘预览页。也可使用完整 `data:image/png;base64,<内容>`，JPEG/WebP 使用对应 MIME，不能传裸 Base64。

本地文件使用 multipart，重复 `image[]` 文件字段，保留顺序，同时传 `model`、`prompt`、`image_size`、`aspect_ratio`、`n`、`response_format`。不要手工设置 multipart 的 Content-Type，交给客户端生成 boundary；不要将 URL 放入文本 `image[]`。

官方文档未公布普通 Flare 的统一参考图数量和体积硬上限，不自行承诺“最多10张”或“无限制”。本题需要验证商品主体一致性；**本次未实测成功参考图流程，文档支持不等于已经通过验收。**

## 4. 防重与正确恢复查询

每个新作品先生成并保存独立 `Idempotency-Key`。超时、503 或连接中断后，先查询原操作，不自动重新 POST。

**没有领取编号时，官方恢复规则为：**

```text
request_id = "nerv-idem-" + SHA256(Idempotency-Key.strip().encode("utf-8")).hexdigest()
GET https://www.nervgate.com/v1/images/requests/{request_id}?response_format=b64_json
```

不能直接将防重编号、`X-Request-Id` 或 `X-Client-Request-Id` 当作上述恢复编号。服务端请求头编号应保留供客服定位日志。

若有 `receipt_id`、`poll_url`、`X-Nerv-Image-Receipt` 或 `X-Nerv-Image-Poll-Url`，保存并使用原 Key 领取。仅向原站点 `/v1/images/results/` 或 `/v1/images/requests/` 路径发送 Key。以 `/v1` 开头的路径拼接到站点域名，不要再拼到带 `/v1` 的 Base URL。

| 结果 | 处理 |
|---|---|
| 202 / processing | 按 Retry-After 等待；未给出时按官方建议每10秒 GET 原任务 |
| success 且 data 有图片 | 保存并校验图片 |
| failed 且 billing_status=released | 失败且预占已释放，停止查询 |
| completed 但 data 为空 | 核查原响应，不能当成成功拿到图片 |
| needs_review / 未知状态 | 保存编号联系支持 |
| 404 | 可能未登记或编号/Key不匹配；不能据此认定未计费或允许重做 |

官方说明失败应释放预占，但客户端超时不代表任务失败。最终费用以账户记录为准。

## 5. 示例脚本

下载 [generate_once.py](image-api/generate_once.py) 与 [request.json](image-api/request.json)，放在同一目录，使用 Python 3 执行 `python generate_once.py`。仅依赖标准库，隐藏输入 Key，不自动读取 `.env`。

首次运行保存状态并提交一次；同目录重跑只 GET 原操作，不再生成。脚本单次查询后退出，不自动持续轮询。确认原任务状态后，要创建另一项新作品，请在新的工作目录放置脚本和模板。不要为了重试而删除原状态。

运行目录保存请求参数、响应正文、服务端请求编号及结果，可能含产品素材、图片或私有领取链接，请勿直接公开。脚本识别 Base64 图片并按文件头保存；URL 只保存至本地私有文本，下载时不要携带 NervGate Key。

## 6. 2026-11-29 实测与分组问题

### 16:52 成功复测

同一测试 Key，使用第2节的普通 Flare 单图请求，无额外分组头、无报价头，HTTP 200。收到 `data[].b64_json`，解码为有效PNG，1254×1254，1293877字节，内容为白底红色陶瓷杯。1K是档位，未将其错误地当作固定1024×1024。

- 操作编号：`image-6de803ed-0663-4951-8938-b7c0048137b6`
- 领取编号：`nervr_3031907`
- 响应中的 X-Request-Id：`89cc155b-847f-465b-97cb-2249ec421d58, ffe8844e7844c841`

读取密钥配置确认允许分组包含当前生图分组56。本次没有修改 Key 的绑定，也没有添加逐请求分组参数。未独立核对本单账单，不用账户累计用量差额推断本单费用。参考图与商品一致性尚需另行验证。

### 此前的失败记录

北京时间 15:52–15:59，使用同一临时图片 Key、同一 Flare 型号、相同简单杯子提示词、`n=1`，未自动重试：

| 测试 | 参数格式 | HTTP | 服务端 X-Request-Id |
|---|---|---|---|
| 1 | 旧像素格式 size=1024x1024 | 503 | `b72d1a77-dae6-4048-80d3-93f973d7ab81` |
| 2 | image_size=1K、aspect_ratio=1:1，带当时站内报价头 | 503 | `f07f06c0-f724-4bc7-a1b8-51ee0f15c107` |
| 3 | 官方对外格式 image_size=1K、aspect_ratio=1:1，不带报价头 | 503 | `7cc3a0bb-3495-411c-9ef3-1f88f9dd24ab` |

三次均未取得图片或领取编号，均返回 `X-Should-Retry: false`：

```json
{"error":{"message":"NERV 服务暂时无法完成请求，请凭请求编号联系客服；生成类请求请先查询原任务，不要自动重复提交。"}}
```

按官方 SHA256 恢复规则查询三次原操作均为 404。同一 Key 的 `/v1/models` 返回200并含 Flare。登录后渠道状态页没有展示 Flare 生图健康状态，不能用其文本模型的“正常”证明图片服务正常。

后续招聘方反馈已定位为分组问题：生图请求需要走对应的生图分组。客服对话提示检查 Key 是否绑定了其他分组，并表示可以固定走生图分组。随后已核对页面设置与密钥管理接口，方法见第1节；未取得逐请求覆盖分组的官方头规范，本次成功也未使用这类头。客服同时反馈此前未扣到费用，最终仍以账户记录核对。

旧说明把防重编号直接用于恢复查询是错误的，现已修正；旧像素模板也已替换。这两项属于客户端接入修正，此前503由招聘方反馈定位为分组配置问题。失败记录保留作排障证据；后续16:52文生图已复测成功，参考图及费用仍需核对。
