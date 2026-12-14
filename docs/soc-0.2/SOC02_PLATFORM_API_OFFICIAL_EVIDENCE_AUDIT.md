# SOC-0.2 平台 API 官方证据审计（任务书 D）

| 字段 | 值 |
|---|---|
| 任务编号 | GCOS-SOC-0.2-INDEPENDENT-AUDIT-AND-SOC1-READINESS-001 · D |
| 审计日期 | 2026-12-14 |
| 证据来源 | `evidence/platform-docs/OFFICIAL_API_EVIDENCE.md`、`08_PLATFORM_CAPABILITY_MATRIX.md` |
| 能力状态枚举 | `OFFICIAL_PRIMARY_SOURCE_VERIFIED` / `OFFICIAL_REFERENCE_INDEXED` / `SEARCH_RESULT_ONLY` / `NOT_VERIFIED` / `BLOCKED_EXTERNAL` |
| 核验环境约束 | 官方页面 WebFetch 直连不可用（`CODEBUDDY_WEBFETCH_DISABLE_LOCAL_FALLBACK=1`）；无官方原文快照 |

---

## 0. 审计原则

1. **文档存在 ≠ 应用权限获批 ≠ Runtime SUPPORTED**。三者严格区分。
2. 搜索引擎摘要（即使官方域名）一律 `SEARCH_RESULT_ONLY`，不作官方原文核验。
3. 无法访问官方原文时保留 `UNKNOWN` / `NOT_VERIFIED`，不虚构证据、不补齐猜测字段。
4. 本次审计 `OFFICIAL_PRIMARY_SOURCE_VERIFIED = 0`，不因本任务升级。

---

## 1. 字段完整性审计

任务书 D 要求每项功能记录 10 个字段。审计现有证据文件的字段覆盖率：

| 要求字段 | YouTube | Instagram | Facebook | TikTok | 说明 |
|---|---|---|---|---|---|
| 官方文档原文 URL | 有 | 有 | 有 | 有（T-01~T-05 索引级） | 均为字符串记录，未直连核验 |
| API Endpoint | 部分（videos.insert 等） | 部分 | 部分（/{page-id}/feed） | 部分（video.publish） | 摘要级，非原文确认 |
| OAuth Scope | 部分（yt-analytics.readonly 等） | 有（instagram_basic 等） | 有（pages_manage_posts） | `UNKNOWN` | 以摘要为准 |
| 应用审核要求 | 部分（Y-02 项目审核） | 有（PPA/Advanced Access） | 有（App Review） | `UNKNOWN` | 摘要级 |
| 账号类型限制 | 部分（YPP） | 有（专业账号） | `UNKNOWN` | `UNKNOWN` | 待复核 |
| 地区限制 | `UNKNOWN` | `UNKNOWN` | `UNKNOWN` | `UNKNOWN` | 全部未核验 |
| 频率/配额限制 | 有（100 次/天、配额桶） | 有（24h 50 篇/400 容器） | 部分（Graph 限流） | 二手线索 | 摘要级 |
| 真实账号授权要求 | 有（需授权） | 有 | 有 | `UNKNOWN` | 摘要级 |
| 能力状态 | 有（SEARCH_RESULT_ONLY） | 有 | 有 | 混合（REFERENCE_INDEXED/SEARCH） | 见 §2 |
| 证据获取日期 | 有（2026-12-14） | 有 | 有 | 有 | ✅ |

**结论**：字段覆盖约 60%，缺失集中在"地区限制""TikTok 审核/账号类型/Scope"。在直连不可用的前提下，**不能补齐这些字段**，保持 `UNKNOWN`。

---

## 2. 四平台能力状态核验

### YouTube（Data API v3 / Analytics API）
- 证据等级：`SEARCH_RESULT_ONLY`（Y-01~Y-05）。
- 已记录：上传 256GiB、独立配额桶 100 次/天、未验证项目强制 private（BLOCKED_EXTERNAL）、Analytics scopes（yt-analytics.readonly，财务需 YPP）、commentThreads.list。
- 矛盾/开放项：定时发布 `status.publishAt` 未核实（CAP-03）；私信无公开 API（UNAVAILABLE）。
- 能力状态判定：`SEARCH_RESULT_ONLY`；Runtime 无 SUPPORTED（应用未配置）。

### Instagram（Platform API / Graph API）
- 证据等级：`SEARCH_RESULT_ONLY`（I-01~I-06）。
- 已记录：三种登录模式不可互换、三步发布容器、轮播≤10、24h≤50 篇/400 容器、容器 24h 过期、PPA 前置、Webhook 需 Advanced Access + 应用发布。
- 矛盾项：Reels 支持中英文表述矛盾（I-02）→ `UNKNOWN`，不进入实现。
- 冲突：图片上传需公网可访问 URL 与 Social 私有对象存储冲突（GAP-006/矩阵第 70 行）→ 待 Core 短期签名 URL 契约。

### Facebook Pages / Messenger
- 证据等级：`SEARCH_RESULT_ONLY`（F-01~F-03）。
- 已记录：pages_manage_posts、Page Webhook feed/messages、评论/私信需 App Review（NOT_APPROVED）、Page Insights。
- 开放项：`scheduled_publish_time` 未直连核验（CAP-04）。

### TikTok（Content Posting API v2 / Display API）
- 证据等级：`OFFICIAL_REFERENCE_INDEXED`（T-01~T-05，仅 URL 索引确认）+ `SEARCH_RESULT_ONLY`（T-06 第三方线索，禁用于实现）。
- 关键结论：官方页面本次未被搜索索引直接返回、WebFetch 直连不可用 → 全部 Runtime 状态保守标记 `UNKNOWN`/`BLOCKED_EXTERNAL`。
- Direct Post 审核前仅 SELF_ONLY 私密（二手线索，待核验）；发布约 6 req/min/token（二手）。
- 能力状态判定：不得进入实现计划，直到官方页面逐页直接核验并归档（GAP-011/CAP-01）。

---

## 3. 开放项登记（进入 Gap Register）

| CAP | 开放项 | 状态 |
|---|---|---|
| CAP-01 | TikTok 全部能力与审核要求官方直接核验 | UNKNOWN |
| CAP-02 | Instagram Reels 支持表述矛盾 | UNKNOWN |
| CAP-03 | YouTube 定时发布 status.publishAt | UNKNOWN |
| CAP-04 | Facebook scheduled_publish_time 官方核验 | UNKNOWN |
| CAP-05 | 平台私信/评论 API 实际权限 | NOT_APPROVED |
| CAP-06 | 应用注册与审核（Runtime SUPPORTED 前置） | BLOCKED_EXTERNAL |

---

## 4. 结论与准入影响

- 平台 API 证据状态：`NOT_READY`。
- `OFFICIAL_PRIMARY_SOURCE_VERIFIED = 0` 是本维度硬门槛未达：无官方原文快照，不能把搜索摘要冒充核验。
- Runtime 无任何 `SUPPORTED`：Social 应用未注册/未审核、无真实授权，全部能力为 LIMITED/UNKNOWN/NOT_APPROVED/UNAVAILABLE/BLOCKED_EXTERNAL。
- 解除路径：① 恢复官方原文直连能力或由有权限方归档原文快照；② 逐页核验四平台文档并补齐 10 字段；③ 完成应用注册与审核（C 类闸门，产品负责人授权）；④ 归档后升级证据等级。
- 在完成前，平台 Adapter 仅可为 Mock（C 类闸门保持），不得实现真实发布/私讯。
