# 09 — 安全、身份与权限架构（WP-F）

| 字段 | 值 |
|---|---|
| 文档编号 | SOC-0.1-SEC-001 |
| 阶段 | SOC-0.1 |
| 状态 | PROPOSED — 待独立审计 |
| 依据 | Master Architecture 第 15 部分；Core 基线结论（15.1/22.1） |

---

## 1. 身份原则

- **Social 不建立第二套用户认证系统。** 未来集成以 Core 身份为权威来源。
- 当前 Core 基线结论（引用，非本次扫描）：
  - 有 `gcos_session` 不透明会话 Cookie 与 `/auth/me`。
  - **无正式服务间认证（M2M）与 Token 验证端点。**
  - SessionGuard 验证逻辑未形成可供独立服务直接调用的验证 API。
- 因此必须设计 **Core Identity Adapter**，禁止 Social 独立读取 Core 私有数据库绕过身份边界。

### 1.1 Core 身份验证能力边界（明确声明，全文档一致）

1. `gcos_session` 是 Core 现有会话机制的**输入参考**，不代表 Social 已有验证能力；Social 侧不存在可直接调用的验证实现。
2. Core **尚无已确认的独立 M2M / Token 验证 API**。任何"服务间已可验证"的说法均为未证实假设。
3. Social **不得自行解码、伪造或假定 Core Session 是 JWT**。Core 会话为不透明 Cookie，内部结构未确认，禁止按 JWT 解析。
4. Cookie 验证只能作为**未来集成目标**，不得在代码中直接实现为真实 Core API 调用；当前仅可通过 Adapter 接口占位。
5. 开发阶段使用 `MockIdentityAdapter`（明确标注），所有身份判定来自该 Mock，不接触 Core 生产会话。
6. Mock 用户、租户、角色、权限必须带**明显的测试环境标记**（如 `mock_` 前缀、`env=TEST` 声明、响应头 `X-Mock-Identity: true`），禁止与真实身份混淆或进入生产路径。

以上边界在 `03_SYSTEM_ARCHITECTURE.md`、`06_OPENAPI.yaml`（`securitySchemes.coreSessionCookie` 与 `AWAITING_INTEGRATION_CONTRACT`）、`docs/02-contracts/GCOS_SOCIAL_INTEGRATION_CONTRACT.md` 中保持一致。真实集成须经正式 Core 契约确认后方可解除。

---

## 2. Core Identity Adapter 契约（待集成，不得虚构现成接口）

正式契约至少需要：

| 能力 | 说明 | 状态 |
|---|---|---|
| 验证会话或身份凭证 | 校验 gcos_session / 未来 M2M | AWAITING_INTEGRATION_CONTRACT |
| 返回可信 user_id | Core user_id 引用 | 同上 |
| 返回可信 tenant_id | CHAR(26) ULID | 同上 |
| 返回会话状态 | 有效/过期/撤销 | 同上 |
| 返回必要 Core 权限上下文 | 静态能力矩阵结果 | 同上 |
| 处理会话撤销 | 短 TTL 缓存失效 | 同上 |
| 处理过期 | 401 映射 | 同上 |
| 记录调用方身份 | 审计 | 同上 |

### 2.1 降级与隔离

- 开发期使用 `MockIdentityAdapter`（明确标注、带测试环境标记，见 §1.1 第 6 条），不连接 Core 生产。
- 集成期通过认证后的网关/服务间契约，不依赖跨域 Cookie 直传身份。
- 不从客户端请求头信任租户身份；`tenant_id` 只能由可信身份上下文注入。
- 任何将 Mock 身份用于生产路径、或把 Mock 结果表述为真实 Core 验证的做法均被禁止。

---

## 3. 权限架构

### 3.1 权威链

`Core Identity → Core tenant_id → Social Workspace Membership → Social Permission → Resource Ownership`

- Core 管身份与商户级基础权限；Social 管 Social 域内资源与业务权限。
- **不得把 Social 权限伪装成 Core 平台管理员权限。**

### 3.2 Social 权限命名空间

| 权限码 | 含义 |
|---|---|
| `social.workspace.read` / `.manage` | 工作空间 |
| `social.creator.manage` | 创作者档案 |
| `social.content.read` / `.create` / `.edit` / `.approve` | 内容 |
| `social.publish.execute` | 发布执行 |
| `social.connection.manage` | 平台连接 |
| `social.analytics.read` | 分析 |
| `social.crm.manage` | 线索客户 |
| `social.ads.read` / `.manage` / `.budget.approve` | 广告 |

### 3.3 校验顺序（中间件顺序）

1. 认证（Identity Adapter 验证会话）。
2. 会话状态（过期/撤销 → 401）。
3. 注入可信 user_id / tenant_id（不可来自客户端）。
4. Workspace 归属校验（成员资格）。
5. Social 权限校验（`social.*`）。
6. 资源归属校验（资源属于该 workspace）。
7. 业务处理器。
8. 高风险操作二次校验（见第 5 节）。

> 权限不能仅依赖前端菜单隐藏；服务端每个端点强制校验。

---

## 4. 租户与多工作空间隔离

- `core_tenant_id`（CHAR(26) ULID）为 Core 权威；`workspace_id` 为 Social 自有，二者不同概念。
- 一个 Core tenant 可拥有多个 Social workspace（策略允许时）。
- 所有业务表含 workspace_id，需要时含 core_tenant_id（见 04）。
- RLS / 等价数据库策略：每事务设置可信上下文；连接池防泄漏；缺上下文 fail-closed；运行时角色不得绕过；后台任务显式受限身份；跨租户/跨工作空间读写均失败（测试见 15）。
- **不得假设 merchant_id == tenant_id。**

---

## 5. 高风险操作（额外保护）

| 操作 | 保护 |
|---|---|
| 社交账号授权/解除 | 二次确认 + 审计 + rate limit |
| Token 更换 | 审计 + 凭证密钥轮换 |
| 批量发布 | 二次确认 + 审计 |
| 对外回复 | 权限 + 审计 |
| 删除内容 | 二次确认 + 审计 |
| 广告预算修改 | `ads.budget.approve` + 阈值二次确认 + 审计 |
| 广告投放启动 | 明确授权 + 审计 |
| 导出客户数据 | 二次确认 + 审计 + 脱敏 |
| 成员权限提升 | Owner 权限 + 审计 |
| 敏感数据下载 | 限时签名 URL + 审计 |

使用二次确认、必要的 Step-up 认证契约、审计记录、速率限制。

---

## 6. 凭证与 Token 安全

- 服务端加密存储；**密钥与数据库分离**（KMS / 环境变量注入，不进代码库）。
- 任务消息只携带 connection_id，不携带 Token。
- 调用平台 API 时由服务端凭证服务解密。
- Token 不写入普通日志、不返回前端、不入 URL 参数、不入 localStorage。
- 轮换、撤销、过期、权限变化有审计。
- 解除连接后按平台规则撤销并清理凭证。
- 疑似泄露支持紧急禁用连接。
- 详见 08 平台能力矩阵与 04 凭证表。

---

## 7. 媒体授权模型（独立于 Core 商品下载）

Core 文件下载授权强绑定商品关系，**不能直接用于 Social 媒体下载**。Social 独立模型需检查：

1. 资源归属（workspace_id）。
2. 工作空间权限。
3. 扫描状态（CLEAN）。
4. 处理状态（READY）。
5. 下载时效（签名 URL）。
6. 防盗链策略（适用时）。
7. 私有桶默认。
8. 删除与撤销策略。

身份文件（如 KYC）与普通媒体继续完全隔离。

---

## 8. Webhook 安全

- 验证平台签名（HMAC）；验证时间戳防重放。
- 幂等去重（platform external event id）。
- 按平台账号映射解析 workspace_id（Webhook 不自动获得全租户访问权）。
- 验签失败记录并隔离。
- 详见 07 事件契约。

---

## 9. 通用安全基线

- HTTPS。
- CSRF 防护（Cookie 会话 + SameSite + 状态校验）。
- XSS 防护（输出编码 + CSP）。
- SSRF 防护（外部 URL 白名单，媒体 URL 拉取场景）。
- 文件上传安全（MIME 双重校验、扫描、隔离）。
- API 限流。
- 敏感数据脱敏。
- 审计日志（不可篡改）。
- 密钥轮换。
- 备份与恢复演练（见 15）。
- 依赖漏洞扫描。
- 安全事件响应流程。

---

## 10. 审计内容

- 认证与会话事件。
- 权限与成员变更。
- 高风险操作（第 5 节）。
- 凭证轮换/撤销。
- 数据导出/删除。
- 平台授权变更。
- 广告预算与投放。
- 记录 actor / action / resource / workspace_id / occurred_at / source。

---

## 11. 集成风险（进入 16 Gap）

| # | 风险 | 处理 |
|---|---|---|
| 1 | Core 无 M2M/Token 验证 API | Identity Adapter + 待集成契约，禁止伪造 |
| 2 | RBAC 静态矩阵，动态 Social 权限未验证 | Social 自有权限 + 双轨校验，标 Gap |
| 3 | 前端同源 Cookie 模式，跨域前端不可直接用 | 同源网关/BFF |
| 4 | Core 商品下载授权不适用于媒体 | 独立媒体授权模型 |

---

## 12. 验收标准

- 身份走 Core Identity Adapter，无第二套认证。
- 权限链完整，服务端强制校验。
- 跨租户/跨工作空间访问失败。
- Token 不出现在前端/日志/任务消息/URL。
- 媒体授权独立于 Core 商品下载。
- Webhook 验签与重放保护生效。
- 高风险操作有二次确认与审计。
- Core 未提供的能力标记待集成契约，不虚构。
