# 07 — 事件契约与 Outbox 规范（WP-E）

| 字段 | 值 |
|---|---|
| 文档编号 | SOC-0.1-EVENT-001 |
| 阶段 | SOC-0.1 |
| 状态 | PROPOSED — 待独立审计 |
| 依据 | Master Architecture 14.3、14.4；Core 基线 Outbox 模式（22.1） |

---

## 1. 事件信封（强制字段）

每个事件必须包含：

| 字段 | 类型 | 说明 |
|---|---|---|
| `event_id` | ULID | 全局唯一，消费幂等依据 |
| `event_type` | string | `social.*` 命名空间 |
| `schema_version` | string | 例如 `v1` |
| `occurred_at` | timestamptz | 业务发生时间（UTC） |
| `produced_at` | timestamptz | 事件产生时间（UTC） |
| `workspace_id` | ULID | Social 工作空间归属 |
| `core_tenant_id` | CHAR(26) | 适用时，Core 租户引用 |
| `correlation_id` | string | 链路追踪 ID |
| `causation_id` | string | 触发本事件的事件/请求 ID |
| `payload` | object | 业务负载，不含 Token/隐私数据 |

### 1.1 示例

```json
{
  "event_id": "01J...EV",
  "event_type": "social.publish.verified",
  "schema_version": "v1",
  "occurred_at": "2026-12-14T02:30:00Z",
  "produced_at": "2026-12-14T02:30:01Z",
  "workspace_id": "01J...WS",
  "core_tenant_id": "01J...TENANT26CHAR",
  "correlation_id": "req-8f2a",
  "causation_id": "social.publish.accepted:01J...JOB",
  "payload": {
    "publish_job_id": "01J...JOB",
    "external_post_id": "yt_xxx",
    "verification_source": "OFFICIAL_API"
  }
}
```

---

## 2. 事件目录（Master Architecture 14.3）

| 事件类型 | 产生域 | 关键 payload |
|---|---|---|
| `social.workspace.created` | SOC-01 | workspace_id, core_tenant_id |
| `social.workspace.member.added` | SOC-01 | workspace_id, core_user_id, role |
| `social.workspace.member.removed` | SOC-01 | workspace_id, core_user_id |
| `social.connection.authorized` | SOC-02 | connection_id, platform, granted_scopes |
| `social.connection.revoked` | SOC-02 | connection_id, reason |
| `social.connection.expired` | SOC-02 | connection_id, expired_at |
| `social.media.uploaded` | SOC-05 | media_asset_id, checksum |
| `social.media.scan.completed` | SOC-05 | media_asset_id, verdict |
| `social.media.processing.completed` | SOC-05 | media_asset_id, variant_ids |
| `social.content.created` | SOC-03 | content_id, content_type |
| `social.content.version.created` | SOC-03 | content_id, version_id, version_number |
| `social.content.approved` | SOC-03 | content_id, version_id, approver |
| `social.ai.task.completed` | SOC-04 | task_id, provider, cost |
| `social.publish.queued` | SOC-06 | publish_job_id, connection_id |
| `social.publish.accepted` | SOC-06 | publish_job_id, accepted_at |
| `social.publish.verified` | SOC-06 | publish_job_id, external_post_id, verification_source |
| `social.publish.failed` | SOC-06 | publish_job_id, error_code, retryable |
| `social.publish.action.required` | SOC-06 | publish_job_id, reason |
| `social.engagement.received` | SOC-07 | event_id, source, event_type |
| `social.engagement.replied` | SOC-07 | event_id, source(MANUAL/OFFICIAL_API) |
| `social.analytics.snapshot.created` | SOC-08 | snapshot_id, metric_code, source |
| `social.analytics.sync.failed` | SOC-08 | connection_id, error |
| `social.growth.touchpoint.recorded` | SOC-09 | touchpoint_id, event_type, consent_state |
| `social.lead.created` | SOC-10 | lead_id, source_touchpoint_id |
| `social.opportunity.converted` | SOC-10 | opportunity_id, order_reference |
| `social.attribution.computed` | SOC-08 | model, order_reference, weight |
| `social.ads.campaign.synced` | SOC-11 | campaign_id, external_campaign_id |
| `social.ads.budget.changed` | SOC-11 | campaign_id, from, to, currency, approved_by |
| `social.ai.cost.recorded` | SOC-04/17 | task_id, estimated, actual |
| `social.growth.recommendation.generated` | SOC-12 | recommendation_id, confidence |

---

## 3. Outbox 规范

### 3.1 原子性

- 业务数据写入与 Outbox 事件写入在**同一数据库事务**提交。
- 事务失败则两者都回滚；不存在"数据已写、事件丢失"或反之。
- Outbox 表见 04 文档 `social_outbox_event`。

### 3.2 投递

- 独立 Outbox dispatcher 轮询未发布事件（`published_at IS NULL`）。
- 投递到 BullMQ 或内部事件总线。
- 投递成功后写 `published_at`。
- 投递失败按退避重试，超过阈值进入死信。

### 3.3 顺序与重复

- 不保证全局顺序；消费者必须能处理乱序。
- 允许至少一次投递（at-least-once），消费者必须幂等。
- `event_id` 是幂等键。

---

## 4. 消费幂等

消费者必须：

1. 以 `event_id` 查询 `social_consumed_event` 记录；已消费则直接 ACK。
2. 处理业务逻辑（含外部副作用前再次校验）。
3. 在同一事务中写业务变更 + 消费记录。
4. 失败则记录失败原因并重试；不可恢复进入死信。
5. 防止重复产生外部副作用（如重复发布、重复扣费、重复发消息）。

### 4.1 消费记录表

`social_consumed_event`
- `event_id` PK
- `consumer_name`
- `consumed_at`
- `status`（SUCCESS/FAILED/DEAD）
- `error`

---

## 5. 重试与死信

| 场景 | 策略 |
|---|---|
| 明确可重试失败 | 指数退避，最大尝试次数 |
| 明确不可重试 | 直接死信 + 告警 |
| 超时结果未知 | 先回查，不平铺重试 |
| 超过最大尝试 | 进入死信队列 `social:dead-letter` |
| 死信处理 | 人工定位、修复后重放（保留原始 event_id） |

---

## 6. Webhook 安全（平台回调）

- 验证平台签名（HMAC）；验证时间戳防重放。
- 幂等：以平台事件外部 ID 去重（`social_webhook_event.external_id` UNIQUE）。
- 验签失败记录并隔离，不入业务流。
- 按平台账号映射解析 workspace_id（见 09），Webhook 不自动获得全租户访问权。
- 不记录 Token、不执行未经授权操作。

---

## 7. 与 Core 的边界

- Social 事件使用 `social.*` 命名空间；不伪造 Core 事件。
- 需要通知 Core 的事件（如线索、用量）通过 Core Integration Adapter 契约，**当前 Core 无正式事件/M2M 契约，标记 AWAITING_INTEGRATION_CONTRACT，进入 16 Gap**。
- 业务数据与 Outbox 同事务；重要事件持久化，不依赖内存总线。

---

## 8. 验收标准

- 每条事件含全部强制字段。
- 业务数据与 Outbox 同事务提交可验证。
- 重复 `event_id` 不产生重复副作用。
- 死信可定位与重放。
- Webhook 验签与去重生效。
- 无 Token 出现在任何事件 payload。
