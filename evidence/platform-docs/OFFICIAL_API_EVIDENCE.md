# 官方平台 API 证据记录（SOC-0）

> 核验日期：2026-12-14  
> 核验方式：搜索引擎索引的官方文档页面摘要；WebFetch 直连通道在本环境不可用（`CODEBUDDY_WEBFETCH_DISABLE_LOCAL_FALLBACK=1`）。  
> 证据等级说明：  
> - **A — 官方文档摘要已核**：搜索结果直接返回官方域名页面内容摘要。  
> - **B — 官方 URL 已知，内容未直接核**：仅有官方 URL 清单或第三方引用。  
> - **C — 二手来源**：非官方文档，仅作线索，禁止作为实现依据。

---

## 1. YouTube

| # | 来源 URL | 等级 | 关键摘录 / 结论 |
|---|---|---|---|
| Y-01 | `https://developers.google.com/youtube/v3/docs/videos/insert` | A | 上传视频需 Upload URI；最大 256 GiB；MIME `video/*`、`application/octet-stream`；独立上传配额桶，每调用 1 单位，默认每项目每天 100 次、每分钟 100 次；scopes: `youtube` / `youtubepartner` / `youtube.force-ssl` / `youtube.upload` |
| Y-02 | `https://developers.google.com/youtube/v3/docs/videos/insert?hl=vi` | A | 2020-07-28 后创建且未验证的 API 项目上传的视频被限制为 private，需项目审核解除 |
| Y-03 | `https://developers.google.com/youtube/analytics/v1/channel_reports` | A | Analytics 需 `yt-analytics.readonly`；`ids=channel==MINE`；指标含观看次数、评分、订阅人数；财务指标需 `yt-analytics-monetary.readonly` 且频道需加入 YPP |
| Y-04 | `https://developers.google.com/youtube/reporting/v1/reports` | A | Reporting API 支持批量报表：reportTypes.list / jobs.create / jobs.reports.list |
| Y-05 | `https://developers.google.com/youtube/v3/docs/commentThreads/list` | A | 评论串读取，配额 1 单位；可按 videoId / allThreadsRelatedToChannelId 过滤；moderationStatus 需授权 |

---

## 2. Instagram / Meta

| # | 来源 URL | 等级 | 关键摘录 / 结论 |
|---|---|---|---|
| I-01 | `https://developers.facebook.com/docs/instagram-platform/content-publishing` | A | 三步发布：创建容器 → 上传媒体 → 发布容器；支持单图、视频、Reels、轮播；需 `instagram_basic` + `instagram_content_publish` 或 `instagram_business_basic` + `instagram_business_content_publish`；媒体需公网可访问；PPA 未完成则发布失败 |
| I-02 | `https://developers.facebook.com/documentation/instagram-platform/content-publishing` | A | 英文摘要出现 "Reels and stories are not supported"，与 I-01 中文版及同页其他章节存在表述矛盾 → 标记 `UNKNOWN` |
| I-03 | `https://developers.facebook.com/docs/instagram-platform/instagram-api-with-instagram-login/content-publishing/` | A | 轮播最多 10 项；24 小时最多 50 篇；轮播图片按首图裁剪（默认 1:1） |
| I-04 | `https://developers.facebook.com/documentation/instagram-platform/instagram-graph-api/reference/ig-user/media` | A | 容器 24 小时过期；24 小时最多 400 个容器；视频上传主机 `rupload.facebook.com`；Reels 不可出现在轮播中 |
| I-05 | `https://developers.facebook.com/docs/graph-api/webhooks/getting-started/webhooks-for-instagram` | A | Webhook 需应用已配置且订阅字段；消费者应用须为已发布模式；comments / live_comments 需 Advanced Access 审核；不公开账号媒体无通知；Reels 不支持 live_comments |
| I-06 | `https://developers.facebook.com/documentation/instagram-platform/webhooks` | A | 三种 API 设置的 Webhook 模型不同：主机、口令、账户 ID、可用字段不可互换 |

---

## 3. Facebook Pages / Messenger

| # | 来源 URL | 等级 | 关键摘录 / 结论 |
|---|---|---|---|
| F-01 | `https://developers.facebook.com/docs/pages/tabs` | A | Pages API 支持发布内容、读取成效分析、管理评论、接收实时更新；`POST /{page-id}/feed` 需 `pages_manage_posts`；扩展权限必须经 App Review（提交用例与录屏） |
| F-02 | `https://developers.facebook.com/docs/graph-api/webhooks/getting-started/webhooks-for-pages` | A | Page Webhook 字段 `feed`（发帖/心情/分享等）与 `messages`（Messenger 消息）；需将应用安装到主页 |
| F-03 | `https://developers.facebook.com/docs/messenger-platform/webhook-reference/message` | A | messages 事件；附件类型含 image / audio / video / file / sticker / reel / ig_reel / post 等；文档标注 2026-08-30 起 sticker 附件类型转换 |

---

## 4. TikTok

| # | 来源 URL | 等级 | 关键摘录 / 结论 |
|---|---|---|---|
| T-01 | `https://developers.tiktok.com/doc/content-posting-api-get-started` | B | 官方 URL 已知，本次未直接取得页面内容 |
| T-02 | `https://developers.tiktok.com/doc/content-posting-api-reference-direct-post` | B | 官方 URL 已知，本次未直接取得页面内容 |
| T-03 | `https://developers.tiktok.com/doc/content-posting-api-reference-query-creator-info` | B | 官方 URL 已知，本次未直接取得页面内容 |
| T-04 | `https://developers.tiktok.com/doc/content-posting-api-media-transfer-guide` | B | 官方 URL 已知，本次未直接取得页面内容 |
| T-05 | `https://developers.tiktok.com/doc/content-posting-api-reference-get-video-status` | B | 官方 URL 已知，本次未直接取得页面内容 |
| T-06 | `https://reeling.app/blog/tiktok-content-posting-api-guide` 等多篇第三方文章 | C | 二手线索：Direct Post 需 `video.publish`、Inbox Upload 需 `video.upload`；审核前 SELF_ONLY；发布 6 req/min；需先查 creator_info。**禁止作为实现依据** |

---

## 5. 证据使用规则

1. A 级证据可用于 SOC-0 调研结论，但不得替代应用审核结果。
2. B 级证据只能作为"待核验清单"，不得进入实现计划。
3. C 级证据不得写入任何设计决策文档，仅保留在本证据文件中。
4. 所有平台能力的最终可用性以**实际注册应用 + 实际授权 + 实际调用成功**为准。
5. 若官方文档与实测结果冲突，以实测为准并更新能力矩阵与 GAP Register。
6. 官方文档快照应从官方页面直接保存至本目录，命名 `YYYY-MM-DD_<platform>_<topic>.html`，但不得违反平台服务条款。
