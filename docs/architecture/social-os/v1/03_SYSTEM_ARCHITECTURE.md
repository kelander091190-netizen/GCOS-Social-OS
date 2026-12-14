# 03 — 总体技术架构细化（WP-C）

| 字段 | 值 |
|---|---|
| 文档编号 | SOC-0.1-ARCH-001 |
| 阶段 | SOC-0.1 |
| 依据 | Master Architecture 第 12 部分；Core 基线结论（15.1/22.1） |
| 状态 | PROPOSED — 待独立审计 |

---

## 1. 架构总原则

**独立 Social 业务系统 + 模块化单体优先 + 异步任务处理 + 平台适配器 + 契约驱动集成。**

- 初期不把每个业务域拆成微服务。
- 先形成清晰模块边界，满足条件时才拆分服务。
- 所有跨 Core 能力通过 Adapter 与明确契约，绝不直连 Core 私有数据库。

---

## 2. 为什么采用模块化单体（必须论证）

### 2.1 决策

采用**模块化单体（Modular Monolith）**作为 SOC-1 起的初始架构，API 为单一 NestJS 应用，内部按十二业务域划分模块；Worker 为独立进程但共享代码库。

### 2.2 理由

| 维度 | 模块化单体 | 过早微服务 | 结论 |
|---|---|---|---|
| 团队规模 | 单人创始团队 + AI 智能体开发 | 需要多团队运维 | 单体降低协作成本 |
| 部署调试 | 单进程、单链路追踪 | 分布式调试复杂 | 单体易于 AI 智能体定位问题 |
| 认证一致性 | 统一中间件 | 每服务重复认证 | 单体避免安全边界碎片化 |
| 数据一致性 | 单库事务 | 分布式事务复杂 | 单体简化 Outbox 与账本 |
| 运维成本 | 低 | 高（服务发现、网关、证书） | 单体适合早期 |
| 性能隔离 | 模块级 | 服务级 | 早期负载不需要服务级隔离 |

### 2.3 拆分服务的明确触发条件

只有当**至少一条**满足时，才考虑把某模块拆为独立服务：

1. **隔离需求**：媒体处理/转码占用大量 CPU/内存，影响 API 延迟 → 拆为独立 media worker service（实际 Worker 已独立进程）。
2. **负载**：某模块 QPS 持续超过单体承载能力且需要独立扩容。
3. **团队规模**：出现独立团队负责该域且需要独立发布节奏。
4. **安全合规**：某域需独立数据边界（如广告凭证、加密凭证库）达到合规要求。
5. **技术栈差异**：某域需要不同语言/运行时（如 ML 推理服务）。

拆分顺序建议：Worker 独立 → 媒体处理服务 → AI 推理服务 → 分析服务；核心业务域（Workspace/Content/Publishing）尽量保持单体。

### 2.4 模块化纪律（防止单体腐化）

- 模块间只通过**公开接口/DTO/领域事件**通信，禁止跨模块直接访问对方仓储。
- 每个模块有 `module.ts` 定义边界，导出有限接口。
- 数据库表按域前缀命名，模块不得写入非本域表。
- 依赖方向单向：上层域可依赖下层基础设施，不得反向。
- 用架构测试（如 dependency-cruiser）在 CI 中校验边界。

---

## 3. 逻辑架构

（对齐 Master Architecture 12.2）

```
                    Social Web Application (Next.js App Router)
                              |
                       Same-origin Gateway / BFF
                              |
                     Social API Application (NestJS)
                              |
       +----------------------+----------------------+
       |                      |                      |
   Domain Modules         Integration Layer       Admin Layer
   (SOC-01..12)              |                      |
       |                      +-- GCOS Core Adapter  |
       |                      +-- Platform Adapters |
       |                      +-- AI Provider       |
       |                      +-- Website Engine    |
       |                                             |
       +----------------------+----------------------+
                              |
                       Domain Event Layer (Outbox)
                              |
                     Queue (BullMQ) / Worker Pool
                              |
       +----------------------+----------------------+
       |                      |                      |
  Media Workers         Publishing Workers      Analytics Workers
       |                      |                      |
       +----------------------+----------------------+
                              |
        +---------------------+---------------------+
        |                     |                     |
   Social Database       Object Storage         Cache
   (PostgreSQL)          (S3-compatible)        (Redis)
        |
   Audit / Metrics / Usage / Event Records
```

### 3.1 层职责

| 层 | 职责 | 禁止 |
|---|---|---|
| Web | UI、状态、权限呈现（服务端权限为准） | 不承载权威权限判断 |
| Gateway/BFF | 同源路由、Cookie 透传、聚合、鉴权转发 | 不信任客户端 tenant_id |
| API | 控制器→服务→仓储三层；DTO 校验；错误映射 | 控制器不写业务逻辑 |
| Domain Modules | 业务规则、状态机、领域事件 | 不依赖 HTTP 类型 |
| Integration Layer | Core/平台/AI/Website Adapter | 不把外部字段污染通用模型 |
| Worker Pool | 异步任务（媒体、发布、分析） | 不跨租户无上下文执行 |

---

## 4. 前后端总体结构

### 4.1 目录建议（Master Architecture 12.4）

```
social-os/
  apps/
    web/          # Next.js App Router
    api/          # NestJS
    worker/       # BullMQ workers（媒体/发布/分析/AI）
  packages/
    contracts/    # OpenAPI 类型、事件 schema、DTO
    domain/       # 领域实体、状态机、规则（纯 TS，无框架依赖）
    platform-adapters/  # YouTube/IG/FB/TikTok Adapter
    ai-adapters/        # LLM/STT/TTS/Translation/Video Adapter
    media-core/         # 上传/转码/扫描核心
    auth-adapter/       # Core Identity Adapter
    core-integration/   # Core tenant/订阅/计费/Website 契约
    observability/      # 日志/指标/追踪
    testing/            # 测试工具、Mock Provider、契约测试
  database/
    migrations/         # S0001 起独立编号
    seeds/
  docs/architecture/social-os/v1/
  infra/
    local/ deployment/ monitoring/
```

目录是目标组织形式，可按实际调整，但不改变模块边界与责任。

### 4.2 前端要点

- 主导航 13 项（Overview 至 Team & Settings），按服务端权限生成入口。
- 每个数据页面必须含 Loading / Empty / Error / Success / PermissionDenied / Stale / NotSupported 状态。
- 图表显示时间范围、来源、最后更新、指标定义、缺失状态、是否估算。
- API 错误映射为可读文案；4xx 不重试，5xx 最多 3 次；fetch 失败显示离线提示。
- 令牌不入 localStorage；依赖同源 Cookie + Core Identity Adapter（见 09）。

---

## 5. 数据库架构

- PostgreSQL，独立 Social 数据库/独立编号空间（Migration `S0001` 起）。
- 所有业务表含 workspace_id 与必要 core_tenant_id 引用。
- 多租户隔离在服务端 + 数据库层双验证（RLS 或等价策略，见 04/09）。
- 运行时数据库角色不得绕过隔离；连接池防止上下文泄漏；缺上下文 fail-closed。
- 事务：业务数据与 Outbox 事件同事务提交。
- 详见 04_DATABASE_AND_DATA_OWNERSHIP.md 与 05_SOCIAL_ERD.mmd。

---

## 6. 队列与 Worker 架构

### 6.1 队列技术

BullMQ（或等价可靠队列，基于 Redis）。Core 有 BullMQ 与 Outbox 模式，但 Social 使用**独立队列实例/独立前缀 `social:*`**，不假设复用 Core Worker（Core 基线未证明常驻 Worker 能力，见 16 Gap）。

### 6.2 任务类型

| 队列 | 任务 | 幂等 |
|---|---|---|
| `social:media` | 扫描、转码、缩略图、变体生成 | media_asset_id + 操作 |
| `social:publish` | 提交、回执、状态回查 | publish_job_id + idempotency_key |
| `social:analytics` | 指标同步、归一化 | connection_id + 周期 + metric_code |
| `social:ai` | AI 任务执行 | ai_task_id |
| `social:outbox` | 领域事件投递 | event_id |

### 6.3 任务要求

- 唯一业务 ID、幂等键、workspace_id、重试策略、最大尝试、超时、最终结果、审计事件。
- Worker 崩溃可恢复；重复消息安全处理；死信可人工处理。
- 后台任务显式建立租户/工作空间上下文，缺上下文 fail-closed。

### 6.4 重试原则（对齐 02 SOC-06）

- 明确失败可重试 → 策略重试；不可重试 → 人工。
- 超时结果未知 → 先回查；无回查能力 → UNKNOWN/ACTION_REQUIRED。
- 已发布任务禁止重复创建发布请求，除非用户明确新建操作。

---

## 7. Outbox 与事件机制

- 业务数据与 Outbox 事件在**同一数据库事务**提交。
- 事件标准字段：event_id / event_type / schema_version / occurred_at / produced_at / workspace_id / core_tenant_id(适用) / correlation_id / causation_id / payload。
- 消费者：识别重复、保存消费记录、安全重试、处理乱序、处理死信、防重复外部副作用。
- 详见 07_EVENT_CONTRACTS.md。

---

## 8. 媒体处理架构

- 分层：Ingestion → Storage → Processing → Delivery → Lifecycle → Security。
- 分片上传/断点续传/完整性校验；MIME 双重校验 + 病毒扫描。
- 私有对象存储 + 签名 URL（时效）+ 独立媒体授权模型。
- FFmpeg 转码 Worker 独立；多分辨率变体；处理任务重试与失败隔离。
- 未 CLEAN 文件不进入发布。详见 12_MEDIA_INFRASTRUCTURE_ARCHITECTURE.md。

---

## 9. AI Provider Adapter

- Provider 抽象：LLM / STT / TTS / Translation / Image Generation / Video Processing / Embedding。
- 模型选择不写死业务代码，配置化 + Adapter。
- 每任务记录 Provider/Model/输入输出/参数/预计与实际成本/耗时/状态/失败原因。
- 支持 Mock Provider 用于测试，真实 Provider 严格区分。详见 11。

---

## 10. 社交平台 Adapter

- 每平台独立 Adapter，统一接口：authorize / refreshCredential / revoke / getCapabilities / publish / getPublishStatus / fetchAnalytics / fetchEngagement / handleWebhook / validateContent。
- 以上为目标契约，不代表已存在真实接口。
- 平台特殊字段不污染通用模型；不支持能力返回明确状态（见 08）。
- Gateway 统一入口：`Social Platform Gateway → YouTube / Instagram / Facebook Pages / TikTok / Future Adapter`。

---

## 11. API Gateway

- 同源网关/BFF；Next.js 与 API 同源，规避 Core CORS 缺失风险（见 09）。
- 统一：认证、workspace 上下文、权限校验、DTO 校验、请求 ID、结构化错误、幂等、审计、分页、限流、版本。
- 前缀 `/api/v1/social/...`，详见 06_OPENAPI.yaml。

---

## 12. 缓存与对象存储

- Redis：API 缓存（带 TTL、写后失效）、会话上下文短期缓存、限流计数、BullMQ 后端。
- 对象存储：S3-compatible 私有桶，媒体文件；生命周期策略（保留/归档/删除）。
- 缓存不得作为最终持久化；所有权威数据在 PostgreSQL。

---

## 13. 日志、监控与追踪

- 结构化 JSON 日志 + 请求 ID（correlation_id）+ causation_id。
- 不记录 Token、密码、隐私数据、身份文件内容。
- 指标：API 延迟/错误率、队列积压、Worker 健康、媒体处理耗时、发布成功率/核验率、平台限流、Token 过期、同步延迟、AI 成本、存储容量、DB 连接、Outbox 积压、死信。
- Tracing 贯穿 Web → API → Worker → Adapter。
- 详见 15 测试与 18.3 备份恢复。

---

## 14. 独立开发与未来集成架构

### 14.1 开发期

- 独立工作区、独立业务数据库、独立队列/Worker、独立媒体处理、独立编号空间。
- Core 能力用 Adapter + Mock Contract；不直连/修改 Core 数据库。

### 14.2 集成期

- 前端以独立业务模块嵌入 GCOS 同一应用；同源路由或网关代理。
- 通过认证后的 Core Integration Adapter 获取用户/租户上下文。
- 后端经受控服务间认证访问 Core API（M2M 待契约，见 09/16）。
- 不依赖跨域 Cookie 直传身份；不信客户端请求头租户；不直读 Core 私有表。
- **身份能力边界（与 09 §1.1 一致）**：`gcos_session` 仅为输入参考，Social 无现成验证能力；Core 无已确认 M2M/Token 验证 API；禁止解码/伪造/假定 Session 为 JWT；开发期使用带测试标记的 `MockIdentityAdapter`，真实集成须正式 Core 契约确认。

### 14.3 Core 集成五项风险（Master Architecture 22.1，进入 16 Gap）

| # | 风险 | 架构应对 |
|---|---|---|
| 1 | Core 无正式 M2M/Token 验证 API | Core Identity Adapter + 待集成契约，禁止伪造 |
| 2 | Core tenant_id ≠ merchant_id，CHAR(26) ULID | 独立引用，不假设相等 |
| 3 | RBAC 静态能力矩阵，动态 Social 权限未验证 | Social 自有权限层 + 双轨校验，标 Gap |
| 4 | Core 文件下载授权绑定商品 | 独立媒体授权模型（SOC-05） |
| 5 | Core 无正式套餐目录/计费 | Social 仅计量，收费走 Core 契约，标 Gap |

---

## 15. 架构决策摘要（详见 18）

- ADR-SOC-003 模块化单体优先。
- ADR-SOC-012 Growth Page 复用 W1/W3。
- ADR-SOC-009 API accepted ≠ verified。
- ADR-SOC-017 多租户与工作空间隔离服务端 + 数据库双验证。

---

## 16. 验收标准（架构层）

- 模块边界清晰，架构测试可校验无跨域直访。
- 拆分条件明确记录。
- 队列任务幂等、可恢复、可观测。
- Outbox 与业务同事务。
- Core 集成五项风险有架构应对并进入 Gap。
- 同源网关规避 CORS 风险。
- 不直连 Core 私有数据库。
