# 08 — 平台能力矩阵（WP-E）

| 字段 | 值 |
|---|---|
| 文档编号 | SOC-0.1-CAP-001 |
| 阶段 | SOC-0.1 |
| 核验日期 | 2026-12-14 |
| 状态 | PROPOSED — 官方文档层核验；应用权限/审核状态 UNKNOWN |
| 证据来源 | `evidence/platform-docs/OFFICIAL_API_EVIDENCE.md`（四级分级，见下） |
| 修订 | 2026-12-14 SOC-0.1 审计修复 P2-03：旧 A/B/C 分级改为四级 |

> **证据分级（四级制，权威）**：统一使用 `OFFICIAL_PRIMARY_SOURCE_VERIFIED` / `OFFICIAL_REFERENCE_INDEXED` / `SEARCH_RESULT_ONLY` / `NOT_VERIFIED`。搜索引擎摘要（含官方域名摘要）统一为 `SEARCH_RESULT_ONLY`，**不得作为官方原文核验证据**。本环境官方页面直连不可用，当前 `OFFICIAL_PRIMARY_SOURCE_VERIFIED` 为 0 项。旧 A/B/C 分级已全部退役，正文不再使用；历史映射（仅供阅读理解旧审计报告）：旧 A→`SEARCH_RESULT_ONLY`，旧 B→`OFFICIAL_REFERENCE_INDEXED`，旧 C→`SEARCH_RESULT_ONLY`（禁用于实现）。所有平台 Runtime 状态保守标记，文档存在 ≠ 应用已获权限，应用获批 ≠ 具体权限获批。

---

## 0. 状态定义（Master Architecture 5.3）

| 状态 | 含义 |
|---|---|
| `SUPPORTED` | 官方接口和权限**已经核实**（本次无应用审核，故无此状态） |
| `LIMITED` | 只支持部分操作 |
| `MANUAL_REQUIRED` | 必须由用户在平台原生 App 完成 |
| `UNAVAILABLE` | 官方不开放或当前无法合法使用 |
| `UNKNOWN` | 尚未核实 |

> 本矩阵区分两列：**官方 API 存在性**（文档层）与 **Social 当前可用性**（Runtime）。
> 由于 Social 应用未注册/未审核、无真实授权，**Runtime 无任何 `SUPPORTED`**。
> 平台 API 的限制是产品边界，不是绕过理由。

---

## 1. 能力维度（Master Architecture 5.2）

OAuth · 发布 · 定时发布 · 发布回查 · 评论读取 · 评论回复 · 私信 · 分析 · 受众 · Webhook · 广告 · 限流。

---

## 2. YouTube（Data API v3 / Analytics API）

证据等级：`SEARCH_RESULT_ONLY`（官方文档搜索摘要；未做原文直连核验，不作官方原文核验证据）。

| 能力 | 官方 API 存在性 | Social Runtime | 依据 / 限制 |
|---|---|---|---|
| OAuth | 存在 | `LIMITED`（未配置） | scopes: youtube / youtubepartner / youtube.force-ssl / youtube.upload；Analytics: yt-analytics.readonly |
| 账号资料读取 | 存在（channels.list） | `LIMITED` | 需授权 |
| 视频上传 | 存在（videos.insert，≤256GiB，video/*） | `LIMITED` | 独立上传配额桶，默认每项目每天 100 次；**未验证 API 项目上传视频强制 private，需项目审核解除**（BLOCKED_EXTERNAL） |
| 贴文发布 | 未见直接等价物 | `UNKNOWN` | 待官方复核 |
| 定时发布 | 未核实 | `UNKNOWN` | 待官方复核 status.publishAt |
| 发布回查 | 存在（videos.list 状态） | `LIMITED` | 可查处理状态 |
| 内容删除 | 存在（videos.delete） | `LIMITED` | 需 youtube/force-ssl |
| 评论读取 | 存在（commentThreads.list / comments.list，配额 1） | `LIMITED` | 需授权 |
| 评论回复 | 存在（comments.insert / commentThreads.insert） | `LIMITED` | 需授权 |
| 私信 | 未见公开 API | `UNAVAILABLE` | 禁止非官方方式 |
| 分析 | 存在（YouTube Analytics API） | `LIMITED` | views/likes 等；财务指标需 YPP + monetary scope |
| 受众 | 部分 | `UNKNOWN` | 待官方复核 |
| Webhook | 存在（PubSubHubbub 推送，受限） | `LIMITED` | 非标准 Webhook，需订阅 |
| 广告 | Google Ads 独立 API | `UNKNOWN` | SOC-11 待平台审核 |
| 限流 | Data API 配额单位；上传独立桶 | 已记录 | 需限流与缓存 |

---

## 3. Instagram（Platform API / Graph API）

证据等级：`SEARCH_RESULT_ONLY`（官方文档搜索摘要，未直连核验）。存在三种 API 设置（统一登录 / Instagram 登录 / Facebook 登录），主机、口令、账号 ID、可用字段**不可互换**。

| 能力 | 官方 API 存在性 | Social Runtime | 依据 / 限制 |
|---|---|---|---|
| OAuth | 存在（三种登录模式） | `LIMITED`（未配置） | instagram_basic + instagram_content_publish 等；需专业账号 |
| 账号资料读取 | 存在 | `LIMITED` | 需授权 |
| 图片上传 | 存在（image_url，媒体须公网可访问） | `LIMITED` | **与私有对象存储冲突，需 Core 提供安全短期签名 URL（Gap）** |
| 视频上传 | 存在（rupload.facebook.com 可续传） | `LIMITED` | 容器 24h 过期 |
| 发布（单图/轮播/Reels） | 存在（三步：容器→上传→发布） | `LIMITED` | 轮播≤10；24h≤50 篇；24h≤400 容器；**PPA 未完成则失败** |
| 定时发布 | 无原生（容器 24h 过期） | `UNAVAILABLE` | 不能提前建容器实现排期 |
| 发布回查 | 存在（容器/发布状态） | `LIMITED` | 可查 |
| 内容删除 | 未核实 | `UNKNOWN` | 待官方复核 |
| 评论读取 | 存在 | `LIMITED` | instagram_manage_comments + pages_* 权限 |
| 评论回复 | 存在 | `LIMITED` | 需权限 |
| 私信 | 受限存在 | `NOT_APPROVED`→`LIMITED` | 需 Advanced Access 与应用审核，未获批前不可用 |
| 分析 | 存在（Insights） | `LIMITED` | 需授权 |
| 受众 | 未核实 | `UNKNOWN` | 待复核 |
| Webhook | 存在（comments/live_comments/messages） | `NOT_APPROVED` | comments 需 Advanced Access + 应用已发布；非公开账号无通知；Reels 不支持 live_comments |
| 广告 | Meta Ads API | `UNKNOWN` | SOC-11 待审核 |
| 限流 | 容器/发布数量限制 | 已记录 | 见上 |

**注意**：Instagram 发布文档中英文对 Reels 支持表述存在矛盾（见证据 I-01/I-02），标记 `UNKNOWN`，以官方英文原文逐段复核 + 实测为准。

---

## 4. Facebook Pages

证据等级：`SEARCH_RESULT_ONLY`（官方文档搜索摘要，未直连核验，不作官方原文核验证据）。

| 能力 | 官方 API 存在性 | Social Runtime | 依据 / 限制 |
|---|---|---|---|
| OAuth | 存在（Facebook Login + Page Token） | `LIMITED`（未配置） | pages_manage_posts 等 |
| 账号资料读取 | 存在 | `LIMITED` | 需 Page 安装应用 |
| 图片/视频上传 | 存在 | `LIMITED` | /{page-id}/photos, /videos |
| 贴文发布 | 存在（POST /{page-id}/feed） | `LIMITED` | pages_manage_posts |
| 定时发布 | 存在（published=false + scheduled_publish_time，未直接核验） | `UNKNOWN` | 待官方复核 |
| 发布回查 | 存在（post 查询） | `LIMITED` | 可查 |
| 内容删除 | 存在（DELETE post） | `LIMITED` | 需权限 |
| 评论读取/回复 | 存在 | `NOT_APPROVED` | 扩展权限需 App Review |
| 私信 | Messenger API 存在 | `NOT_APPROVED` | 需 App Review；Webhook messages 字段 |
| 分析 | Page Insights 存在 | `LIMITED` | 需权限 |
| Webhook | 存在（feed / messages） | `LIMITED` | 需安装应用到 Page |
| 广告 | Meta Ads API | `UNKNOWN` | SOC-11 待审核 |
| 限流 | Graph API 限流 | 已记录 | 需缓存与分页 |

---

## 5. TikTok（Content Posting API v2 / Display API）

证据等级：`SEARCH_RESULT_ONLY` / `NOT_VERIFIED`（官方 URL 已知但未直连核验，二手交叉线索）。**所有 Runtime 状态保守标记。**

| 能力 | 官方 API 存在性 | Social Runtime | 依据 / 限制 |
|---|---|---|---|
| OAuth | 存在（Developer Portal） | `LIMITED`（未配置） | 需注册应用 |
| 视频发布 | 存在（Direct Post: video.publish / Inbox: video.upload） | `BLOCKED_EXTERNAL` | **审核前 Direct Post 仅 SELF_ONLY 私密**；需 creator_info 查询（二手线索，待官方核验） |
| 定时发布 | 未核实 | `UNKNOWN` | 待官方复核 |
| 发布回查 | 存在（get post status，二手） | `UNKNOWN` | 待官方核验 |
| 评论/私信 | 未核实 | `UNKNOWN` | 待官方核验；禁止非官方读取 |
| 分析 | Display API 存在（user/video info，二手） | `UNKNOWN` | 待官方核验 |
| Webhook | 未核实 | `UNKNOWN` | 待官方核验 |
| 广告 | TikTok Ads API | `UNKNOWN` | SOC-11 待审核 |
| 限流 | 发布约 6 req/min/token；Display 约 600 req/min（二手） | `UNKNOWN` | 待官方核验 |

> TikTok 官方页面在本次核验中未被搜索索引直接返回，WebFetch 直连通道不可用。所有条目标记 `UNKNOWN`，不得进入实现计划，直到官方页面逐页直接核验并归档。

---

## 6. 平台 Adapter 统一接口（目标契约）

`authorize()` · `refreshCredential()` · `revoke()` · `getCapabilities()` · `publish()` · `getPublishStatus()` · `fetchAnalytics()` · `fetchEngagement()` · `handleWebhook()` · `validateContent()`

> 以上为目标契约，**不代表当前已存在可调用的真实接口**。

能力返回示例：

```json
{
  "capability": "video.publish",
  "status": "LIMITED",
  "required_permission": "video.publish",
  "reason": "应用未获 Direct Post 审核，仅 SELF_ONLY",
  "verified_at": null
}
```

---

## 7. 能力判定公式

能力判定必须综合：**平台 + 账号类型 + 授权范围 + 应用审核状态 + 地区 + 内容类型**。

不能把某平台能力推定到其他平台；不能因 API 文档开放就假定应用已获权限。

---

## 8. 复核清单（进入 Gap Register 16）

| ID | 开放项 | 平台 | 状态 |
|---|---|---|---|
| CAP-01 | TikTok 全部能力与审核要求官方直接核验 | TikTok | UNKNOWN |
| CAP-02 | Instagram Reels 支持表述矛盾 | Instagram | UNKNOWN |
| CAP-03 | YouTube 定时发布 status.publishAt | YouTube | UNKNOWN |
| CAP-04 | Facebook scheduled_publish_time 官方直接核验 | Facebook | UNKNOWN |
| CAP-05 | 平台私信/评论 API 实际权限 | 全部 | NOT_APPROVED |
| CAP-06 | 应用注册与审核（Runtime SUPPORTED 前置） | 全部 | BLOCKED_EXTERNAL |

---

## 9. 验收标准

- 每项能力有官方文档来源、核验时间与适用权限范围。
- Runtime 无未经验证的 `SUPPORTED`。
- 不支持能力返回明确状态，不伪装。
- 平台限制有对应合法替代流程（MANUAL_REQUIRED）。
- 关键开放项进入 16 Gap Register。
