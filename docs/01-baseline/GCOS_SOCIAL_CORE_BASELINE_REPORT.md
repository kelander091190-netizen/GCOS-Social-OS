# GCOS Social — GCOS Core 技术基线接收报告与核验清单

| 字段 | 值 |
|---|---|
| 文档编号 | GCOS-SOCIAL-BASELINE-001 |
| 版本 | Draft 0.1 |
| 阶段 | SOC-0 |
| 状态 | **AWAITING_CORE_BASELINE** |
| 基线原件接收日期 | `UNKNOWN` |
| 核验执行人 | `UNKNOWN` |
| 核验完成日期 | `UNKNOWN` |
| 核验结论 | **NOT_VERIFIED — GCOS Core 工作区尚未提供真实技术基线报告** |
| 最后更新 | 2026-12-14（SOC-0.1 审计修复：补充证据矩阵引用） |

> **证据状态说明（SOC-0.1 P1-04）**：本报告的逐项核验状态见配套文件 `CORE_BASELINE_EVIDENCE_MATRIX.md`。该矩阵为每项 Core 能力标注 `VERIFIED`/`PARTIALLY_VERIFIED`/`NOT_VERIFIED`/`UNKNOWN`/`BLOCKED_EXTERNAL`/`BLOCKED_AUTH`，并记录来源文件、路径、证据类型、核验方式、日期、结论、限制与后续动作。**当前无任何项达到 VERIFIED**：Core 基线原件未归档，所有已知结论均为 Master Architecture v1.0 转述，最高 `PARTIALLY_VERIFIED`。

---

## 1. 执行摘要

### 1.1 当前事实

截至本报告版本，GCOS Social 独立工作区中：

- 未收到 GCOS Core 工作区提供的任何技术基线报告。
- 未收到 Core 的身份体系、租户体系、RBAC、API 认证、文件系统、数据库 RLS、队列、订阅计费、前端路由、部署结构的正式定义。
- 未收到 Core 的 Phase36 / Phase37 收尾路线更新。
- 未获得任何可执行的 Core API 契约、OpenAPI 文档或数据库 schema 快照。

因此，本报告**不包含任何对 Core 架构的推断或填充**。所有基线项状态均为 `AWAITING_CORE_BASELINE` / `UNKNOWN`。

### 1.2 本报告的用途

本报告不是一份"已完成的基线报告"，而是一份**基线接收规范 + 核验清单 + 回填模板**。它的作用是：

1. 明确 Social 需要的每一项 Core 基线及其颗粒度要求，避免 Core 交付内容不足或不可验证。
2. 定义逐项核验方法，确保收到的内容可被验证，而不是口头承诺。
3. 作为后续回填的骨架：Core 基线到达后，逐项填入实际值并重新出具版本 1.0。

### 1.3 强制原则（PRD 2.3 / 2.4）

> 在没有取得 GCOS Core 真实基线前，不得自行猜测接口、数据库表名、身份字段、认证方式或文件服务结构。

> 先取得 Core 真实基线，再冻结 Social 集成契约，再独立开发，最后原生集成。这条原则优先于任何为了快速完成而临时做出的技术决定。

---

## 2. 基线项总表

| ID | 基线域 | 当前状态 | 阻塞级别 | 影响的 Social 能力 |
|---|---|---|---|---|
| BL-01 | 用户身份体系 | `AWAITING_CORE_BASELINE` | **BLOCKING** | 全部端点、登录态、审计主体 |
| BL-02 | 商户身份体系 | `AWAITING_CORE_BASELINE` | **BLOCKING** | owner_merchant_id、资源归属 |
| BL-03 | 租户体系与 tenant_id 传递 | `AWAITING_CORE_BASELINE` | **BLOCKING** | 全表租户隔离、RLS 上下文 |
| BL-04 | 团队成员与 RBAC | `AWAITING_CORE_BASELINE` | **BLOCKING** | 六类角色的权限判定 |
| BL-05 | API 认证与服务间调用 | `AWAITING_CORE_BASELINE` | **BLOCKING** | 所有 /api/v1/social/* 端点 |
| BL-06 | 文件系统与媒体访问 | `AWAITING_CORE_BASELINE` | **BLOCKING** | Content Studio 媒体上传 |
| BL-07 | 数据库与 RLS | `AWAITING_CORE_BASELINE` | **BLOCKING** | 全部持久化与租户隔离测试 |
| BL-08 | Outbox / 队列 / 后台任务 | `AWAITING_CORE_BASELINE` | **BLOCKING** | 发布任务、定时发布、重试 |
| BL-09 | 订阅与额度计费 | `AWAITING_CORE_BASELINE` | **BLOCKING** | Quota & Subscription 中心 |
| BL-10 | 前端路由与嵌入方式 | `AWAITING_CORE_BASELINE` | HIGH | 原生嵌入、菜单集成 |
| BL-11 | 部署结构与环境隔离 | `AWAITING_CORE_BASELINE` | HIGH | SOC-6 集成部署 |
| BL-12 | Core 当前收尾路线 | `AWAITING_CORE_BASELINE` | HIGH | 排期依赖（Phase36 / Phase37） |
| BL-13 | 事件机制 | `AWAITING_CORE_BASELINE` | HIGH | 转化事件、Outbox 集成 |
| BL-14 | 安全审计与版本兼容流程 | `AWAITING_CORE_BASELINE` | HIGH | 集成审查、SOC-6 准入 |

> **BLOCKING** = 未取得该项基线，SOC-1 不得启动。  
> **HIGH** = 未取得该项基线，对应模块设计不得冻结，但 SOC-1 基础设施可先行设计。

---

## 3. 逐项基线要求与核验方法

### BL-01 用户身份体系

**需要 Social 方确认的问题：**

- 用户身份的唯一标识字段名与类型（例如 UUID / 自增 ID / 外部 ID）——`UNKNOWN`
- 用户身份由哪个服务签发、如何校验——`UNKNOWN`
- 用户身份与商户、租户的关联关系如何取得——`UNKNOWN`
- 是否存在服务间身份传递机制（如签名上下文 JWT / OIDC claims）——`UNKNOWN`
- 令牌有效期、刷新机制、吊销机制——`UNKNOWN`

**必须接收的材料：**

1. Core 身份模块源码位置（文件路径 + 行号范围）。
2. 用户身份数据结构定义（含字段名、类型、约束）。
3. 身份签发与校验流程图或时序说明。
4. 至少一个可运行的身份校验测试用例。

**核验方法：**

- 对照源码确认字段真实存在。
- 运行 Core 提供的测试用例，确认校验行为。
- 确认不存在"仅凭前端传入 user_id 即信任"的路径。

**核验结果：** `NOT_VERIFIED` — 材料未收到。

---

### BL-02 商户身份体系

**需要确认：**

- 商户唯一标识字段名与类型——`UNKNOWN`
- 商户与用户的关系（ Owner / Admin / Member 如何建模）——`UNKNOWN`
- 商户状态（启用 / 停用 / 冻结）如何表达与校验——`UNKNOWN`
- 商户身份在 API 请求中的传递载体——`UNKNOWN`

**必须接收的材料：**

1. 商户实体定义与迁移文件。
2. 商户-用户关系表或等价实现。
3. 商户状态机定义。

**核验方法：**

- 确认 merchant_id 不可由客户端自由指定后直接用于数据归属。
- 确认商户状态变更为停用时，Social 侧可被通知或可校验。

**核验结果：** `NOT_VERIFIED` — 材料未收到。

---

### BL-03 租户体系与 tenant_id 传递

**需要确认：**

- tenant_id 的字段名、类型与生成规则——`UNKNOWN`
- tenant_id 由谁写入请求上下文、在什么层级写入——`UNKNOWN`
- 是否使用 PostgreSQL RLS / FORCE RLS 或等价机制——`UNKNOWN`
- 应用数据库账号是否具备绕过 RLS 的权限——`UNKNOWN`
- 后台任务、Webhook 处理器如何建立租户上下文——`UNKNOWN`

**必须接收的材料：**

1. 租户上下文中间件源码与调用链说明。
2. RLS 策略定义（如适用）。
3. 数据库连接账号权限说明。
4. 至少一个跨租户访问被拒绝的测试证据。

**核验方法：**

- 构造跨租户读取请求，确认被拒绝。
- 检查数据库角色是否具备 `BYPASSRLS` 或等价权限。
- 检查后台任务入口是否显式设置租户上下文。

**核验结果：** `NOT_VERIFIED` — 材料未收到。

---

### BL-04 团队成员与 RBAC

**需要确认：**

- 权限模型（RBAC / ABAC / 混合）——`UNKNOWN`
- 角色与权限的命名、存储位置——`UNKNOWN`
- 权限校验 API 或中间件签名——`UNKNOWN`
- 是否支持"功能级 + 资源级"双重校验——`UNKNOWN`
- 被撤销权限后，短期缓存授权上下文如何失效——`UNKNOWN`

**必须接收的材料：**

1. 权限模型说明与角色清单。
2. 权限校验中间件 / SDK 的接口定义。
3. 权限撤销生效延迟说明。

**核验方法：**

- 对 PRD 第 3 章六类角色逐一设计测试用例（Owner / Admin / 内容运营 / 数据分析 / 平台管理员 / 被撤销权限成员）。
- 确认 Social 只做消费方，不建立第二套权威权限系统。

**核验结果：** `NOT_VERIFIED` — 材料未收到。

---

### BL-05 API 认证与服务间调用

**需要确认：**

- 对外 API 认证方案（短期访问令牌 / OIDC / 签名上下文）——`UNKNOWN`
- 服务间调用的身份、受众（audience）、有效期——`UNKNOWN`
- 请求签名与重放防护机制——`UNKNOWN`
- 请求追踪 ID（correlation / trace id）的传递约定——`UNKNOWN`
- 超时、重试、错误码规范——`UNKNOWN`
- API 版本策略——`UNKNOWN`

**必须接收的材料：**

1. API 认证流程图与令牌样例（脱敏）。
2. 服务间调用示例请求与响应。
3. 统一错误码表。
4. OpenAPI / Swagger 定义（如存在）。

**核验方法：**

- 用真实 Core 测试环境令牌发起一次只读调用。
- 确认令牌不通过 URL 查询参数传递。
- 确认错误响应不泄露内部堆栈。

**核验结果：** `NOT_VERIFIED` — 材料未收到。

---

### BL-06 文件系统与媒体访问

**需要确认：**

- 文件存储服务接口（上传 / 下载 / 删除 / 预览）——`UNKNOWN`
- 是否有可复用的适配层或 SDK——`UNKNOWN`
- 文件访问授权模型（签名 URL / 鉴权代理）——`UNKNOWN`
- 文件大小、MIME、病毒扫描约束——`UNKNOWN`
- 媒体处理（转码 / 裁剪 / 压缩）能力归属——`UNKNOWN`

**必须接收的材料：**

1. 文件服务接口定义与权限模型说明。
2. 上传示例与签名 URL 生成逻辑说明。
3. 媒体处理能力清单（若有）。

**核验方法：**

- 确认 Social 不需要也不允许直接生成公开文件 URL。
- 确认租户 A 无法通过文件 ID 读取租户 B 的文件。

**核验结果：** `NOT_VERIFIED` — 材料未收到。

---

### BL-07 数据库与 RLS

**需要确认：**

- 数据库类型与版本——`UNKNOWN`
- 数据库迁移工具与迁移目录约定——`UNKNOWN`
- Social 是否拥有独立数据库 / schema——`UNKNOWN`
- RLS 策略模式与租户上下文函数名——`UNKNOWN`
- 连接池配置与事务约定——`UNKNOWN`

**必须接收的材料：**

1. 数据库选型与版本说明。
2. 迁移工具配置与命名规范。
3. RLS 策略模板。
4. 租户上下文设置示例。

**核验方法：**

- 确认 Social 迁移不会写入 Core 的迁移记录表。
- 确认跨租户查询在数据库层被拒绝。
- 确认迁移可回滚。

**核验结果：** `NOT_VERIFIED` — 材料未收到。

---

### BL-08 Outbox / 队列 / 后台任务

**需要确认：**

- Core 是否已有 Outbox 实现，接口为何——`UNKNOWN`
- 队列技术选型（BullMQ / 其他）——`UNKNOWN`
- 任务持久化表结构与幂等键约定——`UNKNOWN`
- 重试、退避、死信队列策略——`UNKNOWN`
- 定时任务与时区处理约定——`UNKNOWN`

**必须接收的材料：**

1. 队列 / Outbox 模块源码位置与接口定义。
2. 任务状态机与重试策略说明。
3. 一个幂等任务的完整样例。

**核验方法：**

- 确认 Social 不复制一套不兼容的队列基础设施。
- 确认 Worker 重启后任务状态可恢复。

**核验结果：** `NOT_VERIFIED` — 材料未收到。

---

### BL-09 订阅与额度计费

**需要确认：**

- 订阅权威记录位置与校验接口——`UNKNOWN`
- 额度（quota）是否已存在通用能力，或需 Social 自建用量账本——`UNKNOWN`
- 额度规则权威归属——`TBD_BY_CONTRACT`
- 扣减、预留、释放、返还 API——`UNKNOWN`
- 计费周期与时区——`UNKNOWN`

**必须接收的材料：**

1. 订阅状态查询接口定义。
2. 额度 / 计费模块接口与账本结构（如存在）。
3. 失败返还规则说明。

**核验方法：**

- 确认 Social 不建立第二套支付与余额体系。
- 确认额度扣减存在持久化账本，且可防重复扣减。

**核验结果：** `NOT_VERIFIED` — 材料未收到。

---

### BL-10 前端路由与嵌入方式

**需要确认：**

- Core 后台前端框架与路由约定——`UNKNOWN`
- 原生嵌入方式（微前端 / 路由挂载 / iframe）——`UNKNOWN`
- 菜单注册机制——`UNKNOWN`
- 样式与组件库复用方式——`UNKNOWN`

**必须接收的材料：**

1. 前端路由结构说明。
2. 模块接入示例。
3. 设计令牌 / 组件库说明（若需复用）。

**核验方法：**

- 确认嵌入后不出现二次登录。
- 确认 Social 页面可获得 Core 的身份上下文。

**核验结果：** `NOT_VERIFIED` — 材料未收到。

---

### BL-11 部署结构与环境隔离

**需要确认：**

- Core 与 Social 的部署拓扑（独立服务 / 同进程模块）——`UNKNOWN`
- 开发 / 测试 / 生产环境边界——`UNKNOWN`
- 密钥管理与环境变量注入方式——`UNKNOWN`
- 健康检查与可观测性接入方式——`UNKNOWN`

**必须接收的材料：**

1. 部署架构图。
2. 环境变量清单模板。
3. 日志 / 指标接入说明。

**核验方法：**

- 确认 Social 测试环境无法连接 Core 生产数据库。
- 确认密钥不进入代码库。

**核验结果：** `NOT_VERIFIED` — 材料未收到。

---

### BL-12 Core 当前收尾路线

**需要确认：**

- Phase36 / Phase37 当前状态与预计完成条件——`UNKNOWN`
- 是否因 Social 项目调整路线（PRD 明确禁止）——`UNKNOWN`
- Core 版本发布节奏与 Social 集成窗口——`UNKNOWN`

**必须接收的材料：**

1. Phase36 / Phase37 状态说明。
2. 里程碑计划。

**核验方法：**

- 确认 Core 收尾路线未被 Social 项目改变。

**核验结果：** `NOT_VERIFIED` — 材料未收到。

---

### BL-13 事件机制

**需要确认：**

- 事件总线 / Outbox 实现与发布责任——`UNKNOWN`
- 事件格式与 schema 版本管理——`UNKNOWN`
- 重复投递、顺序、幂等消费约定——`UNKNOWN`
- Social 需要的 Core 事件（访问 / 询单 / 订单 / 归因）——`UNKNOWN`

**必须接收的材料：**

1. 事件定义清单与 payload schema。
2. 发布 / 订阅 SDK 接口。

**核验方法：**

- 确认重要业务事件持久化，不仅依赖内存总线。
- 确认 Social 只接收必要事件，不读取买家敏感资料。

**核验结果：** `NOT_VERIFIED` — 材料未收到。

---

### BL-14 安全审计与版本兼容流程

**需要确认：**

- 集成前安全审计责任方与检查项——`UNKNOWN`
- API 版本兼容策略与废弃周期——`UNKNOWN`
- 契约测试执行方式——`UNKNOWN`

**必须接收的材料：**

1. 安全审计清单。
2. 版本兼容规范。

**核验方法：**

- 确认 PRD 第二十四条"独立审计通过"要求有明确执行主体。

**核验结果：** `NOT_VERIFIED` — 材料未收到。

---

## 4. 基线接收流程

```
Core 工作区产出基线材料
        │
        ▼
归档到 evidence/core-baseline/（原件 + 校验和）
        │
        ▼
逐项比对本报告 BL-01 ~ BL-14 的"必须接收的材料"
        │
        ├── 材料缺失 → 写入 GCOS_SOCIAL_GAP_REGISTER.md，保持 UNKNOWN
        │
        ▼
执行每项"核验方法"，记录原始日志到 evidence/core-baseline/
        │
        ├── 核验失败 → 保持 NOT_VERIFIED，退回 Core
        │
        ▼
回填本报告实际值 → 版本升级为 1.0 → 进入 Integration Contract 冻结评审
```

### 4.1 接收准入规则

- 只接受**可验证材料**：源码路径、接口定义、测试用例、原始日志。
- 不接受"口头确认"、"应该是这样"、"参考某某实现"作为基线。
- 任何材料如含真实密钥、Token、生产数据，必须脱敏后再归档。

### 4.2 核验证据要求

每项 BL 核验后必须留存：

1. 核验日期与执行人。
2. 使用的命令或测试方法。
3. 原始输出日志。
4. 结论：`VERIFIED` / `NOT_VERIFIED` / `PARTIALLY_VERIFIED`。

---

## 5. 基线回填模板（Core 材料到达后使用）

```markdown
### BL-XX <基线域>

- 实际值：<从 Core 真实材料填写，禁止推测>
- 证据来源：<文件路径 + 行号 / 接口文档 URL / 测试日志路径>
- 核验命令：<实际执行命令>
- 核验日期：<YYYY-MM-DD>
- 核验人：<姓名>
- 结论：VERIFIED | PARTIALLY_VERIFIED | NOT_VERIFIED
- 遗留差异：<与 Social 期望的差异，写入 GAP Register>
```

---

## 6. 结论与 Gate 判定

| Gate 条件 | 当前状态 |
|---|---|
| BL-01 ~ BL-09 全部 `VERIFIED` | ❌ 未满足（材料未收到） |
| BL-10 ~ BL-14 全部至少 `PARTIALLY_VERIFIED` | ❌ 未满足 |
| 基线原件已归档 | ❌ 未满足 |
| 核验原始日志已归档 | ❌ 未满足 |
| Gap Register 已更新 | ⚠️ 已初始化，待 Core 材料到达后更新 |
| Integration Contract 可冻结 | ❌ 不可冻结 |
| SOC-1 可启动 | ❌ 不可启动 |

**最终判定：`SOC-0_GATE_BLOCKED_BY_CORE_BASELINE`**

在 GCOS Core 工作区提供真实技术基线报告并完成核验之前，本报告保持 Draft 0.1，所有 Core 相关设计保持 `UNKNOWN`。
