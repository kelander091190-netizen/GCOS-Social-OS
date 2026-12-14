# 17 — SOC-1 完整开发任务书

| 字段 | 值 |
|---|---|
| 文档编号 | SOC-0.1-SOC1-TB-001 |
| 阶段 | SOC-1：Social 基础平台 |
| 状态 | **PLANNED — 未授权启动** |
| 授权说明 | SOC-1 启动由产品负责人在 SOC-0.1 独立审计后决定；本任务书不构成授权 |

---

## 1. SOC-1 目标

建立 Social 基础平台：Workspace、身份适配、租户隔离、权限、审计、队列、基础设施。为后续 SOC-2（媒体）、SOC-3（内容/AI）等提供可依赖底座。

---

## 2. 开发顺序与依赖

```
Phase A 工程脚手架 + 配置/错误/日志/健康
        ↓
Phase B 数据库 + Migration + RLS + 租户上下文
        ↓
Phase C Core Identity Adapter（Mock）+ 认证中间件
        ↓
Phase D Workspace Membership + Social 权限
        ↓
Phase E Outbox + Queue + Worker 基础
        ↓
Phase F 审计 + 用量 + 可观测 + 契约测试基线
```

- **串行依赖**：B 依赖 A；C 依赖 B；D 依赖 C；E 依赖 B；F 依赖 E。
- **可并行**：A 与文档冻结；B 与 C 的接口定义（Mock）；E 与 D（不同模块）；F 的监控接入与业务实现。
- 不得为并行破坏数据、权限和接口边界。

---

## 3. 模块依赖关系

| 模块 | 依赖 | 交付 |
|---|---|---|
| config/error/log | 无 | 基础设施包 |
| database | config | Migration、租户上下文 |
| auth-adapter | config | Mock Identity Adapter、认证中间件 |
| workspace | database, auth | Workspace/Member API |
| permission | auth, workspace | 权限中间件 |
| outbox/queue | database, config | Outbox dispatcher、BullMQ、Worker 骨架 |
| audit/usage | database, outbox | 审计与用量记录 |
| observability | config | 结构化日志、指标、追踪 |

---

## 4. 数据库实施范围（SOC-1）

创建以下表（Migration `S0001` 起）：

- `social_workspace`、`social_creator_profile`、`social_brand`、`social_workspace_member`
- `social_outbox_event`、`social_consumed_event`、`social_audit_log`、`social_usage_event`、`social_job_run`、`social_webhook_event`

> 内容/媒体/发布/分析等表在后续阶段创建（见 04/05），SOC-1 不提前建全量业务表。

要求：workspace_id/core_tenant_id、唯一约束、索引、RLS 策略、Up/Down、回滚验证、独立账本。

---

## 5. API 实施范围（SOC-1）

仅实现 06_OPENAPI 的 Workspace 组：

- `GET/POST /workspaces`
- `GET/PATCH /workspaces/{workspaceId}`
- `GET/POST /workspaces/{workspaceId}/members`
- `GET /workspaces/{workspaceId}/audit`（基础）

统一：认证中间件、workspace 上下文、权限校验、DTO 校验、请求 ID、ApiError、幂等、分页、限流、审计。

---

## 6. 安全要求（SOC-1）

- Mock Identity Adapter（明确标注，不接 Core 生产）。
- 认证中间件顺序（见 09 第 3.3 节）。
- tenant_id/workspace_id 不可来自客户端。
- RLS 启用，运行时角色无 BYPASSRLS，缺上下文 fail-closed。
- 权限命名空间 `social.*`，服务端强制校验（非前端隐藏）。
- 高风险操作（成员权限提升等）二次确认 + 审计。
- 无 Token 入日志/响应/任务消息。
- .env.example 仅占位值；真实 .env 入 .gitignore。

---

## 7. 测试要求（SOC-1）

- 单元测试：状态机、权限逻辑、错误映射。
- API 集成测试：Workspace 端点（认证/权限/DTO/幂等/分页）。
- 数据库隔离测试：跨 workspace/tenant 读写失败（见 15 第 4 节）。
- RLS 测试：缺上下文 fail-closed、无绕过。
- Outbox/Queue 测试：同事务、幂等、死信、恢复。
- 契约测试基线：OpenAPI schema 校验、事件信封校验。
- 所有 Mock 明确标记。

---

## 8. 配置文件目标

- `.env.example`：DB_URL、REDIS_URL、LOG_LEVEL、CORE_AUTH_MODE=mock、`SOCIAL_CREDENTIAL_KEY_REF`（占位）、CORS_ORIGIN（显式来源）等。
- 配置集中管理，启动时校验，快速失败。
- 真实密钥不进代码库。

---

## 9. 交付清单（SOC-1）

| # | 交付项 |
|---|---|
| 1 | 工程脚手架（apps/web, apps/api, apps/worker, packages/*） |
| 2 | 配置/错误/日志/健康检查（/health, /ready）/优雅停机 |
| 3 | 数据库 Migration S0001~ + RLS 策略 + 租户上下文 |
| 4 | Mock Identity Adapter + 认证中间件 |
| 5 | Workspace/Member API + 权限中间件 |
| 6 | Outbox dispatcher + BullMQ + Worker 骨架 |
| 7 | 审计 + 用量记录 + 可观测 |
| 8 | .env.example + .gitignore |
| 9 | 测试套件（单测/集成/隔离/RLS/Outbox） |
| 10 | SOC-1 验收报告 + 原始测试日志 |

---

## 10. 验收标准（SOC-1）

1. 编译检查：前后端无编译错误。
2. 启动冒烟：`/health`、`/ready` 返回正确；Workspace API 可用。
3. 集成检查：API 连通测试库；认证流程（Mock）可用。
4. 隔离检查：跨 workspace/tenant 访问全部失败（数据库层验证）。
5. RLS 检查：缺上下文 fail-closed，无绕过角色。
6. 幂等检查：Outbox 与写操作幂等生效。
7. 安全检查：无 Token 泄露；高风险操作有审计。
8. 测试检查：单元/集成/隔离/RLS 测试全通过，有原始日志。

---

## 11. 明确禁止事项（SOC-1）

- 不修改 GCOS Core 工作区/代码/Migration。
- 不连接生产数据库、不执行生产 Migration。
- 不建立第二套权威身份体系（仅 Mock Adapter）。
- 不使用真实社交平台 Token。
- 不实现业务功能（内容/发布/媒体等属后续阶段）。
- 不建立钱包/支付/计费体系。
- 不将 Mock 冒充真实集成。
- 不绕过租户隔离。
- 不接入真实资金/广告投放。

---

## 12. 与后续阶段的接口预留

- packages/contracts：OpenAPI 类型、事件 schema，供后续域复用。
- 领域包边界：为 SOC-02~12 预留模块挂载点，不改模块边界。
- Identity Adapter 接口：未来替换 Mock 为真实 Core Adapter（GAP-002）。

---

## 13. 准入状态与能力闸门（统一定义）

`SOC-1_STATUS: NOT_AUTHORIZED`

本任务书供 AI 智能体在实施授权后直接执行。**本任务书及 SOC-0.1 审计修复均不授予 SOC-1 启动权限**；启动需 SOC-0.1 独立审计通过 + 产品负责人明确授权。

### 13.1 三类能力闸门（全项目统一定义，所有文档一致遵守）

**A. 可独立开发能力（Mock-only 允许）**
在产品负责人明确授权后，允许在 Social 独立工作区内使用**明确标记的 Mock Provider** 建设：Social 领域模型；Workspace 与 Creator；内容管理；AI Provider Adapter；媒体基础设施；发布任务与状态机；互动记录；Analytics；Growth Page 适配层；CRM 与 Opportunity；Growth Intelligence；自动化任务与队列基础设施。
前提：不得伪造 Core 已具备的能力；所有 Mock 必须有明显的测试环境标记。

**B. 等待 Core 契约的能力（仅 Mock Adapter）**
包括：Core Session 验证；Tenant 与 Merchant 权威映射；动态 RBAC；Core 商品、订单、支付和退款引用；正式订阅目录与用量计费；W1/W3 实际集成契约。
未验证前只能使用独立 Mock Adapter，不得宣称真实集成完成。

**C. 等待外部审核的能力（能力闸门保持）**
包括：真实社交账号授权；真实平台发布；真实评论和私信同步；真实广告账户与投放；真实平台分析数据；真实 Provider 与生产级媒体服务。
必须保持能力闸门，不得以 Mock 结果冒充生产能力。

### 13.2 统一规则

SOC-1 的 **Mock-only 基础设施开发（A 类）** 与 **Core 集成准备（B 类接口定义）** 可以在产品负责人明确授权后独立推进；涉及 **真实 Core 集成（B 类实现）** 和 **外部平台能力（C 类）** 的部分继续受各自 Gate 限制。上述分类是能力边界定义，不是 SOC-1 启动授权。
