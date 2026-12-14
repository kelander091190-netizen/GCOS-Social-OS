# GCOS Social × GCOS Core — 系统集成契约（草案）

| 字段 | 值 |
|---|---|
| 文档编号 | GCOS-SOCIAL-INTEGRATION-CONTRACT-001 |
| 版本 | Draft 0.1 — **未冻结** |
| 状态 | `AWAITING_CORE_BASELINE` |
| 契约双方 | GCOS Core（身份/商户/租户/计费权威） · GCOS Social（社交业务数据权威） |
| 冻结条件 | Core 基线报告 BL-01 ~ BL-09 全部 `VERIFIED`，且契约测试通过 |
| 最后更新 | 2026-12-14 |

---

## 0. 契约状态说明

本文件是**契约草案**，不是已生效契约。

- 所有 `【TBD】` 字段必须在 Core 真实基线到位后填写。
- 所有"草案方向"仅为 Social 侧的需求表达，**不构成对 Core 实现的断言**。
- 在冻结前，任何实现不得引用本草案中的路径、字段名或认证假设作为真实接口。

**冻结前禁止：**

- 将本草案中的 API 路径写入生产代码。
- 依据本草案创建数据库外键关联到 Core 表。
- 依据本草案实现身份校验逻辑。

---

## 1. 契约项总表（PRD 2.3 要求的 14 项）

| # | 契约项 | 状态 | 冻结前置 |
|---|---|---|---|
| C-01 | 用户身份由谁提供 | `AWAITING_CORE_BASELINE` | BL-01 |
| C-02 | 商户身份由谁提供 | `AWAITING_CORE_BASELINE` | BL-02 |
| C-03 | tenant_id 如何传递 | `AWAITING_CORE_BASELINE` | BL-03 / BL-07 |
| C-04 | 团队成员权限如何验证 | `AWAITING_CORE_BASELINE` | BL-04 |
| C-05 | API 如何认证 | `AWAITING_CORE_BASELINE` | BL-05 |
| C-06 | 数据库如何分工 | 方向已定；表级细节 `AWAITING_CORE_BASELINE` | BL-07 |
| C-07 | 文件如何访问 | `AWAITING_CORE_BASELINE` | BL-06 |
| C-08 | 事件如何传递 | `AWAITING_CORE_BASELINE` | BL-08 / BL-13 |
| C-09 | 额度如何扣减 | `AWAITING_CORE_BASELINE` | BL-09 |
| C-10 | 订阅如何验证 | `AWAITING_CORE_BASELINE` | BL-09 |
| C-11 | 前端如何嵌入 | `AWAITING_CORE_BASELINE` | BL-10 |
| C-12 | 如何部署 | `AWAITING_CORE_BASELINE` | BL-11 |
| C-13 | 如何进行安全审计 | 方向已定；责任方 `AWAITING_CORE_BASELINE` | BL-14 |
| C-14 | 如何进行版本兼容 | `TBD_BY_CONTRACT` | BL-14 |

---

## 2. 契约正文

### C-01 用户身份

**权威来源：** GCOS Core（PRD 明确）

**Social 侧职责：**

- 消费 Core 提供的身份上下文。
- 缓存短期授权上下文，但不得建立第二套权威用户体系。
- 所有敏感操作前重新验证身份。

**身份验证能力边界（与 `docs/architecture/social-os/v1/09_SECURITY_AND_IDENTITY.md` §1.1 一致）：**

- `gcos_session` 仅为 Core 会话机制的输入参考，Social 侧无现成验证能力。
- Core 无已确认的独立 M2M / Token 验证 API；不得假定存在。
- Social 不得解码、伪造或假定 Core Session 是 JWT（不透明 Cookie，内部结构未确认）。
- Cookie 验证仅为未来集成目标，不得实现为真实 Core API 调用。
- 开发期使用带测试标记的 `MockIdentityAdapter`；真实集成须本契约正式冻结后执行。

**待 Core 确认（冻结字段）：**

```yaml
identity_source: AWAITING_CORE_BASELINE
user_identifier_field: AWAITING_CORE_BASELINE
user_identifier_type: AWAITING_CORE_BASELINE
token_issuer: AWAITING_CORE_BASELINE
token_audience: AWAITING_CORE_BASELINE
token_lifetime_seconds: AWAITING_CORE_BASELINE
refresh_mechanism: AWAITING_CORE_BASELINE
revocation_propagation: AWAITING_CORE_BASELINE
context_propagation_into_social: AWAITING_CORE_BASELINE
```

**禁止事项：**

- 禁止仅凭前端传入的 `user_id` 执行任何操作。
- 禁止将用户令牌存入 localStorage 或 URL 查询参数。

---

### C-02 商户身份

**权威来源：** GCOS Core

**待 Core 确认：**

```yaml
merchant_identifier_field: AWAITING_CORE_BASELINE
merchant_identifier_type: AWAITING_CORE_BASELINE
merchant_status_model: AWAITING_CORE_BASELINE
merchant_user_relation: AWAITING_CORE_BASELINE
merchant_context_in_request: AWAITING_CORE_BASELINE
```

**Social 侧约束：**

- `owner_merchant_id` 必须来自可信身份上下文，不得来自请求体。
- 商户状态非活跃时，Social 应拒绝写操作（具体状态码 `TBD_BY_CONTRACT`）。

---

### C-03 tenant_id 传递

**权威来源：** GCOS Core

**待 Core 确认：**

```yaml
tenant_identifier_field: AWAITING_CORE_BASELINE
tenant_context_set_by: AWAITING_CORE_BASELINE
tenant_context_layer: AWAITING_CORE_BASELINE
rls_mechanism: AWAITING_CORE_BASELINE
rls_policy_function: AWAITING_CORE_BASELINE
db_role_bypass_rls: AWAITING_CORE_BASELINE
background_job_tenant_context: AWAITING_CORE_BASELINE
webhook_tenant_resolution: AWAITING_CORE_BASELINE
```

**强制条款（不因基线未到而放松）：**

1. Social 不得信任客户端传入的 `tenant_id`。
2. 所有租户数据查询必须经由租户上下文。
3. 数据库层必须启用适当隔离策略，应用层不得绕过。
4. Webhook 不得因为来自平台就自动获得访问全部商户数据的权限；必须按账号映射解析租户。
5. 后台任务必须显式建立正确租户上下文。

**契约测试要求：**

- `tenant_A` 读取 `tenant_B` 的账号 / 内容 / Token / 发布任务 → 全部拒绝。
- 后台任务跨租户读取 → 拒绝。

---

### C-04 团队成员权限

**权威来源：** GCOS Core RBAC

**待 Core 确认：**

```yaml
permission_model: AWAITING_CORE_BASELINE
permission_check_api: AWAITING_CORE_BASELINE
role_definitions: AWAITING_CORE_BASELINE
resource_level_check: AWAITING_CORE_BASELINE
revocation_cache_ttl_seconds: AWAITING_CORE_BASELINE
```

**Social 侧约束：**

- Social 只消费权限判定结果，不做权威判定。
- PRD 第 3 章六类角色需要在 Core 权限模型中有明确映射；映射缺失项写入 GAP Register。
- 平台管理员不得因后台权限而读取商户的 OAuth Token 或私讯内容。

---

### C-05 API 认证

**权威来源：** GCOS Core

**待 Core 确认：**

```yaml
api_auth_scheme: AWAITING_CORE_BASELINE
token_audience: AWAITING_CORE_BASELINE
token_lifetime_seconds: AWAITING_CORE_BASELINE
service_to_service_auth: AWAITING_CORE_BASELINE
request_signature: AWAITING_CORE_BASELINE
replay_protection: AWAITING_CORE_BASELINE
correlation_id_header: AWAITING_CORE_BASELINE
error_code_catalog: AWAITING_CORE_BASELINE
api_versioning_policy: AWAITING_CORE_BASELINE
```

**草案方向（非断言）：**

- Social 对外暴露 `/api/v1/social/*` 前缀（建议结构见 `GCOS_SOCIAL_API_CONTRACT.yaml`）。
- 实际路径、认证头、错误结构以 Core 基线为准，冻结后统一更新。

**强制条款：**

- 禁止 Token 出现在 URL 查询参数中。
- 4xx 不重试，5xx 最多自动重试 3 次。
- 错误响应不得包含堆栈或内部细节。

---

### C-06 数据库分工

**权威方向（PRD 已明确，不依赖 Core 猜测）：**

| 数据域 | 权威系统 | Social 是否建表 |
|---|---|---|
| 用户 / 商户 / 租户 / 团队角色 | GCOS Core | 否 |
| 社交账号 / Token / 内容 / 发布 / 指标 / 互动 / 线索 / 用量 | GCOS Social | 是 |
| 订单 / 支付 / 订阅权威记录 | GCOS Core | 否 |

**待 Core 确认：**

```yaml
social_database_strategy: AWAITING_CORE_BASELINE   # 独立库 / 独立 schema / 同库不同表
migration_tool: AWAITING_CORE_BASELINE
migration_table_convention: AWAITING_CORE_BASELINE
connection_pool_policy: AWAITING_CORE_BASELINE
rls_contract_for_social_tables: AWAITING_CORE_BASELINE
```

**强制条款：**

- Social 不得为已由 Core 权威持有的数据建立重复业务表。
- Social 迁移不得修改 Core 迁移记录。
- 所有 Social 业务表必须携带可靠的租户归属字段（字段名 `TBD_BY_CONTRACT`，但语义不可省略）。

---

### C-07 文件访问

**权威来源：** GCOS Core 文件服务（PRD 允许安全复用）

**待 Core 确认：**

```yaml
file_service_api: AWAITING_CORE_BASELINE
file_access_auth_model: AWAITING_CORE_BASELINE
upload_constraints: AWAITING_CORE_BASELINE
virus_scan_capability: AWAITING_CORE_BASELINE
media_processing_capability: AWAITING_CORE_BASELINE
signed_url_ttl_seconds: AWAITING_CORE_BASELINE
```

**强制条款：**

- Social 不得绕过文件权限系统直接生成公开文件 URL。
- 媒体上传必须执行 MIME 检查、大小限制、租户隔离。
- 若 Core 文件服务不可用，Social 必须显示 `NOT_SUPPORTED`，不得降级为本地公开目录。

---

### C-08 事件传递

**权威来源：** Core 事件基础设施（若存在）

**待 Core 确认：**

```yaml
event_bus_implementation: AWAITING_CORE_BASELINE
outbox_implementation: AWAITING_CORE_BASELINE
event_schema_registry: AWAITING_CORE_BASELINE
delivery_guarantee: AWAITING_CORE_BASELINE
ordering_guarantee: AWAITING_CORE_BASELINE
idempotency_convention: AWAITING_CORE_BASELINE
```

**Social 建议发出的事件（草案，最终清单 `TBD_BY_CONTRACT`）：**

- `social.account.connected`
- `social.account.disconnected`
- `social.content.created`
- `social.publish.succeeded`
- `social.publish.failed`
- `social.comment.received`
- `social.message.received`
- `social.lead.created`
- `social.quota.consumed`

**事件必需字段（PRD 16.4）：**

`event_id` · `event_type` · `tenant_id` · `occurred_at` · `schema_version` · `source` · `correlation_id` · `payload`

**强制条款：**

- 重要业务事件必须持久化，不得仅依赖内存事件总线。
- 消费方必须幂等。
- 若 Core 已有正式 Outbox 实现，优先复用，不得复制不兼容实现。

---

### C-09 额度扣减

**权威归属：** `TBD_BY_CONTRACT`（PRD 15.4 明确需确定，避免双重记账）

**待 Core 确认：**

```yaml
quota_rule_authority: AWAITING_CORE_BASELINE
quota_check_api: AWAITING_CORE_BASELINE
quota_reserve_api: AWAITING_CORE_BASELINE
quota_commit_api: AWAITING_CORE_BASELINE
quota_release_api: AWAITING_CORE_BASELINE
quota_refund_api: AWAITING_CORE_BASELINE
billing_cycle_timezone: AWAITING_CORE_BASELINE
idempotency_key_format: AWAITING_CORE_BASELINE
```

**Social 侧强制流程（不因契约未冻结而省略）：**

1. 预检查额度。
2. 创建额度预留记录（RESERVED）。
3. 创建发布任务。
4. 发布结果确认后提交实际扣减（CONSUMED）。
5. 失败按规则释放（RELEASED）或返还（REFUNDED）。
6. 写入不可随意篡改的用量流水。

**禁止：**

- 只在前端减少数字。
- 多平台发布不区分每个目标账号的独立计费。
- 建立与 Core 不兼容的计费体系。

---

### C-10 订阅验证

**权威来源：** GCOS Core

**待 Core 确认：**

```yaml
subscription_check_api: AWAITING_CORE_BASELINE
subscription_status_values: AWAITING_CORE_BASELINE
social_module_entitlement_field: AWAITING_CORE_BASELINE
cache_ttl_seconds: AWAITING_CORE_BASELINE
```

**Social 侧约束：**

- 进入 Social 前必须校验 Social 模块订阅状态。
- Social 不处理真实付款，不建立商户余额体系。
- 额外额度购买入口最终由 Core 支付体系承载。

---

### C-11 前端嵌入

**待 Core 确认：**

```yaml
host_admin_framework: AWAITING_CORE_BASELINE
embed_mechanism: AWAITING_CORE_BASELINE
menu_registration: AWAITING_CORE_BASELINE
route_base_path: AWAITING_CORE_BASELINE
shared_component_library: AWAITING_CORE_BASELINE
design_tokens: AWAITING_CORE_BASELINE
```

**强制条款：**

- 商户不得因进入 Social 被要求二次注册或二次登录。
- 嵌入后不得出现两套相互冲突的导航或身份显示。

---

### C-12 部署

**待 Core 确认：**

```yaml
deployment_topology: AWAITING_CORE_BASELINE
social_service_boundary: AWAITING_CORE_BASELINE
environment_separation: AWAITING_CORE_BASELINE
secret_injection: AWAITING_CORE_BASELINE
health_check_convention: AWAITING_CORE_BASELINE
observability_integration: AWAITING_CORE_BASELINE
```

**强制条款：**

- Social 测试环境不得连接 Core 生产数据库。
- 真实密钥只通过环境变量 / 密钥管理服务注入，不进入代码库。

---

### C-13 安全审计

**草案方向：**

- SOC-6 集成前必须通过独立安全审计（PRD 第二十四条）。
- 审计范围至少包括：租户隔离、Token 安全、OAuth / Webhook 验签、权限映射、额度账本、平台能力真实性。
- 平台管理员访问商户私讯必须有明确授权、最小权限和访问审计。

**待 Core 确认：**

```yaml
audit_owner: AWAITING_CORE_BASELINE
audit_checklist: AWAITING_CORE_BASELINE
audit_evidence_format: AWAITING_CORE_BASELINE
```

---

### C-14 版本兼容

**状态：** `TBD_BY_CONTRACT`

**需在冻结时明确：**

- API 版本策略与废弃周期。
- 事件 `schema_version` 兼容规则。
- Core 升级与 Social 发布的顺序约束。
- 契约测试在 CI 中的执行位置。

---

## 3. 契约测试清单（冻结前设计，冻结后执行）

| 测试 ID | 场景 | 期望 | 当前状态 |
|---|---|---|---|
| CT-01 | tenant_A 访问 tenant_B 账号 | 拒绝 | `PENDING_CONTRACT_FREEZE` |
| CT-02 | tenant_A 访问 tenant_B 内容 | 拒绝 | `PENDING_CONTRACT_FREEZE` |
| CT-03 | 客户端伪造 tenant_id | 忽略并使用上下文值 | `PENDING_CONTRACT_FREEZE` |
| CT-04 | 过期身份调用敏感端点 | 拒绝 | `PENDING_CONTRACT_FREEZE` |
| CT-05 | 被撤销权限成员继续操作 | 拒绝 | `PENDING_CONTRACT_FREEZE` |
| CT-06 | 后台任务跨租户读取 | 拒绝 | `PENDING_CONTRACT_FREEZE` |
| CT-07 | Webhook 无账号映射 | 拒绝访问商户数据 | `PENDING_CONTRACT_FREEZE` |
| CT-08 | 额度扣减重复请求 | 幂等，不重复扣减 | `PENDING_CONTRACT_FREEZE` |
| CT-09 | Core 订阅失效后进入 Social | 拒绝访问 | `PENDING_CONTRACT_FREEZE` |
| CT-10 | 服务间令牌 audience 不匹配 | 拒绝 | `PENDING_CONTRACT_FREEZE` |

---

## 4. 冻结签署

| 角色 | 签署状态 | 日期 |
|---|---|---|
| GCOS Core 技术负责人 | `PENDING` | — |
| GCOS Social 技术负责人 | `PENDING` | — |
| 独立审查人 | `PENDING` | — |

> 未完成三方签署前，本契约不得作为实现依据。
