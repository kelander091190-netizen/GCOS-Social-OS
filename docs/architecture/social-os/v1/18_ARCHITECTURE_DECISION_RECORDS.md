# 18 — 架构决策记录（ADR）

| 字段 | 值 |
|---|---|
| 文档编号 | SOC-0.1-ADR-001 |
| 阶段 | SOC-0.1 |
| 状态 | 默认约束，待独立审计确认 |
| 基础 | Master Architecture 第 21 部分 ADR-SOC-001~018 + 本次细化决策 |

---

## ADR-SOC-001 Social 是完整 Creator Growth OS
- 状态：ACCEPTED（来自 Master Architecture）
- 决策：Social 不是单纯发布工具，覆盖十二业务域完整闭环。
- 理由：产品使命要求连接内容、流量、客户、商业与增长。

## ADR-SOC-002 独立工作区开发，独立编号空间
- 状态：ACCEPTED
- 决策：独立仓库、独立数据库、Migration `S0001`、API `/api/v1/social/*`、事件 `social.*`、队列 `social:*`。
- 理由：隔离开发，避免与 Core 冲突。

## ADR-SOC-003 模块化单体优先，不为微服务而微服务
- 状态：ACCEPTED（本次强化论证，见 03）
- 决策：初始模块化单体；Worker 独立进程；满足明确条件才拆服务。
- 理由：单人团队 + AI 开发，过早微服务增加部署/调试/一致性成本。

## ADR-SOC-004 Social 拥有自己的业务数据，不复制 Core 身份和支付数据
- 状态：ACCEPTED
- 决策：社交业务数据 Social 权威；身份/支付/订单仅引用。
- 理由：避免双重权威与数据冲突。

## ADR-SOC-005 Core 身份和租户为权威来源
- 状态：ACCEPTED
- 决策：Social 经 Adapter 消费 Core 身份/tenant_id，不建第二套认证。
- 理由：统一身份体系，Core-compatible 原则。

## ADR-SOC-006 不直接依赖 Core 私有数据库
- 状态：ACCEPTED
- 决策：所有 Core 能力经 Adapter/契约。
- 理由：身份边界与安全。

## ADR-SOC-007 平台 API 采用独立 Adapter
- 状态：ACCEPTED
- 决策：每平台独立 Adapter，统一接口，平台特殊字段不污染通用模型。
- 理由：平台差异大，隔离变更。

## ADR-SOC-008 发布任务按平台独立记录和核验
- 状态：ACCEPTED
- 决策：每内容版本 × 每连接 × 每次任务独立记录。
- 理由：支持部分成功与独立追踪。

## ADR-SOC-009 API accepted 不等于 verified
- 状态：ACCEPTED
- 决策：ACCEPTED ≠ PUBLISHED；PUBLISHED 需成功证据；VERIFIED 需回查/可信回执；超时先回查不重发。
- 理由：防止误报成功与重复发布。

## ADR-SOC-010 平台能力不足时采用合法替代流程
- 状态：ACCEPTED
- 决策：MANUAL_REQUIRED / UNAVAILABLE + 官方 App 入口 + 人工记录，不伪装、不绕过。
- 理由：API-compliant 原则。

## ADR-SOC-011 AI 生成结果必须可追踪和可回滚
- 状态：ACCEPTED
- 决策：记录 provider/model/输入/参数/版本/确认；默认草稿；不覆盖原文；人工修改可回滚。
- 理由：可追溯与人工控制。

## ADR-SOC-012 Growth Page 复用 W1/W3，不另建网站引擎
- 状态：ACCEPTED
- 决策：使用 Website Engine 的 Page/Block/Version/Release/Publish；Social 只做绑定与追踪。
- 理由：避免第二套内核。

## ADR-SOC-013 商品、订单、支付和交付由 Commerce Core 负责
- 状态：ACCEPTED
- 决策：Social 保存引用，不生成支付事实。
- 理由：Core-compatible。

## ADR-SOC-014 Social 不建立钱包、资金托管和提现体系
- 状态：ACCEPTED
- 决策：收费走 Core/Payment Core；Social 只计量。
- 理由：合规与资金安全。

## ADR-SOC-015 广告预算、实际花费和 GCOS 服务费分离
- 状态：ACCEPTED
- 决策：三类费用独立记录；预算带币种；变更需审批与审计；不持有广告资金。
- 理由：财务清晰与安全。

## ADR-SOC-016 所有指标必须有来源和计算口径
- 状态：ACCEPTED
- 决策：metric_definition + 来源标签 + 口径版本；不同平台口径不相加；延迟不标实时。
- 理由：Data-trustworthy 原则。

## ADR-SOC-017 多租户和工作空间隔离必须在服务端及数据库层验证
- 状态：ACCEPTED
- 决策：tenant_id 来自可信上下文；RLS/fail-closed；连接池防泄漏；后台任务显式上下文。
- 理由：Fail-closed 与租户安全。

## ADR-SOC-018 未经授权不进行生产外部操作
- 状态：ACCEPTED
- 决策：不连生产库、不执行生产 Migration、不用真实 Token、不真实投放/资金、不绕过审核。
- 理由：安全与合规红线。

---

## 本次 SOC-0.1 新增决策

### ADR-SOC-019 四层来源标签与口径版本统一落地
- 状态：PROPOSED
- 决策：在 `social_metric_snapshot` 与事件 payload 中统一使用 OFFICIAL_API/OFFICIAL_WEBHOOK/GCOS_OWN/MANUAL/IMPORTED/AI_DERIVED/ESTIMATED 来源标签与 definition_version。
- 理由：保证 7.4 数据来源要求可追溯、可验证。

### ADR-SOC-020 凭证独立加密库与密钥分离
- 状态：PROPOSED
- 决策：Token 存入独立 `social_credential` 加密表，密钥通过 KMS/环境变量注入，与数据库分离。
- 理由：满足 5.4 Token 安全；任务消息只带 connection_id。

### ADR-SOC-021 同源网关/BFF 规避 Core CORS 缺失
- 状态：PROPOSED
- 决策：Web 与 API 同源，经网关代理；不依赖跨域 Cookie。
- 理由：应对 Core CORS 缺口（GAP-003）。

### ADR-SOC-022 归因默认可解释规则，AI 估算隔离
- 状态：PROPOSED
- 决策：默认 First/Last/Linear/Position/Unattributed 规则；AI 估算标 ESTIMATED，不作财务事实。
- 理由：避免相关当因果、估算当事实。

### ADR-SOC-023 SOC-1 能力三分闸门（审计修复 P1-01）
- 状态：ACCEPTED
- 决策：能力分 A 可独立开发（Mock-only）/ B 等待 Core 契约（仅 Mock Adapter）/ C 等待外部审核（闸门保持）；A 类与 B 类接口定义可在授权后独立推进，真实 Core 集成与 C 类受各自 Gate 限制。
- 理由：统一四份文档的准入表述，避免"NOT_AUTHORIZED"与"CRITICAL 不阻断"的语义冲突。本决策不授予 SOC-1 启动权限。
- 影响：17 任务书 §13、16 Gap §8、04-gates Gap §9、FINAL §6。

### ADR-SOC-024 Core 身份仅输入参考，禁止解码/伪造/假定 JWT（审计修复 P1-03）
- 状态：ACCEPTED
- 决策：`gcos_session` 仅为输入参考；Core 无已确认 M2M/Token 验证 API；禁止解码/伪造/假定 Session 为 JWT；开发期用带测试标记的 MockIdentityAdapter；真实集成须正式 Core 契约。
- 理由：防止把未验证的 Core 能力当作现成接口，避免身份边界被 Mock 结果污染。
- 影响：09 §1.1、03 §14.2、06 securitySchemes、Integration Contract C-01。

### ADR-SOC-025 官方证据四级分级，搜索摘要非原文核验（审计修复 P2-03）
- 状态：ACCEPTED
- 决策：证据分 OFFICIAL_PRIMARY_SOURCE_VERIFIED / OFFICIAL_REFERENCE_INDEXED / SEARCH_RESULT_ONLY / NOT_VERIFIED；搜索引擎摘要统一降为 SEARCH_RESULT_ONLY，不作官方原文核验证据；文档存在 ≠ 应用已获权限。
- 理由：ChatGPT 审计指出搜索引擎摘要不应冒充官方原文核验。本环境官方直连不可用，PRIMARY 为 0 项。
- 影响：OFFICIAL_API_EVIDENCE.md、08 平台能力矩阵。

### ADR-SOC-026 内部工作日志不进入公开仓库（审计修复 P2-04）
- 状态：ACCEPTED
- 决策：`.workbuddy/memory/` 加入 .gitignore 并从远程分支删除已上传日志；建立密钥/凭证/日志的忽略规则；历史残留风险在审计报告如实披露。
- 理由：工作日志含本地路径与内部执行细节，不应公开；最小披露原则。
- 影响：.gitignore、远程分支文件删除、审计报告风险披露。

### ADR-SOC-027 幂等策略三态化为唯一权威规则（最终修复 P0-02）
- 状态：ACCEPTED
- 决策：写操作幂等策略统一为 REQUIRED / OPTIONAL / NONE 三态，唯一权威定义置于 `06_OPENAPI.yaml` 的 `info.x-idempotency-policy`；REQUIRED 操作在参数层强制 `IdempotencyKeyRequired`（required: true），OPTIONAL 用 `IdempotencyKey`，NONE 不接受幂等键；明确作用域 `(workspaceId, operationId, key)`、24h TTL、重放/并发/同键异 payload 行为。发布/媒体上传/广告预算按高副作用语义检查。
- 理由：原全局参数 `required:false` 与 operation-level `x-idempotency: required` 冲突， ChatGPT 独立审计指出。不得仅改标记不检查真实语义。
- 影响：06 OPENAPI（29 写操作幂等参数一致性 29/29）。

### ADR-SOC-028 DELETE 不制造空请求体，错误响应统一 envelope（最终修复 P0-01/P0-03）
- 状态：ACCEPTED
- 决策：`revokeConnection` 的 DELETE 删除无 content/schema 的空 requestBody，改用 `x-request-body: none` 扩展 + path 参数定位；所有非 2xx 使用统一 `ApiError` envelope，`request_id` 由响应头 `X-Request-Id` 与 body `trace_id` 双通道携带；错误组件按业务语义引用（400/401/403/404/409/422/429/500/501/503），不机械添加；未被引用的 StaleData 组件移除；认证/权限/租户隔离错误不混淆。
- 理由：空 requestBody 导致 OpenAPI 3.0.3 规范校验失败；错误响应分散且描述混淆（400 曾写"或无权限"）。
- 影响：06 OPENAPI（DELETE 修复、10 个错误组件均被实际引用、ApiError 增强）。

### ADR-SOC-029 官方证据四级制彻底替换旧 A/B/C（最终修复 P2-02）
- 状态：ACCEPTED
- 决策：08 平台能力矩阵正文中的"证据等级 A/B/C"表述全部替换为四级制（`SEARCH_RESULT_ONLY` 等）；旧 A/B/C 仅在历史映射说明中出现、不作权威等级；`OFFICIAL_PRIMARY_SOURCE_VERIFIED=0` 保持不变，不因搜索结果升级。
- 理由：任务书要求不允许继续将旧 A/B/C 作为权威等级；搜索摘要不等于官方原文核验，官方文档存在 ≠ 已获 API 权限。
- 影响：08 平台能力矩阵、`evidence/platform-docs/OFFICIAL_API_EVIDENCE.md`。

---

## 决策变更流程

任何 ADR 变更需：提出 → 影响分析 → 独立审计 → 产品负责人批准 → 更新本文与追溯矩阵。
