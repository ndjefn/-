# 鸥赞实操测试 · 1688 商品采集器（v1.0.0）

本工具是 **TECH-001：1688 商品理解与 Ozon 俄语电商套图 Agent** 的配套采集器。可直接使用，也可按题目需要改造；修改后请在成果仓库中说明。

请下载 `TECH-001_1688商品采集器_v1.0.0.zip` 并解压安装；如果已下载整个题目仓库，也可直接加载本 `collector` 目录。采集器负责导出商品数据与图片 URL，**不包含推理、生图 API 或测试 Key，也不会自动下载全部图片、完成商品分析或生成套图**。

采集结果需要自行核对，尤其是选定 SKU、缺失字段及尺寸含义。`packageDimensions` 等包装尺寸不能直接当作商品本体尺寸；图片 URL 需要后续链路自行获取与处理。下方 JSON 仅为字段示例，不是本题输入商品。

一款轻量、纯净、**100% 本地运行**的 Chrome / Edge 浏览器扩展（Manifest V3），专门用于提取 1688 商品详情页（`detail.1688.com/offer/*.html`）的结构化商品数据，并支持一键导出或复制标准 JSON。

---

## 一、核心特性

1. **多模板深度兼容解析**
   - 兼容 1688 新旧多种详情页前端架构（`globalData`、`__INIT_DATA`、SSR 脚本节点、React 组件状态及 DOM 表格兜底）。
   - 支持 Shadow DOM 详情图文区域图片提取，自动过滤店铺推荐与无关装饰图标。
2. **全量结构化商品与 SKU 数据**
   - **基础信息**：商品 ID（`offerId`）、标准链接、商品标题、类目信息、文本属性描述、最低/最高采购价（元）。
   - **图片资源**：商品主图列表（`images`）、详情长图列表（`detailImages`）、每个 SKU 对应的独立规格图（`_skuImage`），全部归一化为高清原图链接。
   - **SKU 规格矩阵**：完整提取规格名称、多维属性描述、单品采购价、可售库存、`skuId` 与 `specId`。
   - **物流包装参数**：自动提取整品与单 SKU 级别的重量（克/千克）及包装长宽高，并将 `mm` / `cm` 自动换算归一化为标准厘米（`cm`）结构。
3. **本地采集 · 无业务后端依赖**
    - 插件本身无独立账号体系，无业务后端；采集时使用商品页面信息及官方详情描述接口。
   - 仅申请 `detail.1688.com` 页面读取权限与 1688 官方详情描述接口（`www.alibaba.com/event/app/mainAction/desc.htm`）访问权限。
4. **便捷的导出与批量管理体验**
   - **详情页右侧可拖拽悬浮面板**：一键采集、下载单个 JSON、一键复制 JSON 到剪贴板、页内直接展开预览 JSON，支持开启「采集后自动下载 JSON」。
   - **右上角工具栏弹窗（Popup）**：自动在浏览器本地保存最近采集的 20 条商品，支持单条重下/复制，或点击 **「合并导出全部」** 一次性导出多商品 JSON 数组。

---

## 二、安装步骤（Chrome / Edge 通用）

1. 将 `TECH-001_1688商品采集器_v1.0.0.zip` 解压到本地固定文件夹（例如 `D:\TECH-001-collector`，注意安装后不要删除该文件夹）。
2. 打开浏览器的扩展管理页面：
   - **Chrome 浏览器**：在地址栏输入 `chrome://extensions/` 并回车
   - **Edge 浏览器**：在地址栏输入 `edge://extensions/` 并回车
3. 打开页面右上角（或左侧栏）的 **「开发者模式」** 开关。
4. 点击 **「加载已解压的扩展程序」**（Edge 显示为「加载解压缩的扩展」）。
5. 选中刚才解压出来的文件夹（包含 `manifest.json` 的那一层目录），点击「选择文件夹」即可完成安装。

---

## 三、使用指南

### 方式 1：在 1688 商品详情页采集
1. 用浏览器打开任意 1688 商品详情页（地址格式为 `https://detail.1688.com/offer/xxxxxxxxxxxx.html`）。
   > 提示：若遇到 1688 提示登录或滑块验证，请先在页面正常完成登录/验证。
2. 页面右侧会自动出现绿色的 **「鸥赞 · 1688 商品采集器」** 悬浮窗（按住窗口顶部标题栏可任意拖动位置，点击右上角 `−` 可折叠收起）。
3. 点击 **「一键采集当前商品」**，约 1~2 秒即可提取完毕：
   - 点击 **「下载 JSON」**：保存为 `1688_<商品ID>_<商品标题>.json`。
   - 点击 **「复制 JSON」**：将格式化好的完整 JSON 复制到系统剪贴板，可直接粘贴给 AI、自动化脚本或自身业务系统。
   - 点击 **「展开 / 收起 JSON 预览」**：在当前网页内直接检视提取结果。
   - 勾选 **「采集完成后自动下载 JSON 文件」**：适合连续打开多个商品快速落盘采集。

### 方式 2：批量合并导出历史记录
1. 点击浏览器右上角扩展图标，打开 **「鸥赞 · 1688 商品采集器」** 弹窗。
2. 在「最近采集记录」列表中可查看最近采集的最多 20 款商品：
   - 支持对任意历史商品单独 **下载 JSON / 复制 JSON / 打开原链接**；
   - 点击列表右上角的 **「合并导出全部」**，即可把当前缓存的所有商品一次性打包下载为一个 JSON 数组文件（`1688_批量导出_N条_时间戳.json`）。

---

## 四、导出 JSON 字段字典

```json
{
  "offerId": "789012345678",
  "sourcePlatform": "1688",
  "sourceUrl": "https://detail.1688.com/offer/789012345678.html",
  "collectedAt": "2026-11-27T07:00:00.000Z",
  "productName": "跨境新款便携式桌面收纳盒 多格大容量文具整理架",
  "priceMinCny": 8.5,
  "priceMaxCny": 14.9,
  "sourceCategory": {
    "categoryId": 1031910,
    "categoryName": "收纳盒"
  },
  "images": [
    "https://cbu01.alicdn.com/img/ibank/O1CN01xxxxxx.jpg"
  ],
  "detailImages": [
    "https://cbu01.alicdn.com/img/ibank/O1CN01yyyyyy.jpg"
  ],
  "weight_g": 420,
  "packageSize": "24x16x12cm",
  "packageDimensions": {
    "length_cm": 24,
    "width_cm": 16,
    "height_cm": 12,
    "unit": "cm"
  },
  "skuList": [
    {
      "name": "奶油白 / 大号三格",
      "specDesc": "颜色: 奶油白; 规格: 大号三格",
      "purchasePrice": 14.9,
      "stock": 5800,
      "specId": "a1b2c3d4e5f6",
      "_skuId": "5123456789012",
      "_weight_g": 420,
      "_weight_kg": 0.42,
      "_dimensions": {
        "length_cm": 24,
        "width_cm": 16,
        "height_cm": 12,
        "unit": "cm"
      },
      "_skuImage": "https://cbu01.alicdn.com/img/ibank/O1CN01zzzzzz.jpg"
    }
  ],
  "description": "材质: ABS\n产地: 浙江义乌\n...",
  "rawEvidence": {
    "weight_g": 420,
    "packageSize": "24x16x12cm",
    "descSource": "alibaba_desc_api",
    "detailHtml": "<div>...</div>"
  }
}
```

### 字段说明表

| 字段路径 | 类型 | 说明 |
| :--- | :--- | :--- |
| `offerId` | `string` | 1688 商品唯一数字 ID |
| `sourcePlatform` | `string` | 固定为 `"1688"` |
| `sourceUrl` | `string` | 去除了追踪参数的干净商品详情页 URL |
| `collectedAt` | `string` | 采集时间（ISO 8601 UTC 时间戳） |
| `productName` | `string` | 商品标题（最长 200 字符） |
| `priceMinCny` / `priceMaxCny` | `number \| null` | 有效 SKU 中的最低 / 最高人民币采购单价 |
| `sourceCategory` | `object` | 1688 类目 ID 与类目名称（页面提供时返回） |
| `images` | `string[]` | 商品主图/轮播图 URL 数组（最多 20 张，去重高清图） |
| `detailImages` | `string[]` | 商品详情图文区提取的实拍/说明图 URL 数组（最多 30 张） |
| `weight_g` | `number` | 商品单件默认重量（单位：克 `g`） |
| `packageSize` | `string` | 页面原始包装尺寸文本（如 `"24x16x12cm"`） |
| `packageDimensions` | `object` | 归一化后的包装长宽高（统一换算为 `cm`：`length_cm`、`width_cm`、`height_cm`）；不是商品本体尺寸的默认依据 |
| `skuList` | `object[]` | SKU 变体数组（最多 500 个），含单价 `purchasePrice`、库存 `stock`、单 SKU 重量 `_weight_g`、单 SKU 尺寸 `_dimensions`、SKU 规格图 `_skuImage` |
| `description` | `string` | 商品参数表与纯文本描述汇总 |
| `rawEvidence` | `object` | 原始详情 HTML（`detailHtml`）与原始包装尺寸重量凭据，便于二次自定义解析 |

---

## 五、工程目录结构

```text
collector/
├── manifest.json                 # Manifest V3 扩展清单（最小化权限声明）
├── background.js                 # 后台 Service Worker（MAIN World 数据读取、详情接口获取、本地历史存储）
├── network-policy.js             # 网络请求安全白名单（仅允许 1688 官方详情描述端点）
├── contracts/
│   └── product-schema.js         # 商品与 SKU 字段清洗、CDN 图片校验、mm/cm 尺寸自动换算
├── content/
│   └── 1688-collector-bundle.js  # 1688 多模板解析核心引擎 + 页面右侧可拖拽本地导出悬浮窗
├── popup/
│   ├── popup.html                # 右上角工具栏弹窗界面
│   └── popup.js                  # 弹窗交互逻辑（开关控制、最近 20 条记录管理、批量合并导出）
├── icons/
│   ├── icon16.png                # 16x16 通用插件图标
│   ├── icon48.png                # 48x48 通用插件图标
│   └── icon128.png               # 128x128 通用插件图标
└── README.md                     # 插件说明文档
```

---

## 六、常见问题排查

- **Q：打开了 1688 页面，为什么没出现右侧悬浮窗？**
  1. 请确认当前网址是商品详情页 `https://detail.1688.com/offer/xxxx.html`（店铺首页或搜索列表页不会弹出）；
  2. 点击浏览器右上角插件图标，检查「在 1688 商品详情页显示采集悬浮面板」是否处于勾选状态；
  3. 如果是安装插件前就已经打开的旧标签页，按 `F5` 刷新一次页面即可生效。
- **Q：提示「检测到 1688 登录或滑块验证」怎么办？**
  1688 在未登录或高频访问时会弹出登录框或滑块验证码，只需在当前页面手动完成登录/滑块验证，再点「重新采集当前商品」即可。
- **Q：更新插件代码后采集提示需要刷新？**
  在 `chrome://extensions/` 点击插件卡片上的「重新加载」按钮后，把已打开的 1688 商品详情页按 `F5` 刷新一次即可。
