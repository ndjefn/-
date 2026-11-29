# 生图型号实测记录（2026-11-29）

[接口说明](api-access.md) · [资料目录](README.md)

## 范围与结论

北京时间2026-11-29 16:59–17:02，对当时公开目录中其余24个可用型号各提交一次文生图，18个成功、6个失败。加上16:52已成功的普通 `GPT-Image-2.5-Flare`，当日共19个型号成功出图。结果仅说明该时间、该Key和本次参数的表现，不是持续可用率或模型质量排名。

每款 `n=1`，`aspect_ratio=1:1`，使用最低可选档位；仅4K型号使用4K，其余使用1K。提示词统一为白底红色陶瓷杯产品摄影、无文字。使用 `/v1/images/generations`、`response_format=b64_json`，无额外分组头、无自动重新生成，最多三路并行。测试Key的允许分组含「NERV 生图 · 全模型」。

成功标准为取得图片数据、完成文件解码并读取实际尺寸；18张均已通过解码检查。17张为PNG，Seedream-5.5为JPEG，均可见红色杯子。此测试未验证商品参考图、俄语文字、产品主体一致性或全部分辨率。

## 各型号结果

耗时为本次单次调用及本地结果处理的近似时长，三路并行下不可视为正式性能基准。

| 型号 | 档位 | 结果 | 实际像素 | 耗时（秒） |
|---|---|---|---|---:|
| GPT-Image-2 | 1K | 成功 | 1254×1254 | 21.3 |
| GPT-Image-2-Exact | 1K | 成功 | 1024×1024 | 20.6 |
| GPT-Image-2-官渠 | 1K | 成功 | 1024×1024 | 37.8 |
| GPT-Image-2.5-Exact | 1K | 成功 | 1024×1024 | 16.3 |
| GPT-Image-2.5-Flare-4K | 4K | 503，无可用渠道 | — | 1.6 |
| GPT-Image-2.5-Flare-全参 | 1K | 成功 | 1024×1024 | 23.1 |
| GPT-Image-2.5-Flare-原生4K | 4K | 502，上游访问被拒绝 | — | 8.8 |
| GPT-Image-2.5-Sunburst | 1K | 成功 | 1254×1254 | 18.4 |
| GPT-Image-2.5-Sunburst-4K | 4K | 503，无可用渠道 | — | 1.1 |
| GPT-Image-2.5-Sunburst-全参 | 1K | 成功 | 1024×1024 | 21.8 |
| GPT-Image-2.5-Sunburst-原生4K | 4K | 502，上游访问被拒绝 | — | 6.8 |
| GPT-Image-2.6-Exact | 1K | 成功 | 1024×1024 | 18.4 |
| GPT-Image-2.6-Flare | 1K | 成功 | 1254×1254 | 17.3 |
| GPT-Image-2.6-Flare-Exact | 1K | 成功 | 1024×1024 | 20.2 |
| GPT-Image-2.6-Sunburst | 1K | 成功 | 1254×1254 | 22.5 |
| GPT-Image-2.6-Sunburst-Exact | 1K | 成功 | 1024×1024 | 23.4 |
| Grok-Image-2 | 1K | 503，无可用渠道 | — | 1.4 |
| Nano-Banana | 1K | 成功 | 1024×1024 | 9.1 |
| Nano-Banana-2 | 1K | 成功 | 1024×1024 | 13.2 |
| Nano-Banana-2-Lite | 1K | 成功 | 1024×1024 | 26.2 |
| Nano-Banana-2.1 | 1K | 成功 | 1024×1024 | 34.6 |
| Nano-Banana-Pro | 1K | 成功 | 1024×1024 | 38.7 |
| Seedream-5.0-Pro | 1K | 503，无可用渠道 | — | 1.2 |
| Seedream-5.5 | 1K | 成功，JPEG | 1024×1024 | 22.5 |

普通Flare此前为1K档位成功，实际1254×1254。普通型号的档位不等于固定像素；本次Exact型号的1K正方形成品均为1024×1024。四个带4K后缀的型号全部失败，不能据此推断普通型号选择4K档位也必然失败，该组合尚未测试。

## 失败任务与客服定位

| 型号 | 原响应错误 | X-Request-Id |
|---|---|---|
| GPT-Image-2.5-Flare-4K | model_not_found / No available channel | `0ecdf46a-f471-47a2-832b-a81c37db4a6c` |
| GPT-Image-2.5-Flare-原生4K | upstream_error / Upstream access forbidden | `676b2515-8b1a-4aaa-8386-5876dc6239d9` |
| GPT-Image-2.5-Sunburst-4K | model_not_found / No available channel | `46a8a3d6-a017-4970-b91f-836749a3da98` |
| GPT-Image-2.5-Sunburst-原生4K | upstream_error / Upstream access forbidden | `0c86f3c5-98fe-427c-a596-90408e9b07b8` |
| Grok-Image-2 | model_not_found / No available channel | `4dde681a-5efc-4839-aa6e-84bd2576af71` |
| Seedream-5.0-Pro | model_not_found / No available channel | `f9b25b25-76bf-41a0-ba50-a5acf0e9454e` |

6项均有领取编号，使用原Key通过结果领取接口查询，均返回 `status=failed`，无图片。查询未返回 `billing_status`，无法仅凭响应确认释放预占或退款到账；最终须核对账户账单。

目录的 available=true 不等于实际渠道健康。本次测试Key下已有18款成功，因此不能将这6项都简单归结为整个Key未获生图权限；需要服务商分别检查对应型号的渠道映射和上游访问权限。

24项按当时公开报价的计划总额为2.22元；其中18项成功型号的公开标价合计1.45元。它们是报价参考，不是已核实扣费金额，也不将共享账户用量变化当作本次费用。
