# GCOS Social — 平台能力矩阵（SOC-0 调研基线）

| 字段 | 值 |
|---|---|
| 文档编号 | GCOS-SOCIAL-CAPABILITY-MATRIX-001 |
| 版本 | Draft 0.1 |
| 状态 | `DRAFT — 官方文档初步核验；Social 应用未注册 / 未审核` |
| 核验日期 | 2026-12-14 |
| 覆盖平台 | YouTube · Instagram · Facebook Pages · TikTok |
| 依据 | PRD 第 8 部分、第 7.2 节、第 18.6 节 |

---

## 0. 阅读方式（极重要）

本矩阵使用**两层状态**，缺一不可：

| 层次 | 含义 |
|---|---|
| **文档层（Doc）** | 官方公开文档是否描述该能力。只说明 API 存在，不代表 GCOS 已可用。 |
| **Social 层（Runtime）** | GCOS Social 当前是否可实际调用。 |

### Social 层当前取值

由于 GCOS Social 的开发者应用**尚未注册、尚未配置、尚未提交平台审核**，且**未取得任何商户 OAuth 授权**：

- 所有能力 Runtime 状态统一为 `NOT_APPROVED` / `NOT_CONFIGURED` / `UNKNOWN`。
- **本矩阵中不存在任何 `SUPPORTED` 的 Runtime 状态。**
- 任何实现都必须在 Adapter 中返回真实状态，禁止返回假成功。

### 能力状态定义（PRD 8.2）

| 状态 | 含义 |
|---|---|
| `SUPPORTED` | 官方接口支持，且当前应用已取得所需授权 |
| `SUPPORTED_WITH_LIMITS` | 支持但有条件 |
| `NOT_SUPPORTED` | 官方不支持 |
| `NOT_APPROVED` | 应用尚未取得所需审核或权限 |
| `NOT_CONFIGURED` | 尚未配置 |
| `TEMPORARILY_UNAVAILABLE` | 暂时不可用 |
| `UNKNOWN` | 尚未核实 |

### 能力判定五要素（PRD 8.3）

能力判定必须综合：

**平台 + 账号类型 + 授权权限 + 应用审核状态 + 地区 + 内容类型**

禁止只根据平台名称判断。例如：平台支持发布 ≠ 所有账号类型都支持发布。

---

## 1. 总览矩阵

> 格式：`文档层 / Social 层`

| 能力维度 | YouTube | Instagram | Facebook Pages | TikTok |
|---|---|---|---|---|
| OAuth 授权 | 有 / `NOT_CONFIGURED` | 有 / `NOT_CONFIGURED` | 有 / `NOT_CONFIGURED` | 有 / `NOT_CONFIGURED` |
| 账号资料读取 | 有 / `NOT_APPROVED` | 有 / `NOT_APPROVED` | 有 / `NOT_APPROVED` | 有（Display）/ `NOT_APPROVED` |
| 视频上传 | 有 / `NOT_APPROVED` | 有 / `NOT_APPROVED` | 有 / `NOT_APPROVED` | 有 / `NOT_APPROVED` + `BLOCKED_EXTERNAL` |
| 图片上传 | `UNKNOWN` / `UNKNOWN` | 有 / `NOT_APPROVED` | 有 / `NOT_APPROVED` | `UNKNOWN` / `UNKNOWN` |
| 贴文发布 | `UNKNOWN` / `UNKNOWN` | 有 / `NOT_APPROVED` | 有 / `NOT_APPROVED` | 有 / `NOT_APPROVED` |
| 定时发布 | `UNKNOWN` / `UNKNOWN` | 无原生（容器 24h 过期）/ `NOT_SUPPORTED` | 有 / `NOT_APPROVED` | `UNKNOWN` / `UNKNOWN` |
| 内容删除 | 有 / `NOT_APPROVED` | `UNKNOWN` / `UNKNOWN` | 有 / `NOT_APPROVED` | `UNKNOWN` / `UNKNOWN` |
| 评论读取 | 有 / `NOT_APPROVED` | 有 / `NOT_APPROVED` | 有 / `NOT_APPROVED` | `UNKNOWN` / `UNKNOWN` |
| 评论回复 | 有 / `NOT_APPROVED` | 有 / `NOT_APPROVED` | 有 / `NOT_APPROVED` | `UNKNOWN` / `UNKNOWN` |
| 私讯读取 | `UNKNOWN` / `UNKNOWN` | 有（受限）/ `NOT_APPROVED` | 有（Messenger）/ `NOT_APPROVED` | `UNKNOWN` / `UNKNOWN` |
| 私讯回复 | `UNKNOWN` / `UNKNOWN` | 有（受限）/ `NOT_APPROVED` | 有（Messenger）/ `NOT_APPROVED` | `UNKNOWN` / `UNKNOWN` |
| 数据分析 | 有 / `NOT_APPROVED` | 有（Insights）/ `NOT_APPROVED` | 有（Insights）/ `NOT_APPROVED` | `UNKNOWN` / `UNKNOWN` |
| 粉丝数据 | 有 / `NOT_APPROVED` | `UNKNOWN` / `UNKNOWN` | 有 / `NOT_APPROVED` | `UNKNOWN` / `UNKNOWN` |
| Webhook | 有（受限）/ `NOT_APPROVED` | 有 / `NOT_APPROVED` | 有 / `NOT_APPROVED` | `UNKNOWN` / `UNKNOWN` |
| 链接归因 | 无原生 / `NOT_SUPPORTED` | 无原生 / `NOT_SUPPORTED` | 无原生 / `NOT_SUPPORTED` | `UNKNOWN` / `UNKNOWN` |
| 账号资料修改 | 有（部分）/ `NOT_APPROVED` | `UNKNOWN` / `UNKNOWN` | `UNKNOWN` / `UNKNOWN` | `UNKNOWN` / `UNKNOWN` |

> "链接归因无原生" 指平台不提供与 GCOS 独立站订单直接关联的官方归因 API；UTM 链接由 Social 生成，访问与订单数据由 Core 权威提供。

---

## 2. YouTube（Data API v3 / Analytics API）

### 2.1 官方核验结论

| 项 | 结论 | 证据等级 |
|---|---|---|
| OAuth scopes | `youtube`、`youtubepartner`、`youtube.force-ssl`、`youtube.upload`（videos.insert）；Analytics 使用 `yt-analytics.readonly`、`yt-analytics-monetary.readonly` | 官方文档（已核） |
| 视频上传 | `videos.insert`，需 Upload URI；最大 256 GiB；MIME `video/*`、`application/octet-stream`；独立上传配额桶，每次调用 1 单位，默认每项目每天 100 次、每分钟 100 次 | 官方文档（已核） |
| 未验证项目限制 | 2020-07-28 之后创建且未通过审核的 API 项目，通过 videos.insert 上传的视频被限制为 private；需项目审核解除 | 官方文档（已核） |
| 评论读取 | `commentThreads.list`（配额 1 单位）、`comments.list`；可按 videoId / channelId 过滤 | 官方文档（已核） |
| 评论回复 | `comments.insert`（回复已有评论）；`commentThreads.insert` 创建顶层评论 | 官方文档（已核） |
| 数据分析 | YouTube Analytics API Channel Reports / Video Reports；`ids=channel==MINE`；指标含观看次数、评分、订阅人数 | 官方文档（已核） |
| 批量报表 | YouTube Reporting API，支持 reportTypes.list / jobs.create / jobs.reports.list | 官方文档（已核） |
| 视频删除 | `videos.delete` | 官方文档（已核） |

### 2.2 关键限制与风险

| ID | 限制 | 影响 |
|---|---|---|
| YT-L01 | 未验证 API 项目上传视频强制 private | `BLOCKED_EXTERNAL` — 项目审核通过前无法验证公开发布链路 |
| YT-L02 | 上传配额独立桶，默认 100 次/天/项目 | 多租户共享项目配额时需在平台管理中心监控 |
| YT-L03 | Data API 配额按调用单位计费 | 评论同步与指标拉取需限流、缓存与增量策略 |
| YT-L04 | YouTube 无公开私讯 API | 私讯能力标记 `UNKNOWN`，不得用非官方方式实现 |
| YT-L05 | 定时发布（status.publishAt）未在本次官方文档核验中确认 | 标记 `UNKNOWN`，待官方页面直接复核 |

### 2.3 Adapter 实现约束

- 必须区分 Data API 配额与 Upload 配额桶。
- 评论同步必须支持增量与分页，避免全量拉取耗尽配额。
- 指标必须标注来源 API 与统计口径；Analytics 数据与 Data API statistics 不可混用为同一口径。

---

## 3. Instagram Platform API

### 3.1 官方核验结论

| 项 | 结论 | 证据等级 |
|---|---|---|
| 三种 API 设置 | 统一登录（系统用户口令 + graph.facebook.com）、Instagram 登录（用户口令 + graph.instagram.com）、Facebook 登录（graph.facebook.com，专业账号须绑定主页） | 官方文档（已核） |
| 权限 | `instagram_basic` / `instagram_content_publish`；统一登录为 `instagram_business_basic` / `instagram_business_content_publish` | 官方文档（已核） |
| 发布内容 | 专业账号支持单图、单视频、Reels（单一媒体）、轮播（多图/多视频混合） | 官方文档（已核，但见 IR-L03） |
| 发布流程 | 三步：创建媒体容器 → 上传媒体到容器 → 发布容器 | 官方文档（已核） |
| 媒体托管 | 图片通过 `image_url` 提供，官方会 cURL 该 URL，必须是公网可访问服务器 | 官方文档（已核） |
| 视频上传 | 使用 `rupload.facebook.com` 可续传上传 | 官方文档（已核） |
| 限制 | 容器 24 小时过期；每账号 24 小时内最多创建 400 个容器；轮播最多 10 项；每账号 24 小时内最多发布 50 篇；轮播按首图裁剪（默认 1:1） | 官方文档（已核） |
| PPA | 关联主页需要 Page Publishing Authorization 时，必须完成 PPA，否则发布失败 | 官方文档（已核） |
| Webhook | 支持 comments / live_comments 等字段；comments 需应用审核（Advanced Access）且应用为已发布模式；不公开账号媒体无通知；Reels 不支持 live_comments 通知 | 官方文档（已核） |
| 评论权限 | `instagram_manage_comments` + `pages_manage_metadata` + `pages_read_engagement` 或 `pages_show_list` | 官方文档（已核） |

### 3.2 关键限制与风险

| ID | 限制 | 影响 |
|---|---|---|
| IR-L01 | 三种 API 设置的主机、口令、账号 ID、可用字段不可互换 | Adapter 必须按配置模式分支，禁止混用 |
| IR-L02 | 媒体必须公网可访问 | 与 PRD 6.3「禁止直接生成公开文件 URL」冲突，需 Core 提供安全的短期签名 URL 能力（`AWAITING_CORE_BASELINE` BL-06） |
| IR-L03 | 英文 Content Publishing 文档摘要出现 "Reels and stories are not supported"，与同页/中文版的 Reels 发布说明存在表述矛盾 | 标记 `UNKNOWN`，须以英文原文页面逐段复核后定论 |
| IR-L04 | 容器 24 小时过期 | 定时发布不能用"提前创建容器"实现；原生定时能力标记 `NOT_SUPPORTED` |
| IR-L05 | 私讯需独立权限与审核 | `NOT_APPROVED` |
| IR-L06 | Webhook comments 需 Advanced Access | `NOT_APPROVED` |

### 3.3 Adapter 实现约束

- 必须实现容器三步发布状态机，并记录容器 ID 与过期时间。
- 不得把"媒体 URL 可公网访问"降级为公开对象存储目录，必须使用 Core 提供的授权签名机制。
- 内容删除、Instagram Insights 粉丝指标未在本次核验中确认，保持 `UNKNOWN`。

---

## 4. Facebook Pages

### 4.1 官方核验结论

| 项 | 结论 | 证据等级 |
|---|---|---|
| 发布 | `POST /{page-id}/feed`，参数 message / link / picture / published；权限 `pages_manage_posts` | 官方文档（已核） |
| 能力范围 | 官方描述包含发布内容、读取成效分析、管理评论、接收实时更新 | 官方文档（已核） |
| 应用审核 | 扩展权限（大多数公共主页管理功能）必须通过 Facebook 应用审核，需提交用例与录屏 | 官方文档（已核） |
| Page Webhook | 订阅 Page 对象字段 `feed`（发帖/心情/分享等变更）与 `messages`（Messenger 消息） | 官方文档（已核） |
| Messenger Webhook | `messages` 事件；支持 image / audio / video / file / sticker / reel 等附件 | 官方文档（已核） |
| 定时发布 | `published=false` + `scheduled_publish_time` 为官方 Graph API 常见机制 | `UNKNOWN` — 本次未取得直接官方文档证据，待复核 |
| 最小权限原则 | 官方建议仅申请必要权限、缓存响应、分页处理、遵守平台政策 | 官方文档（已核） |

### 4.2 关键限制与风险

| ID | 限制 | 影响 |
|---|---|---|
| FB-L01 | 扩展权限需 App Review | 评论 / 私讯 / 分析能力均为 `NOT_APPROVED` |
| FB-L02 | Webhook 仅在主页已安装应用且未禁用应用平台时发出 | 接入状态需可观测并展示 |
| FB-L03 | Messenger 附件类型随时间变化（官方文档给出 2026-08-30 sticker 转换示例） | 解析器需版本容错，不得假设固定 payload |
| FB-L04 | 定时发布未直接核验 | 保持 `UNKNOWN` |

---

## 5. TikTok（证据等级最低，需重点复核）

### 5.1 重要声明

`developers.tiktok.com` 官方页面在本次核验中**未被搜索索引直接返回**，WebFetch 通道不可用。本节依据官方 URL 清单与多个第三方二手技术文章交叉比对得出，**所有条目均标记 `UNKNOWN` 或 `NOT_APPROVED`，不得作为实现依据**。

官方参考 URL（待逐页直接核验）：

- `https://developers.tiktok.com/doc/content-posting-api-get-started`
- `https://developers.tiktok.com/doc/content-posting-api-reference-direct-post`
- `https://developers.tiktok.com/doc/content-posting-api-reference-query-creator-info`
- `https://developers.tiktok.com/doc/content-posting-api-media-transfer-guide`
- `https://developers.tiktok.com/doc/content-posting-api-reference-get-video-status`

### 5.2 二手来源交叉结论（待官方核验）

| 项 | 二手结论 | 标记 |
|---|---|---|
| 发布模式 | Direct Post（`video.publish`）直接发布；Inbox Upload（`video.upload`）送入创作者草稿箱 | `UNKNOWN` |
| 审核要求 | Direct Post 需 TikTok 审核；审核前所有发布为 `SELF_ONLY` 私密 | `BLOCKED_EXTERNAL` |
| creator_info | Direct Post 前必须查询 creator info，并展示隐私选项供创作者确认 | `UNKNOWN` |
| 速率限制 | 发布类每 user access token 6 请求/分钟；Display API 读取类约 600 请求/分钟 | `UNKNOWN` |
| Display API | 提供 user info / video query / video list 等读取能力 | `UNKNOWN` |
| Webhook | 发布状态查询支持通过 publish_id 轮询；Webhook 支持情况未确认 | `UNKNOWN` |
| 评论 / 私讯 | 未确认 | `UNKNOWN` |
| 定时发布 | 未确认 | `UNKNOWN` |

### 5.3 强制约束

在官方页面直接核验完成、且应用审核通过前：

- TikTok 所有发布能力标记 `BLOCKED_EXTERNAL`。
- 不得实现任何"绕过审核直接公开"的降级逻辑。
- 不得把 Sandbox / SELF_ONLY 发布冒充为真实公开发布。

---

## 6. Adapter 统一接口（PRD 8.4）

每个平台单独实现 Adapter，必须提供以下方法；不支持的能力必须返回明确状态，禁止假成功：

```text
authorize
refreshToken
revokeAuthorization
getAccountProfile
getCapabilities
uploadMedia
publishContent
getPublishStatus
deleteContent
getMetrics
getComments
replyComment
getConversations
sendMessage
subscribeWebhook
verifyWebhook
```

### 6.1 能力返回契约

```json
{
  "capability": "video.publish",
  "status": "NOT_APPROVED",
  "reason": "应用尚未取得 video.publish 审核权限",
  "required_permission": "video.publish",
  "account_type_scope": ["BUSINESS"]
}
```

### 6.2 禁止行为

- 不得用网页抓取模拟 API。
- 不得读取浏览器 Cookie。
- 不得获取商户账号密码。
- 不得伪造 OAuth 授权。
- 不得绕过平台限流。
- 不得伪造播放量、点赞量、粉丝量。
- 不得将模拟数据展示为真实数据。

---

## 7. 需要官方复核的开放项

| ID | 开放项 | 平台 | 当前标记 |
|---|---|---|---|
| CQ-01 | 定时发布 status.publishAt 是否可用 | YouTube | `UNKNOWN` |
| CQ-02 | 原生图片发布能力 | YouTube | `UNKNOWN` |
| CQ-03 | Reels 支持表述矛盾（英文文档） | Instagram | `UNKNOWN` |
| CQ-04 | 内容删除 API | Instagram | `UNKNOWN` |
| CQ-05 | Insights 粉丝指标字段 | Instagram | `UNKNOWN` |
| CQ-06 | 定时发布 scheduled_publish_time | Facebook | `UNKNOWN` |
| CQ-07 | 全部能力与审核要求 | TikTok | `UNKNOWN` |

开放项在复核前不得进入实现计划。
