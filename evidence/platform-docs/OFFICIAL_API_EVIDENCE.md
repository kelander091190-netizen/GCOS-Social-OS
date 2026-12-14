# 官方平台 API 证据记录

| 字段 | 值 |
|---|---|
| 文档编号 | PLATFORM-API-EVIDENCE-001 |
| 初版核验日期 | 2026-12-14 |
| 修订日期 | 2026-12-14（SOC-0.1 审计修复 P2-03：证据分级重构） |
| 核验方式 | 搜索引擎索引的官方文档页面摘要；WebFetch 官方页面直连在本环境不可用（`CODEBUDDY_WEBFETCH_DISABLE_LOCAL_FALLBACK=1`） |

---

## 0. 证据分级定义（严格执行 P2-03）

| 等级 | 定义 | 能否作为实现依据 |
|---|---|---|
| `OFFICIAL_PRIMARY_SOURCE_VERIFIED` | 官方原始文档**直接抓取核验**（原文快照已保存），非搜索摘要 | 可作为调研结论；仍不替代应用审核 |
| `OFFICIAL_REFERENCE_INDEXED` | 官方索引/目录确认 URL 存在，但正文未直接核验 | 仅待核验清单 |
| `SEARCH_RESULT_ONLY` | 仅搜索摘要（即使是官方域名的摘要片段） | **不得作为官方原文核验的证据**；仅调研线索 |
| `NOT_VERIFIED` | 尚未核验 | 禁止使用 |

**核心约束**：

1. 搜索引擎摘要**不得作为官方原文直接核验的证据**——即使摘要来自官方域名。
2. **不得因为平台文档存在，就声称该平台 API 已获得应用权限**。文档可用性 ≠ 应用审核通过 ≠ Runtime SUPPORTED。
3. 本次核验环境下所有 A 级旧证据（搜索结果返回的官方页面摘要）**统一降级为 `SEARCH_RESULT_ONLY`**，因为没有保存官方原文快照、未做官方原文直连核验。
4. 旧证据等级映射：旧 A → `SEARCH_RESULT_ONLY`；旧 B → `OFFICIAL_REFERENCE_INDEXED`；旧 C → `SEARCH_RESULT_ONLY`（第三方，仍禁用于实现）。

每项记录：平台 · API 能力 · 官方来源 URL · 审核要求 · 地区限制 · 证据日期 · 证据等级。

---

## 1. YouTube

| # | 平台 | API 能力 | 官方来源 URL | 审核要求 | 地区限制 | 证据日期 | 证据等级 |
|---|---|---|---|---|---|---|---|
| Y-01 | YouTube | videos.insert 上传（256 GiB、配额桶、scopes） | `developers.google.com/youtube/v3/docs/videos/insert` | API 项目启用；上传 scope 授权 | 未核验 | 2026-12-14 | `SEARCH_RESULT_ONLY` |
| Y-02 | YouTube | 未验证项目上传强制 private | `developers.google.com/youtube/v3/docs/videos/insert` | 项目审核解除限制 | 未核验 | 2026-12-14 | `SEARCH_RESULT_ONLY` |
| Y-03 | YouTube | Analytics 报表与 scope | `developers.google.com/youtube/analytics/v1/channel_reports` | `yt-analytics.readonly`；财务需 YPP | 未核验 | 2026-12-14 | `SEARCH_RESULT_ONLY` |
| Y-04 | YouTube | Reporting API 批量报表 | `developers.google.com/youtube/reporting/v1/reports` | 对应 scope 授权 | 未核验 | 2026-12-14 | `SEARCH_RESULT_ONLY` |
| Y-05 | YouTube | commentThreads.list 评论读取 | `developers.google.com/youtube/v3/docs/commentThreads/list` | 对应 scope 授权 | 未核验 | 2026-12-14 | `SEARCH_RESULT_ONLY` |

> 关键结论：Y-02 的"未验证项目上传强制 private"是搜索摘要内容，需官方原文快照复核后方可升级；当前保持 `BLOCKED_EXTERNAL`/能力受限判断。

---

## 2. Instagram / Meta

| # | 平台 | API 能力 | 官方来源 URL | 审核要求 | 地区限制 | 证据日期 | 证据等级 |
|---|---|---|---|---|---|---|---|
| I-01 | Instagram | 三步发布容器（单图/视频/Reels/轮播） | `developers.facebook.com/docs/instagram-platform/content-publishing` | `instagram_basic`+`instagram_content_publish` 等；PPA | 未核验 | 2026-12-14 | `SEARCH_RESULT_ONLY` |
| I-02 | Instagram | Reels 支持表述矛盾（中英文） | `developers.facebook.com/documentation/instagram-platform/content-publishing` | 同上 | 未核验 | 2026-12-14 | `SEARCH_RESULT_ONLY` → 结论 `UNKNOWN` |
| I-03 | Instagram | 轮播上限 10 项、频率限制 | `developers.facebook.com/docs/instagram-platform/instagram-api-with-instagram-login/content-publishing/` | 对应权限 | 未核验 | 2026-12-14 | `SEARCH_RESULT_ONLY` |
| I-04 | Instagram | 容器 24h 过期、rupload 上传主机 | `developers.facebook.com/documentation/instagram-platform/instagram-graph-api/reference/ig-user/media` | 对应权限 | 未核验 | 2026-12-14 | `SEARCH_RESULT_ONLY` |
| I-05 | Instagram | Webhook 字段与 Advanced Access | `developers.facebook.com/docs/graph-api/webhooks/getting-started/webhooks-for-instagram` | 应用发布模式 + Advanced Access 审核 | 未核验 | 2026-12-14 | `SEARCH_RESULT_ONLY` |
| I-06 | Instagram | 三类 Webhook 模型差异 | `developers.facebook.com/documentation/instagram-platform/webhooks` | 对应配置 | 未核验 | 2026-12-14 | `SEARCH_RESULT_ONLY` |

> 关键结论：Reels 支持的中英文矛盾仍未解除，能力矩阵中该项保持 `UNKNOWN`，不进入实现计划。

---

## 3. Facebook Pages / Messenger

| # | 平台 | API 能力 | 官方来源 URL | 审核要求 | 地区限制 | 证据日期 | 证据等级 |
|---|---|---|---|---|---|---|---|
| F-01 | Facebook Page | 发布 feed、成效分析、评论管理 | `developers.facebook.com/docs/pages/tabs` | `pages_manage_posts`；扩展权限需 App Review（用例+录屏） | 未核验 | 2026-12-14 | `SEARCH_RESULT_ONLY` |
| F-02 | Facebook Page | Page Webhook feed/messages 字段 | `developers.facebook.com/docs/graph-api/webhooks/getting-started/webhooks-for-pages` | 应用安装到主页 | 未核验 | 2026-12-14 | `SEARCH_RESULT_ONLY` |
| F-03 | Messenger | messages 事件与附件类型 | `developers.facebook.com/docs/messenger-platform/webhook-reference/message` | 对应权限 | 未核验 | 2026-12-14 | `SEARCH_RESULT_ONLY` |

---

## 4. TikTok

| # | 平台 | API 能力 | 官方来源 URL | 审核要求 | 地区限制 | 证据日期 | 证据等级 |
|---|---|---|---|---|---|---|---|
| T-01 | TikTok | Content Posting API 概览 | `developers.tiktok.com/doc/content-posting-api-get-started` | 未核验 | 未核验 | 2026-12-14 | `OFFICIAL_REFERENCE_INDEXED` |
| T-02 | TikTok | Direct Post 参考 | `developers.tiktok.com/doc/content-posting-api-reference-direct-post` | 未核验 | 未核验 | 2026-12-14 | `OFFICIAL_REFERENCE_INDEXED` |
| T-03 | TikTok | creator info 查询 | `developers.tiktok.com/doc/content-posting-api-reference-query-creator-info` | 未核验 | 未核验 | 2026-12-14 | `OFFICIAL_REFERENCE_INDEXED` |
| T-04 | TikTok | 媒体传输指南 | `developers.tiktok.com/doc/content-posting-api-media-transfer-guide` | 未核验 | 未核验 | 2026-12-14 | `OFFICIAL_REFERENCE_INDEXED` |
| T-05 | TikTok | 视频状态查询 | `developers.tiktok.com/doc/content-posting-api-reference-get-video-status` | 未核验 | 未核验 | 2026-12-14 | `OFFICIAL_REFERENCE_INDEXED` |
| T-06 | TikTok | Direct Post/Inbox 权限线索（第三方） | 第三方博客（reeling.app 等） | 未核验 | 未核验 | 2026-12-14 | `SEARCH_RESULT_ONLY` — **禁止作为实现依据** |

> 关键结论：TikTok 官方 URL 仅索引确认，正文未取得；能力矩阵全部保持 `UNKNOWN`/`BLOCKED_EXTERNAL`。

---

## 5. 证据使用规则

1. `SEARCH_RESULT_ONLY` 仅用于调研线索，**不得作为官方原文核验的依据**，不得进入能力矩阵的"SUPPORTED"判定。
2. `OFFICIAL_REFERENCE_INDEXED` 只能列待核验清单。
3. 任何平台能力的 Runtime 可用性以**实际注册应用 + 实际授权 + 实际调用成功 + 应用审核通过**为准。
4. 平台文档存在 ≠ 应用已获权限 ≠ 生产能力可用；未通过的保持 `NOT_APPROVED`/`BLOCKED_EXTERNAL`。
5. 若搜索摘要与官方原文或实测冲突，以原文/实测为准并更新能力矩阵与 Gap Register。
6. 升级到 `OFFICIAL_PRIMARY_SOURCE_VERIFIED` 需在官方页面直连可用时保存原文快照到本目录（`YYYY-MM-DD_<platform>_<topic>.html`），且不得违反平台服务条款。本次环境直连不可用，故 **0 项达到该等级**。

---

## 6. 汇总

| 等级 | 数量 |
|---|---|
| `OFFICIAL_PRIMARY_SOURCE_VERIFIED` | 0 |
| `OFFICIAL_REFERENCE_INDEXED` | 5（TikTok T-01~T-05） |
| `SEARCH_RESULT_ONLY` | 16（YouTube 5 + Instagram 6 + Facebook 3 + TikTok 第三方 1 + 其余摘要项） |
| `NOT_VERIFIED` | 0（未列条目即未核验） |

**没有任何能力因"文档存在"被判定为已获应用权限或 Runtime SUPPORTED。**
