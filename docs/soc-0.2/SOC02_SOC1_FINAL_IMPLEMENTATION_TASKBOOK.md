# SOC-0.2 SOC-1 最终实施任务书（任务书 F）

| 字段 | 值 |
|---|---|
| 任务编号 | GCOS-SOC-0.2-INDEPENDENT-AUDIT-AND-SOC1-READINESS-001 · F |
| 基础 | `17_SOC1_IMPLEMENTATION_TASKBOOK.md` + 本轮审计发现 |
| 状态 | **`NOT_AUTHORIZED`** — 等待产品负责人明确授权；本文档不构成授权 |
| 授权说明 | SOC-0.2 审计完成 ≠ SOC-1 授权；启动须产品负责人单独签署 |

---

## 0. 三分闸门（全项目统一，继承 ADR-023）

| 闸门 | 范围 | 授权后可执行性 |
|---|---|---|
| A 可独立开发（Mock-only） | 领域模型、Workspace/Creator、内容、AI/媒体 Adapter、发布状态机、互动、Analytics、Growth Page 适配层、CRM、Growth Intelligence、队列基础设施 | 授权后可用明确标记的 Mock 独立推进 |
| B 等待 Core 契约（仅 Mock Adapter） | Core Session 验证、Tenant/Merchant 映射、动态 RBAC、Core 商品/订单/支付/退款引用、订阅计费、W1/W3 契约 | 仅接口定义 + Mock Adapter；不得宣称真实集成 |
| C 等待外部审核（闸门保持） | 真实账号授权、真实发布、真实评论/私信、真实广告、真实平台数据、真实 Provider/媒体服务 | 保持闸门，不得以 Mock 冒充生产 |

**本任务书覆盖 SOC-1 基础平台，全部落在 A 类（Mock-only）与 B 类接口定义。**

---

## 1. 模块清单（每项含模块/职责/输入/输出/数据表/API/权限/依赖/测试/验收）

### M1 Monorepo 工程脚手架
- 职责：建立 apps/web、apps/api、apps/worker、packages/* 结构（03 §4.1）
- 输入：无；输出：可编译空壳工程
- 数据表：无；API：无；权限：无
- 依赖：无；测试：编译检查
- 验收：`pnpm build` 全绿；目录边界符合 03 §4.1

### M2 配置/错误/日志/健康检查
- 职责：集中配置（启动校验/快速失败）、统一错误码 `SOCIAL_*`、结构化 JSON 日志、`/health`、`/ready`、优雅停机
- 输入：环境变量；输出：基础设施包
- 数据表：无；API：`/health`、`/ready`；权限：无
- 依赖：M1；测试：配置缺失快速失败、日志无 Token
- 验收：健康检查返回正确；日志脱敏；无敏感字段

### M3 PostgreSQL Migration + RLS + 租户上下文
- 职责：S0001 起独立账本（Up/Down）；workspace_id/core_tenant_id；RLS 策略；`SET LOCAL` 上下文；连接池防泄漏；fail-closed
- 输入：04/05 数据模型；输出：Migration 脚本 + RLS 策略
- 数据表：SOC-1 十张表（17 §4）；API：无；权限：运行时角色无 BYPASSRLS
- 依赖：M2；测试：跨 workspace/tenant 读写失败、缺上下文 fail-closed、**全部 37 表隔离测试（含 SOC2-GAP-028 的 16 张子表）**
- 验收：迁移 Up/Down 可回滚；跨租户隔离全失败；RLS 无绕过

### M4 Mock Identity Adapter + 认证中间件
- 职责：带测试标记的 `MockIdentityAdapter`；认证中间件顺序（09 §3.3）；tenant_id/workspace_id 不可来自客户端
- 输入：Mock 身份；输出：可信上下文；数据表：无；API：认证中间件；权限：无
- 依赖：M3；测试：Mock 标记明显、上下文注入正确、客户端租户头被拒
- 验收：无真实 Core 连接；Mock 不可冒充真实；上下文来源可信
- **闸门**：A 类 Mock / B 类接口（真实 Core 验证待契约）

### M5 Workspace / Member API + 权限中间件
- 职责：Workspace/Member CRUD；权限命名空间 `social.*`；服务端强制校验（非前端隐藏）；高风险操作二次确认 + 审计
- 数据表：`social_workspace`、`social_workspace_member`；API：06 OpenAPI Workspace 组（17 §5）；权限：`social.workspace.*`
- 依赖：M3/M4；测试：认证/权限/DTO/幂等/分页/越权失败
- 验收：集成测试全通过；跨 workspace 越权失败

### M6 Outbox + BullMQ + Worker 骨架
- 职责：业务数据与 Outbox 同事务；Outbox dispatcher；BullMQ（前缀 `social:*`）；Worker 骨架；重试/死信/恢复；任务显式租户上下文
- 数据表：`social_outbox_event`、`social_job_run`、`social_consumed_event`；API：无；权限：Worker 上下文 fail-closed
- 依赖：M3/M2；测试：同事务原子性、幂等、死信、恢复
- 验收：消息不丢不重；死信可处理；无跨租户无上下文执行

### M7 审计 + 用量记录 + 可观测
- 职责：`SOCIAL_AUDIT_LOG`、`SOCIAL_USAGE_EVENT`；结构化日志、指标、追踪（03 §13）；不记录 Token/隐私
- 数据表：`social_audit_log`、`social_usage_event`；API：无；权限：高风险操作必审计
- 依赖：M3/M6；测试：审计完整、用量准确、无敏感字段
- 验收：关键操作可追溯；指标可观测；无 Token 泄露

### M8 `.env.example` + `.gitignore`
- 职责：占位配置（`CORE_AUTH_MODE=mock` 等）；真实密钥忽略
- 依赖：M2；验收：无真实凭证入库（T8 类扫描 0 命中）

### M9 测试套件
- 职责：单元（状态机/权限/错误映射）、集成（Workspace 端点）、隔离（跨 workspace/tenant）、RLS（fail-closed/无绕过）、Outbox（同事务/幂等/死信）、契约基线（OpenAPI schema/事件信封）
- 验收：全部通过 + 原始日志；所有 Mock 明确标记

### M10 SOC-1 验收报告 + 原始测试日志
- 职责：按 17 §10 八项验收标准出具报告
- 验收：8/8 通过；无 NOT_RUN 冒充；SOC-1 仍 NOT_AUTHORIZED 直到负责人授权

---

## 2. 审计发现并入（任务书 F 要求"把所有可修复的审计发现直接合并"）

| 发现 | 并入位置 | 具体措施 |
|---|---|---|
| SOC2-GAP-028（16 子表 RLS） | M3 | RLS 策略覆盖 37 表；子表冗余 workspace_id 或 EXISTS JOIN；隔离测试覆盖全部子表 |
| GAP-002（M2M 缺失） | M4 | 仅 Mock Adapter；真实 Core 验证列 B 类待契约；不伪造接口 |
| GAP-008（Core 基线原件） | M4 | 无原件不升级 VERIFIED；Mock 不冒充真实 |
| SOC2-GAP-031（PAT） | M8 | 授权前须确认 PAT 已撤销；否则不得提交新凭证 |
| SOC2-GAP-032（仓库可见性） | M8 | 建议 Private 后再提交代码（负责人决策） |

---

## 3. Mock 标记强制规则

- 所有 Mock Provider / Adapter 必须在类名、配置、日志、API 响应中显式标注 `MOCK` / `TEST_ONLY`。
- `CORE_AUTH_MODE=mock`；平台 Adapter 返回 `capability.status=MOCK`。
- 禁止 Mock 结果进入生产语义；禁止把 Mock 通过标为真实集成完成。

---

## 4. SOC-1 验收标准（继承 17 §10）

1. 编译检查无错误；2. `/health`/`/ready` 正确；3. API 连通测试库 + Mock 认证可用；4. 跨 workspace/tenant 访问全失败（含 37 表）；5. RLS fail-closed 无绕过；6. Outbox/写操作幂等；7. 无 Token 泄露 + 高风险审计；8. 测试全通过有原始日志。

---

## 5. 授权与禁止

**授权状态：`NOT_AUTHORIZED`**。M1~M10 须在 M2 类闸门与产品负责人授权后执行。禁止：修改 Core、连生产库、执行生产 Migration、建第二套权威身份、用真实平台 Token、实现真实发布/私讯、建钱包/支付、Mock 冒充真实、绕过隔离、真实资金/广告投放。
