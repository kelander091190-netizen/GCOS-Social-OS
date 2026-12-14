# GCOS Social — 数据所有权矩阵与表清单

| 字段 | 值 |
|---|---|
| 文档编号 | GCOS-SOCIAL-DATA-OWNERSHIP-001 |
| 版本 | Draft 0.1 |
| 状态 | `PARTIAL — 所有权方向已定；表级字段 AWAITING_CORE_BASELINE` |
| 依据 | PRD 第 15 部分、第 2.5 节、第 13 部分 |
| 最后更新 | 2026-12-14 |

---

## 1. 核心原则

1. **GCOS Core 是用户、商户、租户、团队角色、订单、支付、订阅权威记录的全部来源。**
2. **GCOS Social 是社交媒体业务数据的唯一权威来源。**
3. Social 不得因为使用独立数据库而建立第二套身份体系。
4. Social 不得为 Core 已权威持有的数据建立重复业务表。
5. 每条 Social 业务记录必须具有可靠租户归属；`tenant_id` 必须来自可信上下文，禁止信任前端传值。
6. 套餐与额度规则的权威归属需在 Integration Contract 中确定，避免双重记账。

---

## 2. 数据所有权总表（PRD 15.4）

| # | 数据类型 | 权威系统 | Social 是否存储副本 | 副本性质 | 状态 |
|---|---|---|---|---|---|
| D-01 | 用户身份 | GCOS Core | 否（仅短期授权上下文缓存） | 缓存，可失效 | 方向已定 |
| D-02 | 商户身份 | GCOS Core | 否（仅 owner_merchant_id 引用） | 引用 | 方向已定 |
| D-03 | 租户 | GCOS Core | 是（作为每个业务记录的归属字段） | 归属字段 | 字段名 `AWAITING_CORE_BASELINE` |
| D-04 | 团队与角色 | GCOS Core | 否（仅短期授权上下文缓存） | 缓存，可失效 | 方向已定 |
| D-05 | 社交账号授权 | GCOS Social | 是 | 权威 | 方向已定 |
| D-06 | OAuth Token | GCOS Social | 是（加密） | 权威 | 加密方案 `TBD_BY_CONTRACT` |
| D-07 | 社媒内容 | GCOS Social | 是 | 权威 | 方向已定 |
| D-08 | 发布记录 | GCOS Social | 是 | 权威 | 方向已定 |
| D-09 | 社媒指标 | GCOS Social | 是 | 权威 | 口径定义 `TBD` |
| D-10 | 评论和私讯副本 | GCOS Social | 是（受平台权限与保留政策约束） | 受限副本 | 保留期 `TBD_BY_CONTRACT` |
| D-11 | 订单 | GCOS Core | 否（仅接收必要汇总事件） | 事件 / 汇总 | 事件格式 `AWAITING_CORE_BASELINE` |
| D-12 | 支付 | GCOS Core | 否 | 不接触 | 方向已定 |
| D-13 | 订阅权威记录 | GCOS Core | 否（仅校验结果短期缓存） | 缓存 | TTL `AWAITING_CORE_BASELINE` |
| D-14 | 社媒用量明细 | GCOS Social | 是 | 权威账本 | 方向已定 |
| D-15 | 套餐和额度规则 | `TBD_BY_CONTRACT` | 待定 | 待定 | **必须避免双重记账** |

---

## 3. Social 侧表清单（PRD 15.2）

> **重要**：以下表名来自 PRD 建议，属于规划清单，**不是已创建的表**。  
> 所有字段定义、主键类型、索引、约束在 Core 基线核验与数据库设计阶段冻结。  
> 当前状态统一为 `PLANNED — NOT_CREATED`。  
> 禁止在 SOC-0 阶段执行任何数据库迁移。

### 3.1 平台配置

| 表名 | 用途 | 状态 |
|---|---|---|
| `social_platforms` | 平台基础配置 | PLANNED — NOT_CREATED |
| `social_platform_capabilities` | 平台能力矩阵 | PLANNED — NOT_CREATED |
| `social_platform_app_configs` | OAuth / 应用配置（不含密钥明文） | PLANNED — NOT_CREATED |
| `social_platform_api_limits` | 平台限流参数 | PLANNED — NOT_CREATED |

### 3.2 社交账号

| 表名 | 用途 | 状态 |
|---|---|---|
| `social_accounts` | 已授权账号资料 | PLANNED — NOT_CREATED |
| `social_account_tokens` | 加密 Token 存储 | PLANNED — NOT_CREATED |
| `social_account_permissions` | 授权范围快照 | PLANNED — NOT_CREATED |
| `social_account_sync_states` | 同步状态与最后同步时间 | PLANNED — NOT_CREATED |
| `social_account_audit_logs` | 账号敏感操作审计 | PLANNED — NOT_CREATED |

### 3.3 内容

| 表名 | 用途 | 状态 |
|---|---|---|
| `social_contents` | 内容主记录 | PLANNED — NOT_CREATED |
| `social_content_versions` | 内容版本 | PLANNED — NOT_CREATED |
| `social_content_assets` | 媒体资产关联 | PLANNED — NOT_CREATED |
| `social_content_translations` | 多语言版本（不得覆盖原文） | PLANNED — NOT_CREATED |
| `social_content_platform_variants` | 平台专属文案变体 | PLANNED — NOT_CREATED |
| `social_media_processing_jobs` | 媒体处理任务 | PLANNED — NOT_CREATED |

### 3.4 发布

| 表名 | 用途 | 状态 |
|---|---|---|
| `social_publish_jobs` | 每目标账号独立发布任务 | PLANNED — NOT_CREATED |
| `social_publish_attempts` | 发布尝试记录 | PLANNED — NOT_CREATED |
| `social_publish_results` | 平台返回结果与内容 ID | PLANNED — NOT_CREATED |
| `social_publish_schedules` | 定时发布配置 | PLANNED — NOT_CREATED |

### 3.5 数据分析

| 表名 | 用途 | 状态 |
|---|---|---|
| `social_metric_definitions` | 指标定义与口径 | PLANNED — NOT_CREATED |
| `social_metric_snapshots` | 指标快照 | PLANNED — NOT_CREATED |
| `social_account_daily_metrics` | 账号日指标 | PLANNED — NOT_CREATED |
| `social_content_metrics` | 内容指标 | PLANNED — NOT_CREATED |
| `social_metric_sync_jobs` | 同步任务 | PLANNED — NOT_CREATED |

### 3.6 互动

| 表名 | 用途 | 状态 |
|---|---|---|
| `social_comments` | 评论副本 | PLANNED — NOT_CREATED |
| `social_comment_replies` | 回复记录 | PLANNED — NOT_CREATED |
| `social_conversations` | 会话 | PLANNED — NOT_CREATED |
| `social_messages` | 消息副本 | PLANNED — NOT_CREATED |
| `social_engagement_actions` | 互动操作审计 | PLANNED — NOT_CREATED |

### 3.7 转化

| 表名 | 用途 | 状态 |
|---|---|---|
| `social_tracking_links` | UTM 追踪链接 | PLANNED — NOT_CREATED |
| `social_attribution_events` | 归因事件 | PLANNED — NOT_CREATED |
| `social_leads` | 社交线索 | PLANNED — NOT_CREATED |
| `social_conversion_summaries` | 转化汇总 | PLANNED — NOT_CREATED |

### 3.8 额度

| 表名 | 用途 | 状态 |
|---|---|---|
| `social_usage_ledger` | 不可随意篡改的用量账本 | PLANNED — NOT_CREATED |
| `social_quota_reservations` | 额度预留 | PLANNED — NOT_CREATED |
| `social_quota_balances` | 额度余额 | PLANNED — NOT_CREATED |
| `social_quota_rules` | 额度规则（权威归属待定） | PLANNED — NOT_CREATED |

### 3.9 基础设施

| 表名 | 用途 | 状态 |
|---|---|---|
| `social_webhook_events` | Webhook 事件记录 | PLANNED — NOT_CREATED |
| `social_outbox_events` | 持久化事件 | PLANNED — NOT_CREATED |
| `social_integration_events` | 跨系统事件 | PLANNED — NOT_CREATED |
| `social_audit_logs` | 通用审计 | PLANNED — NOT_CREATED |
| `social_job_runs` | 后台任务运行记录 | PLANNED — NOT_CREATED |

---

## 4. 内容最低字段要求（PRD 6.7）

`social_contents` 至少需要具备以下语义字段，具体字段名与类型在数据库设计阶段冻结：

| 语义 | 来源 | 状态 |
|---|---|---|
| id | Social 生成 | PLANNED |
| tenant_id | **可信身份上下文，禁止前端传入** | 字段名 `AWAITING_CORE_BASELINE` |
| owner_merchant_id | **可信身份上下文** | 字段名 `AWAITING_CORE_BASELINE` |
| content_type | Social | PLANNED |
| title | Social | PLANNED |
| body | Social | PLANNED |
| source_language | Social | PLANNED |
| status | Social | PLANNED |
| created_by | **可信身份上下文** | 字段名 `AWAITING_CORE_BASELINE` |
| created_at | Social | PLANNED |
| updated_at | Social | PLANNED |

内容状态枚举（PRD 6.8，禁止将保存成功等同于发布成功）：

`DRAFT` · `PROCESSING` · `READY` · `NEEDS_REVIEW` · `SCHEDULED` · `PUBLISHING` · `PUBLISHED` · `PARTIALLY_PUBLISHED` · `FAILED` · `ARCHIVED`

---

## 5. 租户隔离要求（PRD 15.3）

以下为**强制条款**，不因 Core 基线缺失而放松：

1. 不得信任前端传入的 `tenant_id`。
2. `tenant_id` 必须由可信身份上下文确认。
3. 所有租户数据查询必须经过租户上下文。
4. 数据库必须启用适当的 RLS / 等价隔离策略（具体机制 `AWAITING_CORE_BASELINE`）。
5. 必须验证跨租户访问被拒绝（测试 CT-01 / CT-02 / CT-06）。
6. 不得让应用数据库账号绕过 RLS。
7. 后台任务必须显式建立正确租户上下文。
8. Webhook 不能因为来自平台就自动获得访问全部商户数据的权限。

### 5.1 租户映射原则

Webhook 与平台回调到达时，必须按以下链路解析租户：

```
平台回调 → 平台账号 ID → social_accounts 记录 → tenant_id（来自入库时的可信上下文）
```

禁止直接使用回调 payload 中的任意字段作为租户标识。

---

## 6. 数据保留与隐私（PRD 18.4）

| 数据类别 | 处理要求 |
|---|---|
| 评论 / 私讯副本 | 只读取官方授权允许的数据；只保存业务必要数据；保留期 `TBD_BY_CONTRACT` |
| 账号资料 | 最小化保存；提供删除与授权撤销机制 |
| 线索数据 | 限制内部访问；记录敏感数据访问审计 |
| OAuth Token | 加密存储；不返回前端；不写入日志；支持轮换与删除 |
| 买家敏感资料 | Social 不读取不必要的买家资料；订单数据以 Core 汇总事件为准 |
| 跨境数据传输 | 需评估当地法律与平台服务条款；不得承诺绕过地区限制 |

---

## 7. 跨系统数据流

### 7.1 Social → Core

- `social.lead.created`（线索摘要）
- `social.quota.consumed`（用量事件，若 Core 为额度权威）
- 发布 / 账号状态变更事件（最终清单 `TBD_BY_CONTRACT`）

### 7.2 Core → Social

- 订阅 / 模块授权状态校验结果
- 归因事件（访问 / 询单 / 订单汇总）
- 身份与权限上下文（每次请求）

### 7.3 禁止的数据流

- Social → 前端：任何 Token、凭据、内部堆栈。
- Social → Core：买家敏感资料、社交平台原始私讯内容（除必要审计外）。
- Core 生产数据库 → Social 测试环境：任何直接连接。

---

## 8. 未决问题清单

| ID | 问题 | 阻塞项 |
|---|---|---|
| DQ-01 | 套餐与额度规则权威归属是谁？ | BL-09 / C-09 |
| DQ-02 | Social 数据库采用独立库还是独立 schema？ | BL-07 |
| DQ-03 | tenant_id / merchant_id / created_by 的实际字段名与类型？ | BL-01 / BL-02 / BL-03 |
| DQ-04 | RLS 机制与租户上下文函数？ | BL-03 / BL-07 |
| DQ-05 | 评论 / 私讯副本保留期限？ | 合规评审 |
| DQ-06 | Core 事件 schema 与传输方式？ | BL-13 |
| DQ-07 | 归因事件的可用字段（不得含不必要买家资料）？ | BL-13 |

以上问题在解决前，相关字段与规则一律保持 `UNKNOWN` / `TBD_BY_CONTRACT`。
