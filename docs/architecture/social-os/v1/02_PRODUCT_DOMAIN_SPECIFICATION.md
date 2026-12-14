# 02 — 产品需求与业务架构细化：十二业务域规格（WP-B）

| 字段 | 值 |
|---|---|
| 文档编号 | SOC-0.1-DOMAIN-001 |
| 阶段 | SOC-0.1 |
| 依据 | Master Product & Technical Architecture v1.0（第 2、3、4、7 部分） |
| 域数量 | 12（SOC-01 ～ SOC-12） |
| 状态 | PROPOSED — 架构冻结草案，待独立审计 |

---

## 0. 通用约定

每个业务域按统一 13 项规格描述：**目标 / 角色 / 用户操作 / 业务流程 / 业务规则 / 状态机 / 数据对象 / API 需求 / 事件 / 权限 / 依赖 / 异常处理 / 验收标准**。

### 0.1 全局权限命名空间

`social.<domain>.<action>`（见 18_ADR ADR-SOC 与 09 文档）。核心权限码：

| 权限码 | 含义 |
|---|---|
| `social.workspace.read` / `.manage` | 工作空间读取 / 管理 |
| `social.creator.manage` | 创作者档案管理 |
| `social.content.read` / `.create` / `.edit` / `.approve` | 内容读写与审批 |
| `social.publish.execute` | 执行发布 |
| `social.connection.manage` | 平台连接管理 |
| `social.analytics.read` | 数据分析读取 |
| `social.crm.manage` | 线索与客户管理 |
| `social.ads.read` / `.manage` / `.budget.approve` | 广告读取 / 管理 / 预算审批 |

### 0.2 全局角色（Master Architecture 2.2）

Workspace Owner · Workspace Admin · Content Manager · Publisher · Analyst · Sales/CRM Member · Ads Manager · Collaborator · Viewer · Platform Operator。

### 0.3 全局数据归属链

`Core Identity → Core tenant_id → Social Workspace → Workspace Membership → Social Permission → Resource Ownership`。不得仅依赖前端菜单隐藏。

---

## SOC-01 Workspace & Creator

### 目标
提供多工作空间经营容器，隔离品牌、创作者、成员与业务数据；一个 Core tenant 可拥有多个 Social workspace（策略允许时）。

### 角色
Workspace Owner（创建/配置/订阅）、Workspace Admin（成员与策略）、Collaborator（被分配协作）、Viewer（只读）。

### 用户操作
创建/重命名/归档工作空间；创建创作者档案与品牌档案；邀请成员、分配角色、移除成员；设置默认时区与语言；查看成员活动。

### 业务流程
`Core 身份登录 → Core tenant_id 注入 → 创建 Social Workspace → 建立 Owner Membership → 创建 Creator/Brand → 邀请成员 → 成员接受 → 分配角色`

### 业务规则
- 创作者档案 ≠ Core 商户主体；一个商户可经营多个创作者品牌。
- workspace_id 与 core_tenant_id 是不同概念，不得混用。
- 不允许客户端指定可信租户上下文。
- 成员移除后其授权上下文立即或短 TTL 内失效。

### 状态机
Workspace：`ACTIVE / SUSPENDED / ARCHIVED`
Membership：`INVITED / ACTIVE / SUSPENDED / REMOVED`
Creator/Brand：`DRAFT / ACTIVE / ARCHIVED`

### 数据对象
`social_workspace`、`social_creator_profile`、`social_brand`、`social_workspace_member`（字段见 04 文档）。

### API 需求
`GET/POST /workspaces`、`GET/PATCH/DELETE /workspaces/:id`、`GET/POST /workspaces/:id/members`、`PATCH/DELETE /workspaces/:id/members/:mid`、`GET/POST /creators`、`GET/POST /brands`。

### 事件
`social.workspace.created`、`social.workspace.member.added`、`social.workspace.member.removed`。

### 权限
创建 workspace 需 Core 有效身份；管理成员需 `social.workspace.manage`；读取需 `social.workspace.read`。

### 依赖
Core Identity Adapter、Core tenant_id、审计基础设施、Outbox。

### 异常处理
成员越权 → 403 且记录审计；重复邀请 → 409；workspace 归档后写操作 → 409。

### 验收标准
- 跨工作空间读取返回 404（不区分不存在与无权）。
- 成员角色变更在 TTL 内生效并可验证。
- 每个 workspace 必然关联一个可信 core_tenant_id 引用。

---

## SOC-02 Social Connections

### 目标
安全管理 YouTube / Instagram / Facebook Pages / TikTok 等平台授权，记录能力与权限范围，绝不泄露凭证。

### 角色
Workspace Owner / Admin（`connection.manage`）、Publisher（使用连接，不可管理凭证）、Analyst（只读状态）。

### 用户操作
发起 OAuth、查看连接列表、查看能力范围、手动同步、重新授权、解除连接、紧急禁用。

### 业务流程
`选择平台 → 生成 state（CSRF） → 跳转官方 OAuth → 回调验 state → 换取 Token → 服务端加密存储 → 读取账号资料 → 写入 granted_scopes → 探测能力矩阵 → 展示 CONNECTED`

### 业务规则
- Token 加密存储、密钥与数据库分离；任务消息只携带 connection_id。
- 平台 API 版本与能力范围必须记录。
- 连接状态：`PENDING_AUTH / CONNECTED / LIMITED / EXPIRED / REVOKED / ERROR / DISCONNECTED`。
- 禁止将 Access/Refresh Token 放在前端、日志、明文数据库或任务消息。

### 状态机
见上方连接状态；`CONNECTED → LIMITED`（权限收缩）、`→ EXPIRED`（过期）、`→ ERROR`（API 异常）、`→ REVOKED`（主动撤销）。

### 数据对象
`social_platform_connection`、`social_credential`（加密凭证库）、`social_connection_capability`、`social_connection_sync_state`。

### API 需求
`GET /connections`、`POST /connections/:platform/authorize`、`GET /connections/callback`（平台回调）、`POST /connections/:id/reauthorize`、`DELETE /connections/:id`、`POST /connections/:id/sync`、`GET /connections/:id/capabilities`。

### 事件
`social.connection.authorized`、`social.connection.revoked`、`social.connection.expired`、`social.connection.scope.changed`。

### 权限
`social.connection.manage` 管理；发布端仅按 connection_id 使用，不接触凭证。

### 依赖
平台 Adapter（第 5、8 文档）、加密服务、Webhook 验签、凭证密钥管理。

### 异常处理
state 不匹配 → 拒绝并审计；Token 刷新失败 → EXPIRED + 重新授权提示；疑似泄露 → 紧急禁用连接。

### 验收标准
- 后续任务消息中不含任何 Token 字段。
- 解除连接后凭证可验证清除，且平台侧按规则撤销。
- 平台能力矩阵可追溯来源与核验时间（见 08）。

---

## SOC-03 Content Studio

### 目标
作为创作者日常主入口，管理内容、版本、素材、审批与发布历史；内容对象与平台发布对象分离。

### 角色
Content Manager（创建/编辑）、Collaborator（协作/审批）、Publisher（排期）、Owner/Admin（策略）。

### 用户操作
创建内容、自动保存草稿、编辑版本、上传素材、打标签、建立内容系列、复制复用、提交审批、查看发布历史。

### 业务流程
`新建 → 编辑 payload → 关联素材 → 生成版本 → 平台适配（多版本） → 提交审批 → APPROVED → 进入排期`

### 业务规则
- 一份原始内容可生成多个平台专用版本；每版本独立修改/审核/排期/发布。
- 内容生命周期：`DRAFT → PROCESSING → READY → REVIEW_REQUIRED → APPROVED → SCHEDULED → PUBLISHING → PUBLISHED`。
- 失败/取消独立记录，不覆盖原始内容。

### 状态机
见上方；旁路状态 `FAILED / CANCELLED / ARCHIVED` 独立记录。

### 数据对象
`social_content`、`social_content_version`、`social_content_asset`、`social_content_series`、`social_content_tag`。

### API 需求
`GET/POST /content`、`GET/PATCH/DELETE /content/:id`、`POST /content/:id/versions`、`GET /content/:id/history`、`POST /content/:id/submit-review`、`POST /content/:id/approve`。

### 事件
`social.content.created`、`social.content.version.created`、`social.content.approved`、`social.content.archived`。

### 权限
`social.content.create/edit`；审批需 `social.content.approve`；删除需额外确认（高风险操作）。

### 依赖
SOC-05 媒体资产、SOC-04 AI 生产、SOC-06 发布、SOC-01 workspace。

### 异常处理
版本冲突 → 乐观锁 409；审批被拒 → 回 REVIEW_REQUIRED 并记录原因。

### 验收标准
- 原始内容与平台版本一一可追溯，AI 不覆盖原文（ADR-SOC-011）。
- 失败发布不改写内容主状态。

---

## SOC-04 AI Production

### 目标
核心差异化能力：AI 视频生产、语言处理、营销内容生成与质量控制，全部结果可追溯、可人工确认。

### 角色
Content Manager（发起/确认）、Owner/Admin（成本策略、Provider 配置）、Auditor（审计）。

### 用户操作
长视频拆条、生成字幕/翻译、标题文案建议、封面建议、质量检查、确认/修改/回滚 AI 结果。

### 业务流程
`原始素材 → 安全扫描 → 媒体解析 → 内容理解 → AI 生产 → 人工检查修改 → 平台适配 → 发布检查`

### 业务规则
- AI 生成默认草稿/建议，不自动对外发布。
- 每个结果记录：Provider、Model、输入引用、指令模板、参数摘要、结果版本、用户确认状态、是否人工修改。
- 未经授权不得用私有素材训练模型。
- Provider 不写死在业务代码，走 Adapter。

### 状态机
AI Task：`QUEUED / RUNNING / SUCCEEDED / FAILED / CANCELLED / NEED_REVIEW`。

### 数据对象
`social_ai_task`、`social_ai_result`、`social_ai_provider_config`、`social_ai_cost_record`。

### API 需求
`POST /ai/tasks`、`GET /ai/tasks/:id`、`POST /ai/tasks/:id/cancel`、`GET /ai/providers`、`POST /ai/tasks/:id/confirm`。

### 事件
`social.ai.task.completed`、`social.ai.task.failed`、`social.ai.cost.recorded`。

### 权限
发起需 `social.content.edit`；Provider 配置需 `social.workspace.manage`；成本阈值动作需审批。

### 依赖
AI Provider Adapter（第 11 文档）、SOC-05 媒体、成本控制（第 17 部分）。

### 异常处理
Provider 超时 → 重试/死信；成本超阈值 → 阻断并告警；结果含敏感内容 → 标记待审。

### 验收标准
- 每个 AI 结果可追溯到输入、模型、参数与人工修改。
- Mock Provider 测试与真实 Provider 严格区分标记。

---

## SOC-05 Media Infrastructure

### 目标
独立媒体基础设施（不复用 Core 商品下载授权），覆盖摄取、存储、处理、分发、生命周期与安全。

### 角色
Owner/Admin（存储策略）、Content Manager（上传/使用）、Operator（处理监控）。

### 用户操作
分片上传、断点续传、查看扫描与处理状态、选择变体、删除/归档媒体。

### 业务流程
`INITIATED → UPLOADING → UPLOADED → SCANNING → CLEAN → PROCESSING → READY → (使用/分发) → DELETED`

### 业务规则
- 上传/扫描/处理/发布异步执行，不在 HTTP 请求中同步等待转码。
- MIME 与文件类型双重校验、病毒扫描；未 CLEAN 文件不得进入发布流程。
- 私有对象存储默认；签名 URL 有时效；身份文件与普通媒体隔离。
- 状态：`INITIATED / UPLOADING / UPLOADED / SCANNING / CLEAN / PROCESSING / READY / REJECTED / FAILED / DELETED`。

### 状态机
见上方；`REJECTED`（扫描不通过）、`FAILED`（处理失败，可重试）。

### 数据对象
`social_media_asset`、`social_media_variant`、`social_media_scan_result`、`social_media_lifecycle_policy`。

### API 需求
`POST /media/init-upload`、`PUT /media/:id/chunk`、`POST /media/:id/complete`、`GET /media/:id`、`GET /media/:id/status`、`GET /media/:id/download-url`、`DELETE /media/:id`。

### 事件
`social.media.uploaded`、`social.media.scan.completed`、`social.media.processing.completed`、`social.media.deleted`。

### 权限
上传需 `social.content.edit`；下载走媒体授权模型（工作空间归属 + 扫描状态 + 时效）；删除需确认。

### 依赖
S3-compatible 对象存储、FFmpeg 处理 Worker、病毒扫描、凭证服务。

### 异常处理
上传校验失败 → REJECTED；处理失败 → FAILED 可重试；视 SSRF 风险对外部 URL 做白名单校验。

### 验收标准
- 未扫描通过文件无法获得下载签名 URL。
- 分片上传完整性可校验；断点续传可恢复。
- Core 商品下载授权不用于媒体（见 09、12、16）。

---

## SOC-06 Publishing Center

### 目标
跨平台执行引擎；每个内容版本 × 每个平台账号 × 每次任务独立记录，状态可核验。

### 角色
Publisher（`publish.execute`）、Content Manager（排期）、Owner/Admin（策略）、Analyst（只读）。

### 用户操作
格式适配、标题描述封面适配、规格检查、立即发布、定时排期、取消排期、查看回执、人工确认、重试。

### 业务流程
`PublishRequest → Validation → AdapterSubmission → ReceiptStorage → StatusReconciliation → AnalyticsBinding`

### 业务规则
- API 接受 ≠ 已发布；`PUBLISHED` 需平台成功证据；`VERIFIED` 需回查/可信回执。
- 超时先回查，不重复发布；平台无回查能力 → 保持 `UNKNOWN` 或 `ACTION_REQUIRED`。
- 多平台允许部分成功，不允许单一总状态掩盖各平台真实状态。
- 时区明确、UTC 存储、考虑夏令时。

### 状态机
`QUEUED / SUBMITTING / ACCEPTED / PUBLISHING / PUBLISHED / VERIFIED / FAILED / UNKNOWN / ACTION_REQUIRED`；取消 `CANCELLED`。

### 数据对象
`social_publish_job`、`social_publish_receipt`、`social_publish_attempt`、`social_publish_schedule`。

### API 需求
`POST /publishing/jobs`、`GET /publishing/jobs`、`GET /publishing/jobs/:id`、`POST /publishing/jobs/:id/cancel`、`POST /publishing/jobs/:id/recheck`、`GET /publishing/calendar`。

### 事件
`social.publish.queued`、`social.publish.accepted`、`social.publish.verified`、`social.publish.failed`、`social.publish.action.required`。

### 权限
`social.publish.execute`；批量发布需额外确认；高风险（对外）操作审计。

### 依赖
SOC-02 连接、SOC-03 内容版本、平台 Adapter、Outbox/Queue、SOC-05 媒体。

### 异常处理
明确可重试失败 → 策略重试；不可重试 → 人工；超时 → 回查；重复消费 → 幂等键防重复发布。

### 验收标准
- 三平台部分成功呈现为三个独立任务，不合并。
- `UNKNOWN` 状态不会被误标为成功；超时不产生重复内容。

---

## SOC-07 Engagement Center

### 目标
在平台官方 API 允许范围内管理互动；不支持的能力提供合法替代流程，绝不伪装。

### 角色
Content Manager / Sales CRM Member（处理互动）、Viewer（只读）、Owner（策略）。

### 用户操作
读取评论、回复、记录提及、手动录入互动、CSV 导入、跳转官方 App、创建线索。

### 业务流程
`Webhook/同步 → 验签与去重 → 归属 workspace/connection → 入 Inbox → 人工处理 → 回复或转线索 → 状态更新`

### 业务规则
- 平台能力按平台+API 版本区分（见 08）。
- 不开放私信的平台显示 `MANUAL_REQUIRED` / `UNAVAILABLE`，提供官方 App 入口。
- 人工记录标记来源 `MANUAL`，不伪装成官方 API 数据。
- 状态：`NEW / ACKNOWLEDGED / IN_PROGRESS / REPLIED / CONVERTED / IGNORED / CLOSED`。

### 状态机
见上方。

### 数据对象
`social_engagement_event`、`social_engagement_reply`、`social_engagement_task`、`social_engagement_manual_record`。

### API 需求
`GET /engagement`、`GET /engagement/:id`、`POST /engagement/:id/reply`、`POST /engagement/manual`、`POST /engagement/import`、`POST /engagement/:id/convert-to-lead`。

### 事件
`social.engagement.received`、`social.engagement.replied`、`social.engagement.converted`。

### 权限
回复需 `social.content.edit` 或专门权限；对外回复属高风险操作需审计；平台不支持时禁用回复按钮（服务端也要拒绝）。

### 依赖
平台 Adapter、Webhook 验签、SOC-10 CRM、SOC-08 分析。

### 异常处理
重复 Webhook → 幂等去重；平台无回复权限 → 明确提示；超时间窗 → 提示官方 App。

### 验收标准
- 不支持私讯的平台无任何伪装功能。
- 人工记录来源可辨；重复 Webhook 不产生重复互动。

---

## SOC-08 Analytics & Attribution

### 目标
四类数据源（平台、GCOS 自有、客户订单、AI 派生）分开呈现，指标有来源、口径与可信度。

### 角色
Analyst（`analytics.read`）、Owner/Admin（口径配置）、Ads Manager（广告表现）。

### 用户操作
查看内容/账号/系列表现、流量来源、CTA 点击、询单线索、商品访问、订单转化、广告表现、归因结果。

### 业务流程
`同步任务 → 检查授权与配额 → 请求平台 → 归一化 → 保存快照（含口径版本） → 展示（标注来源与更新时间）`

### 业务规则
- 不同来源分开显示，不把 GCOS 页面访问当平台播放量。
- 指标定义含 metric_code/name/来源/公式/粒度/币种/时区/窗口/是否估算/口径版本。
- 数据状态：`FRESH / DELAYED / STALE / PARTIAL / UNAVAILABLE`，延迟数据不得标实时。
- 归因模型：First-touch / Last-touch / Linear / Position-based / Unattributed；默认可解释规则，AI 估算不作财务事实。

### 状态机
同步任务：`SCHEDULED / RUNNING / SUCCEEDED / FAILED / PARTIAL`；数据新鲜度见上。

### 数据对象
`social_metric_definition`、`social_metric_snapshot`、`social_account_daily_metric`、`social_content_metric`、`social_attribution_result`。

### API 需求
`GET /analytics/content`、`GET /analytics/accounts`、`GET /analytics/metrics/:code`、`GET /analytics/attribution`、`POST /analytics/sync`、`GET /analytics/freshness`。

### 事件
`social.analytics.snapshot.created`、`social.analytics.sync.failed`、`social.attribution.computed`。

### 权限
`social.analytics.read`；口径配置需 workspace.manage；订单数据仅引用 Core 汇总。

### 依赖
平台 Adapter、Commerce Core 事件、SOC-09 触达点、SOC-11 广告数据、指标定义库。

### 异常处理
同步失败 → 保留最后快照并标 STALE；口径变化 → 版本升级并保留历史；配额耗尽 → 限流退避。

### 验收标准
- 图表显示时间范围、来源、最后更新、指标定义、缺失状态、是否估算。
- 不同定义指标不被直接相加为统一数值。

---

## SOC-09 Creator Growth Page

### 目标
创作者自有商业入口；复用 GCOS W1/W3 Website Engine，不另建网站系统。

### 角色
Owner/Admin（页面配置）、Content Manager（内容绑定）、Analyst（访问数据）。

### 用户操作
选模板、配品牌主题、绑定内容/商品/服务/预约/询单、配置 CTA、多语言 SEO、查看访问与转化、Cookie 同意设置。

### 业务流程
`选择模板 → 配置模块 → 动态绑定 → 版本保存 → 通过 Website Engine 发布 → 追踪注入 → 访问与转化事件`

### 业务规则
- 页面结构：Hero / About / Featured Content / Series / Products / Courses / Services / Booking / Inquiry / Testimonials / Social Links / Contact / Legal。
- 发布走 Website Engine 版本/发布体系，Social 不建第二套 Page/Block/Renderer/Release。
- W1/W3 未确认支持的动态绑定列集成契约与适配任务。
- 追踪事件：page_view / content_view / CTA_click / product_view / booking_start / inquiry_submit / checkout_start / purchase_confirmed。

### 状态机
Page：`DRAFT / REVIEW / PUBLISHED / ARCHIVED`（由 Website Engine 权威）。

### 数据对象
`social_growth_page`（引用 W1/W3 page_reference）、`social_growth_touchpoint`、`social_growth_page_binding`。

### API 需求
`GET/POST /growth-pages`、`PATCH /growth-pages/:id`、`POST /growth-pages/:id/publish`（代理 Website Engine）、`GET /growth-pages/:id/analytics`、`POST /growth-pages/:id/binding`。

### 事件
`social.growth.touchpoint.recorded`、`social.growth.page.published`、`social.growth.inquiry.submitted`。

### 权限
页面配置需 `social.workspace.manage`；发布遵循 Website Engine 权限；追踪遵守同意状态。

### 依赖
Website Engine（W1/W3）契约、Commerce Core（商品引用）、SOC-03/08/10。

### 异常处理
W1/W3 不支持的能力 → 标 `BLOCKED_EXTERNAL` + 适配任务；模拟页面发布不得宣称为 Core 集成。

### 验收标准
- Social 内无第二套 Page/Block/Renderer/Release 内核。
- 动态绑定契约有明确条目与状态。

---

## SOC-10 CRM & Opportunities

### 目标
管理内容与推广带来的线索与客户关系；不自建资金账户或支付体系。

### 角色
Sales/CRM Member（`crm.manage`）、Owner/Admin、Analyst（只读）。

### 用户操作
询单收集、客户资料、标签分组、跟进任务、预约、商业合作、线索分配、机会阶段、来源追踪。

### 业务流程
`内容触点 → Growth Page 访问 → CTA → 询单/预约 → Lead 创建 → 跟进 → Opportunity → Commerce 订单 → 交付/复购`

### 业务规则
- 核心对象：Lead / Contact / Company / Opportunity / Activity / Appointment / Inquiry / Source。
- Lead 生命周期：`NEW → QUALIFIED → CONTACTED → ENGAGED → CONVERTED`；结束态 `DISQUALIFIED / LOST / ARCHIVED`。
- 状态变更记录操作者、时间、原因、来源。
- 一个线索可关联多个触点；一个订单按确定规则生成归因结果。

### 状态机
见上方 Lead 生命周期；Opportunity：`OPEN / NEGOTIATION / WON / LOST`。

### 数据对象
`social_lead`、`social_contact`、`social_company`、`social_opportunity`、`social_activity`、`social_appointment`、`social_inquiry`。

### API 需求
`GET/POST /leads`、`PATCH /leads/:id`、`POST /leads/:id/qualify`、`GET/POST /opportunities`、`POST /opportunities/:id/convert`、`GET /leads/:id/touchpoints`。

### 事件
`social.lead.created`、`social.lead.qualified`、`social.opportunity.converted`、`social.inquiry.received`。

### 权限
`social.crm.manage`；导出客户数据属高风险操作需审计；隐私数据处理遵守 10 文档。

### 依赖
SOC-09 触达点、SOC-07 互动转化、SOC-08 归因、Commerce Core（订单引用）。

### 异常处理
重复线索 → 合并/去重策略；隐私删除请求 → 按保留策略处理；无来源触点 → Unattributed。

### 验收标准
- 线索来源可追溯到触点；CRM 无支付/钱包功能。
- 客户数据导出有审计与二次确认。

---

## SOC-11 Global Ads

### 目标
正式纳入架构的广告域：账户、活动、预算、花费与归因；按平台能力与授权分阶段实施。

### 角色
Ads Manager（`ads.manage`）、Owner/Admin（`ads.budget.approve`）、Analyst（`ads.read`）。

### 用户操作
连接广告账户、能力检查、创建活动草稿、审阅、授权、平台提交、表现同步、归因、内容与广告关联。

### 业务流程
`Account Connection → Capability Check → Campaign Draft → Review → User Authorization → Platform Submission → Performance Sync → Attribution`

### 业务规则
- 预算必须有币种；预算≠实际花费；GCOS 服务费≠广告支出。
- 超阈值二次确认；自动调预算需上限、审批与审计。
- GCOS 不持有商户广告资金；真实支付由广告平台/授权支付路径承担。
- 必须区分平台实际花费、GCOS 服务费、AI 成本、存储处理成本、第三方费用。

### 状态机
Campaign：`DRAFT / REVIEW / AUTHORIZED / SUBMITTED / ACTIVE / PAUSED / ENDED / REJECTED`。

### 数据对象
`social_ad_account`、`social_ad_campaign`、`social_ad_group`、`social_ad_creative`、`social_ad_metric_snapshot`、`social_ad_budget_change`。

### API 需求
`GET/POST /ads/accounts`、`GET/POST /ads/campaigns`、`PATCH /ads/campaigns/:id`、`POST /ads/campaigns/:id/submit`、`POST /ads/campaigns/:id/budget`、`GET /ads/reports`。

### 事件
`social.ads.campaign.synced`、`social.ads.budget.changed`、`social.ads.spend.recorded`。

### 权限
`social.ads.read/manage`；`social.ads.budget.approve` 用于预算阈值；投放启动需明确授权。

### 依赖
平台 Ads API（能力受限）、SOC-02 连接引用、SOC-08 归因、SOC-03 素材。

### 异常处理
平台未开放 → UNAVAILABLE/MANUAL_REQUIRED；预算异常 → 阻断告警；未授权 → 拒绝投放。

### 验收标准
- 无任何真实资金操作；未获平台审核的能力标 NOT_APPROVED（见 08）。
- 预算、实际花费、服务费三类数值分离存储与展示。

---

## SOC-12 Growth Intelligence

### 目标
AI 创作者经营顾问：基于事实数据给出有依据、可执行、可追踪的增长建议。

### 角色
Owner/Admin（策略）、Analyst（查看/采纳）、所有角色（接收建议）。

### 用户操作
查看内容/平台/转化/广告/商业化建议、采纳/忽略、生成任务、查看采纳后效果。

### 业务流程
`数据汇总 → 数据分析 → 策略生成 → 结果回收（采纳与否及效果）`

### 业务规则
- 建议必须含：数据依据、统计时间范围、数据来源、样本量、置信度、推断说明、建议动作、预期影响、风险限制。
- 不把相关性表述为因果；不把估算说成平台官方数据。
- 建议可生成任务，但不绕过授权自动执行高风险动作。

### 状态机
Recommendation：`GENERATED / ACCEPTED / REJECTED / EXECUTED / EXPIRED`；Experiment：`DRAFT / RUNNING / ANALYZED / CLOSED`。

### 数据对象
`social_growth_recommendation`、`social_growth_experiment`、`social_growth_advice_feedback`。

### API 需求
`GET /insights/recommendations`、`POST /insights/recommendations/:id/accept`、`POST /insights/recommendations/:id/reject`、`GET /insights/experiments`、`POST /insights/experiments`。

### 事件
`social.growth.recommendation.generated`、`social.growth.recommendation.accepted`、`social.growth.experiment.closed`。

### 权限
读取继承各域读权限；生成任务需对应域写权限；高风险动作需审批。

### 依赖
SOC-08 分析、SOC-04 AI Provider、全部业务域数据、SOC-01 workspace。

### 异常处理
样本量不足 → 标注低置信度不生成强建议；数据源 STALE → 建议标注数据过期；因果误用 → 质量控制拦截。

### 验收标准
- 每条建议可追溯到数据来源与统计窗口；AI 估算明确标记。
- 无未经授权自动执行的增长动作。

---

## 附：域依赖矩阵

| 域 | 主要依赖 |
|---|---|
| SOC-01 | Core Identity / tenant_id |
| SOC-02 | 平台 Adapter / 加密服务 |
| SOC-03 | SOC-01/04/05/06 |
| SOC-04 | AI Adapter / SOC-05 |
| SOC-05 | 对象存储 / Worker / 扫描 |
| SOC-06 | SOC-02/03/05 / 平台 Adapter / Queue |
| SOC-07 | 平台 Adapter / SOC-08/10 |
| SOC-08 | 平台 Adapter / Commerce Core / SOC-09/11 |
| SOC-09 | Website Engine / Commerce Core / SOC-03/08/10 |
| SOC-10 | SOC-07/08/09 / Commerce Core |
| SOC-11 | 平台 Ads API / SOC-02/03/08 |
| SOC-12 | 全域数据 / SOC-04/08 |

> 所有域共享：身份引用、工作空间上下文、审计、事件、任务调度、计量、数据治理（见 03 系统架构）。
