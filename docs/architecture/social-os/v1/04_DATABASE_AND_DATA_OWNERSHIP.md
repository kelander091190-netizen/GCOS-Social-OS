# 04 — 数据库与数据所有权设计（WP-D）

| 字段 | 值 |
|---|---|
| 文档编号 | SOC-0.1-DB-001 |
| 阶段 | SOC-0.1 |
| 状态 | PROPOSED — 待独立审计 |
| ERD | 见 `05_SOCIAL_ERD.mmd` |
| 关键约束 | `tenant_id` 为 `CHAR(26)` ULID；**不得假设 merchant_id == tenant_id** |

---

## 1. 数据所有权总表

### 1.1 Core 权威数据（Social 只保存引用）

| 数据 | 权威系统 | Social 处理 |
|---|---|---|
| 用户身份 | GCOS Core | 保存 `core_user_id` 引用 |
| 商户租户身份 | GCOS Core | 保存 `core_tenant_id`（CHAR(26) ULID）引用 |
| Core 角色与权限 | GCOS Core | 通过 Identity Adapter 获取上下文，不复制 |
| 商品 | GCOS Commerce | 保存商品引用 ID |
| 订单与支付 | Commerce / Payment Core | 保存订单引用，不生成支付事实 |
| 订阅与正式账单 | GCOS Core | 校验订阅状态，不建账 |
| Website/Page/Release | Website Engine (W1/W3) | 保存 page_reference |
| 广告平台真实花费 | 广告平台回传 | 保存回传快照与来源 |

### 1.2 Social 自有数据（权威）

Workspace 与成员、Creator/Brand、内容与版本、平台连接（凭证加密库）、媒体处理元数据、发布记录与回执、互动数据、分析快照、Growth Page 追踪点、线索与机会、AI 任务、广告活动（本地草稿）、全部事件/审计/用量记录。

### 1.3 第三方平台数据（受限副本）

平台账号资料、允许的评论/互动、允许的分析指标——受平台权限与保留政策约束。

### 1.4 缓存与快照

短期授权上下文、订阅状态缓存（TTL）、平台能力探测结果、限流计数——不得作权威。

### 1.5 AI 派生数据

AI 生成内容、Growth 建议、归因估算——必须标记 `AI_DERIVED` / `ESTIMATED`，不作财务事实。

---

## 2. 租户与工作空间隔离

### 2.1 标识规则

- `core_tenant_id`：`CHAR(26)` ULID，Core 权威，Social 保存外部引用。
- `workspace_id`：Social 自有（建议 ULID），与 core_tenant_id 不同概念。
- **严禁** `merchant_id == tenant_id` 假设；严禁客户端指定可信租户上下文。
- 由受信任身份适配层注入租户上下文。

### 2.2 隔离策略（服务端 + 数据库双验证）

- 所有业务表含 `workspace_id`，需要时含 `core_tenant_id`。
- 每个事务设置可信上下文（`SET LOCAL` 应用租户/工作空间变量）。
- 连接池防止上下文泄漏（事务结束重置）。
- 缺上下文 fail-closed（RLS 策略拒绝，无默认放行）。
- 运行时角色不得拥有 `BYPASSRLS` 或等价绕过权限。
- 后台任务显式建立受限身份与工作空间范围。
- 验证跨租户/跨工作空间读写均失败。

### 2.3 RLS 示例（概念性，实施时按真实策略）

```sql
-- 概念示意，非最终迁移
ALTER TABLE social_content ENABLE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON social_content
  USING (workspace_id = current_setting('app.workspace_id', true)::text);
```

> 若 Core RLS 机制不同，Social 遵循自身独立库策略；关键是可验证隔离，而非具体语法。

---

## 3. 命名与编号空间（Master Architecture 13.3）

| 类型 | 前缀/规则 |
|---|---|
| Migration | `S0001` 起，独立账本 |
| API | `/api/v1/social/...` |
| Event | `social.*` |
| Queue | `social:*` |
| Job | `social:<domain>:<business-id>:<operation>` |
| Permission | `social.<domain>.<action>` |
| Error Code | `SOCIAL_*` |
| Audit Event | `SOCIAL_*` |

> 编号前缀不是安全边界，隔离由权限、数据库策略与认证完成。

---

## 4. 核心实体字段定义

> 类型约定：`id` 为 ULID 文本；时间为 `timestamptz`（UTC 存储）；金额含 `currency`。
> 所有表通用字段：`created_at` / `updated_at` / `created_by`。敏感级别见第 7 节。

### 4.1 Workspace

`social_workspace`
- `id` PK
- `core_tenant_id` CHAR(26) NOT NULL（引用，非 FK 到 Core 表）
- `name`、`status`（ACTIVE/SUSPENDED/ARCHIVED）
- `default_timezone`、`default_locale`
- `created_at`、`updated_at`

### 4.2 Creator / Brand

`social_creator_profile`
- `id` PK、`workspace_id` FK
- `display_name`、`bio`、`avatar_asset_id`、`locale`、`status`

`social_brand`
- `id` PK、`workspace_id` FK
- `name`、`logo_asset_id`、`brand_settings` JSONB、`status`

### 4.3 Membership

`social_workspace_member`
- `id` PK、`workspace_id` FK
- `core_user_id`（引用）
- `role`（OWNER/ADMIN/CONTENT_MANAGER/PUBLISHER/ANALYST/CRM/ADS_MANAGER/COLLABORATOR/VIEWER）
- `status`（INVITED/ACTIVE/SUSPENDED/REMOVED）
- `invited_by`、`joined_at`
- UNIQUE(workspace_id, core_user_id)

### 4.4 Platform Connection

`social_platform_connection`
- `id` PK、`workspace_id` FK
- `platform`（YOUTUBE/INSTAGRAM/FACEBOOK_PAGE/TIKTOK）
- `external_account_id`、`display_name`
- `credential_reference`（指向加密凭证库，不存 Token 本身）
- `granted_scopes` text[]、`expires_at`
- `connection_status`、`last_sync_at`、`api_version`

`social_credential`（加密凭证库，独立敏感表）
- `id` PK、`connection_id` FK、`encrypted_credential` bytea、`key_ref`、`rotated_at`
- 密钥与数据库分离（KMS/环境变量注入）

### 4.5 Content

`social_content`
- `id` PK、`workspace_id` FK、`creator_id`、`brand_id`
- `content_type`、`title`、`description`、`status`、`created_by`

`social_content_version`
- `id` PK、`content_id` FK、`version_number`
- `content_payload` JSONB、`language`、`approval_status`、`created_at`
- UNIQUE(content_id, version_number)

`social_content_asset`
- `id` PK、`content_version_id` FK、`media_asset_id`、`asset_role`、`sort_order`

### 4.6 Media

`social_media_asset`
- `id` PK、`workspace_id` FK、`object_key`、`media_type`、`mime_type`
- `size_bytes`、`checksum`、`scan_status`、`processing_status`
- `duration`、`metadata` JSONB

`social_media_variant`
- `id` PK、`media_asset_id` FK、`variant_type`、`object_key`
- `width`、`height`、`bitrate`、`format`、`processing_status`

### 4.7 Publishing

`social_publish_job`
- `id` PK、`workspace_id` FK、`content_version_id`、`connection_id`
- `scheduled_at`、`idempotency_key`、`status`、`attempt_count`、`last_error_code`
- UNIQUE(idempotency_key)

`social_publish_receipt`
- `id` PK、`publish_job_id` FK、`external_post_id`
- `accepted_at`、`published_at`、`verified_at`、`verification_source`、`raw_receipt_reference`

### 4.8 Engagement

`social_engagement_event`
- `id` PK、`workspace_id` FK、`connection_id`
- `external_event_id`、`event_type`、`source`
- `occurred_at`、`received_at`、`payload_reference`
- UNIQUE(connection_id, external_event_id) — 幂等去重

### 4.9 Analytics

`social_metric_snapshot`
- `id` PK、`workspace_id` FK、`connection_id`、`content_id`、`external_content_id`
- `metric_code`、`metric_value`、`metric_unit`
- `source`（OFFICIAL_API/GCOS_OWN/MANUAL/IMPORTED/AI_DERIVED/ESTIMATED）
- `collected_at`、`period_start`、`period_end`、`definition_version`

`social_metric_definition`
- `metric_code` PK、`metric_name`、`source`、`formula`、`granularity`
- `currency`（适用时）、`timezone`、`window`、`is_estimated`、`version`

### 4.10 Growth Page Tracking

`social_growth_touchpoint`
- `id` PK、`workspace_id` FK、`page_reference`、`content_reference`、`campaign_reference`
- `visitor_key`、`event_type`、`occurred_at`、`consent_state`

### 4.11 CRM

`social_lead`
- `id` PK、`workspace_id` FK、`name`、`email_reference`
- `source_touchpoint_id`、`lifecycle_status`、`created_at`

`social_opportunity`
- `id` PK、`workspace_id` FK、`lead_id` FK
- `opportunity_type`、`estimated_value`、`currency`、`stage`、`closed_at`

### 4.12 Ads

`social_ad_account`
- `id` PK、`workspace_id` FK、`platform`、`external_account_id`、`connection_id`、`status`

`social_ad_campaign`
- `id` PK、`workspace_id` FK、`ad_account_id` FK
- `external_campaign_id`、`name`、`objective`、`status`、`currency`

`social_ad_metric_snapshot`
- `id` PK、`campaign_id` FK、`metric_code`、`metric_value`、`currency`、`collected_at`、`source`

`social_ad_budget_change`
- `id` PK、`campaign_id` FK、`from_value`、`to_value`、`currency`、`approved_by`、`reason`、`occurred_at`

### 4.13 AI

`social_ai_task`
- `id` PK、`workspace_id` FK、`task_type`、`provider`、`model`
- `input_reference`、`output_reference`、`status`
- `estimated_cost`、`actual_cost`、`created_at`、`completed_at`

### 4.14 Growth Intelligence

`social_growth_recommendation`
- `id` PK、`workspace_id` FK、`recommendation_type`
- `evidence_reference`、`data_window`、`confidence`、`suggested_action`
- `expected_impact`、`risk_note`、`status`

### 4.15 基础设施表

- `social_outbox_event`：event_id、event_type、schema_version、payload、published_at、workspace_id、core_tenant_id
- `social_audit_log`：actor、action、resource、workspace_id、occurred_at、source
- `social_usage_event`：workspace_id、metric、quantity、occurred_at（计量，不收费）
- `social_webhook_event`：external_id、source、verified、received_at（幂等）
- `social_job_run`：job_id、type、status、attempt、error、workspace_id

---

## 5. 约束、索引与完整性

### 5.1 唯一约束（关键）

| 表 | 约束 | 目的 |
|---|---|---|
| workspace_member | (workspace_id, core_user_id) | 防重复成员 |
| content_version | (content_id, version_number) | 版本唯一 |
| publish_job | idempotency_key | 发布幂等 |
| engagement_event | (connection_id, external_event_id) | Webhook 去重 |
| metric_snapshot | (connection_id, metric_code, period_start, definition_version) | 指标去重 |

### 5.2 索引策略

- 所有 `workspace_id` 建立索引（隔离查询高频）。
- `created_at`、`status` 组合索引用于列表筛选。
- 外键列建立索引。
- 时间戳范围查询（period_start/end）建立 BRIN 或 B-tree（按数据量选择）。
- 避免 N+1：仓储层批量加载关联（版本、素材、回执）。

### 5.3 外键 vs 受控引用

- Social 内部实体用真实 FK。
- 跨系统引用（core_user_id、core_tenant_id、商品/订单 ID、page_reference）用**受控引用**（无跨库 FK），通过 Adapter 校验存在性。

---

## 6. 数据保留 / 删除 / 归档

| 数据类 | 保留策略 | 删除 |
|---|---|---|
| 媒体资产 | 生命周期策略（可配置） | 软删→对象存储删除 |
| 平台互动副本 | 受平台政策 + 配置的保留期 | 到期清理，可导出 |
| 分析快照 | 按口径版本保留历史 | 归档后冷存 |
| 凭证 | 连接解除即清理 | 按平台撤销 |
| 审计报告 | 较长保留（合规） | 按合规策略 |
| 线索/客户 | 按隐私删除申请处理 | 匿名化/删除 |

> 具体保留期限未在 Master Architecture 确定 → 进入 16 Gap（需合规确认）。

---

## 7. 敏感字段分类

| 级别 | 字段 | 保护 |
|---|---|---|
| 极高 | `social_credential.encrypted_credential` | 加密 + 密钥分离 + 不进日志/前端/任务消息 |
| 高 | `email_reference`、`visitor_key`、客户资料 | 脱敏展示、访问审计 |
| 中 | `external_account_id`、`display_name` | 权限控制 |
| 低 | 内容、指标、状态 | 常规权限 |

---

## 8. Migration 规则（Master Architecture 13.6）

- 独立编号 `S0001` 起，独立账本，不改 Core Migration。
- 每个 Migration：Up/Down 策略、重复执行保护、前置条件、回滚验证、数据迁移说明、隔离测试、版本校验记录。
- 未经授权不执行生产 Migration。
- Core Migration 权威账本与磁盘文件缺口 → 进入 16 Gap（Social 自身账本必须完整）。

---

## 9. 事务一致性

- 业务数据写入 + Outbox 事件在**同一事务**提交。
- 多步写入（如发布任务 + 额度预留 + 回执）使用事务。
- 失败回滚；不出现半提交状态。
- 详见 07_EVENT_CONTRACTS.md。

---

## 10. 验收标准

- 所有业务表含 workspace_id，需要时含 core_tenant_id。
- 跨租户/跨工作空间读写在数据库层被拒绝（RLS 测试，见 15）。
- 无 merchant_id == tenant_id 假设。
- 发布任务 idempotency_key 唯一生效。
- 凭证不存明文、不入日志。
- ERD 与本文字段一致（见 05）。
- 数据所有权与 Master Architecture 13.1 完全一致。
