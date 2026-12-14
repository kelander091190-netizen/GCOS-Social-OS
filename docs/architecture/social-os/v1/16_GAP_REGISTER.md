# 16 — 遗留问题与集成风险登记册（WP-I）

| 字段 | 值 |
|---|---|
| 文档编号 | SOC-0.1-GAP-001 |
| 阶段 | SOC-0.1 |
| 状态 | OPEN — 多项待 Core 集成契约 / 平台审核 / 合规确认 |
| 依据 | WP-I 要求的全部缺口项；Master Architecture 22 已知约束 |

---

## 0. 字段说明

每项含：ID · 严重程度 · 当前状态 · 影响模块 · 证据 · 解决方案 · 前置条件 · 负责人 · 关闭标准。

**严重程度**：CRITICAL（阻断集成/安全）· HIGH（阻断某域）· MEDIUM（影响体验/范围）· LOW（可延后）。

**负责人**：当前多为 `TBD`（产品负责人 / Core 团队 / 平台运营 / 合规 / Social 团队），需在 SOC-0.1 审计后指派。

---

## 1. Core 集成缺口

### GAP-001 Core Migration 权威账本与磁盘文件缺口
- 严重程度：HIGH
- 状态：OPEN
- 影响模块：全库迁移（Social 需独立账本）
- 证据：Master Architecture 22.1
- 解决方案：Social 使用独立 `S0001` 起迁移账本，不依赖/不修改 Core 账本；本域账本必须完整可校验。
- 前置条件：无（Social 可独立执行）
- 负责人：TBD（Social 团队）
- 关闭标准：Social 迁移账本完整、Up/Down 可验证、跨租户隔离测试通过。

### GAP-002 Core 缺少正式 M2M 与服务间 Token 验证 API
- 严重程度：CRITICAL
- 状态：OPEN
- 影响模块：身份、服务间调用、未来集成
- 证据：Master Architecture 15.1、22.1
- 解决方案：设计 Core Identity Adapter（09）；开发期用 Mock；集成期定义服务间认证契约。
- 前置条件：Core 提供正式 M2M/Token 验证端点或网关身份桥接契约。
- 负责人：TBD（Core 团队 + 产品负责人）
- 关闭标准：M2M 契约冻结并有契约测试；不伪造现成接口。

### GAP-003 Core CORS 缺失
- 严重程度：HIGH
- 状态：OPEN
- 影响模块：前端架构、集成
- 证据：Master Architecture 22.1（Core 同源 Cookie 模式）
- 解决方案：采用同源网关/BFF（03），前端与 API 同源，规避跨域。
- 前置条件：集成期确定网关路由。
- 负责人：TBD（Social 团队 + Core 团队）
- 关闭标准：同源集成方案通过验证；不依赖跨域 Cookie 直传身份。

### GAP-004 动态 Social RBAC 尚未验证
- 严重程度：HIGH
- 状态：OPEN
- 影响模块：权限、工作空间
- 证据：Master Architecture 22.1（Core 静态能力矩阵）
- 解决方案：Social 建立自有域内权限层 + 双轨校验（09），不复制 Core 权限。
- 前置条件：Core 权限上下文可通过 Adapter 获取；Social 权限模型评审通过。
- 负责人：TBD（产品负责人 + Social 团队）
- 关闭标准：权限矩阵测试通过，跨 workspace/tenant 越权失败。

### GAP-005 Core 缺少正式服务端套餐目录与计费能力
- 严重程度：HIGH
- 状态：OPEN
- 影响模块：额度、商业化、广告
- 证据：Master Architecture 17.3、22.1
- 解决方案：Social 只记录用量（usage_event），模拟策略明确标注；收费走 Core 契约。
- 前置条件：Core 服务端套餐目录与 Payment Core 契约可用。
- 负责人：TBD（Core 团队 + 产品负责人）
- 关闭标准：正式计费契约冻结；Social 无自建钱包/支付。

### GAP-006 Core 商品下载授权不可用于 Social 媒体
- 严重程度：HIGH
- 状态：OPEN
- 影响模块：媒体基础设施
- 证据：Master Architecture 15.5、22.1
- 解决方案：建立独立媒体授权模型（09/12）：归属/权限/扫描状态/时效/私有桶。
- 前置条件：无（Social 可独立建）。
- 负责人：TBD（Social 团队）
- 关闭标准：未 CLEAN 不可下载；跨 workspace 媒体访问失败；签名 URL 限时。

### GAP-007 Core tenant_id 非 merchant_id（CHAR(26) ULID）
- 严重程度：HIGH
- 状态：resolved-by-design（设计已遵循，集成待验证）
- 影响模块：数据库、身份
- 证据：Master Architecture 13.2、22.1
- 解决方案：Social 保存 core_tenant_id 引用，workspace_id 分离，禁止假设相等（04/09）。
- 前置条件：Integration Adapter 注入可信 tenant_id。
- 负责人：TBD（Social 团队 + Core 团队）
- 关闭标准：契约测试验证 tenant_id 来源正确、无相等假设。

### GAP-008 Core 基线原件未归档到工作区
- 严重程度：MEDIUM
- 状态：OPEN
- 影响模块：契约细化
- 证据：`evidence/core-baseline/` 为空；本次引用 Master Architecture 转述结论。证据状态矩阵见 `docs/01-baseline/CORE_BASELINE_EVIDENCE_MATRIX.md`：当前 VERIFIED 0 项，C-01~C-10 全部 `PARTIALLY_VERIFIED`。
- 解决方案：将《GCOS Core 技术基线报告》原件归档到 `evidence/core-baseline/`，再逐项升级证据矩阵状态。
- 前置条件：需求方提供原件。
- 负责人：TBD（需求方）
- 关闭标准：原件归档并核对本文引用结论一致。

---

## 2. 平台与外部能力缺口

### GAP-009 视频分片上传与转码能力缺口
- 严重程度：HIGH
- 状态：OPEN
- 影响模块：媒体基础设施
- 证据：Core 未提供；Master Architecture 22.2
- 解决方案：Social 自建分片上传 + FFmpeg Worker（12）。
- 前置条件：对象存储与 FFmpeg 环境就绪。
- 负责人：TBD（Social 团队）
- 关闭标准：上传/转码测试通过；生产级集群能力单独评估。

### GAP-010 平台私信/评论/实时数据 API 限制
- 严重程度：HIGH
- 状态：OPEN
- 影响模块：互动、分析
- 证据：08 能力矩阵；Master Architecture 22.1
- 解决方案：按能力矩阵分级；不支持能力走 MANUAL_REQUIRED 合法替代流程（07/13）。
- 前置条件：应用审核与真实授权。
- 负责人：TBD（平台运营 + Social 团队）
- 关闭标准：能力矩阵有来源与核验时间；无伪装能力。

### GAP-011 TikTok 官方 API 未直接核验
- 严重程度：HIGH
- 状态：OPEN
- 影响模块：连接、发布
- 证据：08 CAP-01；证据等级 `SEARCH_RESULT_ONLY` / `NOT_VERIFIED`（二手线索，未做官方原文核验）
- 解决方案：逐页直接核验官方 URL 并归档快照，复核后再进入实现。
- 前置条件：可访问官方文档。
- 负责人：TBD（Social 团队）
- 关闭标准：官方页面逐页核验并归档；能力矩阵更新为 A 级证据。

### GAP-012 Instagram Reels 支持表述矛盾
- 严重程度：MEDIUM
- 状态：OPEN
- 影响模块：内容适配、发布
- 证据：08 CAP-02；证据 I-01/I-02
- 解决方案：以英文官方原文逐段复核 + 实测。
- 前置条件：官方原文访问 + 测试账号。
- 负责人：TBD（Social 团队）
- 关闭标准：结论明确并更新能力矩阵。

### GAP-013 平台应用审核与应用注册（Runtime SUPPORTED 前置）
- 严重程度：CRITICAL
- 状态：BLOCKED_EXTERNAL
- 影响模块：连接、发布、互动、分析、广告
- 证据：08 CAP-06；Master Architecture 22.2
- 解决方案：注册开发者应用、申请权限、提交审核；未通过标 NOT_APPROVED/BLOCKED_EXTERNAL。
- 前置条件：平台审核通过。
- 负责人：TBD（产品负责人 + 平台运营）
- 关闭标准：至少一个平台真实授权链路验证通过；无 Sandbox 冒充 Live。

---

## 3. Growth Page / Commerce / 存储缺口

### GAP-014 Growth Page 与 W1/W3 动态绑定契约
- 严重程度：HIGH
- 状态：OPEN
- 影响模块：Growth Page、转化
- 证据：Master Architecture 9.5、22.1
- 解决方案：定义 W1/W3 动态绑定契约；不支持能力列适配任务（14）。
- 前置条件：Website Engine 契约确认。
- 负责人：TBD（Core 团队 + Social 团队）
- 关闭标准：动态绑定契约冻结；无第二套引擎内核。

### GAP-015 生产存储、媒体处理与第三方 Provider 依赖
- 严重程度：HIGH
- 状态：OPEN
- 影响模块：媒体、AI、成本
- 证据：Master Architecture 22.1/22.2
- 解决方案：确定对象存储供应商与地区、FFmpeg 部署、AI Provider 首选/备选、成本模型。
- 前置条件：选型与预算确认。
- 负责人：TBD（产品负责人）
- 关闭标准：选型写入 ADR；成本模型可执行。

### GAP-016 Commerce Core 事件契约（checkout_start / purchase_confirmed）
- 严重程度：HIGH
- 状态：OPEN
- 影响模块：转化、归因
- 证据：Master Architecture 9.4、13.1
- 解决方案：定义 Core → Social 订单/访问事件契约；Social 只接收必要汇总。
- 前置条件：Core 事件契约可用。
- 负责人：TBD（Core 团队）
- 关闭标准：事件契约冻结并有契约测试；订单以 Core 为权威。

---

## 4. 合规与治理缺口

### GAP-017 数据保留期限与地区化存储策略未定
- 严重程度：MEDIUM
- 状态：OPEN
- 影响模块：隐私、媒体、互动
- 证据：Master Architecture 16.2、22.3
- 解决方案：法务/合规确认各数据类保留期与地区存储要求。
- 前置条件：合规评审。
- 负责人：TBD（合规）
- 关闭标准：保留策略配置化；地区合规逐项核实。

### GAP-018 RPO/RTO 目标未定
- 严重程度：MEDIUM
- 状态：OPEN
- 影响模块：可靠性、备份恢复
- 证据：Master Architecture 18.3
- 解决方案：定义 RPO/RTO 并执行恢复演练。
- 前置条件：SRE/运维目标确认。
- 负责人：TBD（运维）
- 关闭标准：目标写入文档；恢复演练通过。

---

## 5. 未决设计事项（Master Architecture 22.3）

| ID | 事项 | 状态 |
|---|---|---|
| GAP-019 | 首批接入平台顺序 | OPEN |
| GAP-020 | AI Provider 首选/备选 | OPEN |
| GAP-021 | 视频处理部署位置与成本模型 | OPEN |
| GAP-022 | 对象存储供应商与地区策略 | OPEN |
| GAP-023 | 是否独立分析数据库 | OPEN |
| GAP-024 | 首批 Growth Page 模板数量 | OPEN |
| GAP-025 | 首批支持语言与地区 | OPEN |
| GAP-026 | 广告首批只读分析 or 完整管理 | OPEN |
| GAP-027 | CRM 轻量线索 or 完整销售流程 | OPEN |

> 这些事项不得由执行智能体自行假定，需在 SOC-0.1 审计或后续 ADR 中确定。

---

## 6. Core 五项集成风险映射（Master Architecture 22.1）

| # | 风险 | 对应 GAP |
|---|---|---|
| 1 | 无 M2M/Token 验证 API | GAP-002 |
| 2 | tenant_id ≠ merchant_id，CHAR(26) ULID | GAP-007 |
| 3 | 动态 Social RBAC 未验证 | GAP-004 |
| 4 | 商品下载授权不可用于媒体 | GAP-006 |
| 5 | 无正式套餐目录/计费 | GAP-005 |

全部进入本登记册。

---

## 7. 关闭流程

```
发现缺口 → 登记（ID/严重度/状态/影响/证据/方案/前置/负责人/关闭标准）
        → 前置条件满足 → 执行解决方案 → 验证 → 状态 CLOSED
        → 更新所有引用文档
```

---

## 8. 统计

| 严重度 | 数量 |
|---|---|
| CRITICAL | 2（GAP-002, GAP-013） |
| HIGH | 13 |
| MEDIUM | 5 |
| 设计未决 | 9 |

**SOC-1 准入（与 `17_SOC1_IMPLEMENTATION_TASKBOOK.md` §13 统一）**：`SOC-1_STATUS: NOT_AUTHORIZED`。能力按三类闸门划分：

- **A 类（可独立开发，Mock-only）**：领域模型、Workspace/Creator、内容、AI/媒体 Adapter、发布状态机、互动、Analytics、Growth Page 适配层、CRM、Growth Intelligence、队列基础设施——授权后可在独立工作区用明确标记的 Mock 推进。
- **B 类（等待 Core 契约，仅 Mock Adapter）**：Core Session 验证、Tenant/Merchant 映射、动态 RBAC、Core 商品/订单/支付/退款引用、订阅计费、W1/W3 契约——未验证前不得宣称真实集成。
- **C 类（等待外部审核，闸门保持）**：真实账号授权、真实发布、真实评论/私信、真实广告、真实平台数据、真实 Provider/媒体服务——不得以 Mock 冒充生产能力。

**统一规则**：A 类与 B 类接口定义可在授权后独立推进；真实 Core 集成（B 类实现）与 C 类能力受各自 Gate 限制。本分类不授予 SOC-1 启动权限，启动由产品负责人在独立审计后决定。
