# 14 — Growth Page、CRM、Commerce 关联与 Global Ads（WP-G / 4）

| 字段 | 值 |
|---|---|
| 文档编号 | SOC-0.1-GROWTH-001 |
| 阶段 | SOC-0.1 |
| 状态 | PROPOSED — 待独立审计 |
| 依据 | Master Architecture 第 9、10、11、17 部分；ADR-SOC-012/013/014/015 |

---

## 1. Creator Growth Page（复用 W1/W3）

### 1.1 定位

创作者自有商业入口，把多平台受众引导至可持续经营的渠道。**不是社交主页，也不是独立网站系统。**

### 1.2 页面模块

Hero / Creator Profile · About · Featured Content · Content Series · Products · Courses · Services · Booking · Inquiry · Testimonials（真实性由创作者负责） · Social Links · Contact · Legal/Privacy。

### 1.3 动态绑定

绑定创作者档案、内容系列、已发布内容、商品、课程、服务、预约入口、询单入口。商品/订单/交付仍由 Commerce Core 负责。

### 1.4 追踪事件

`page_view / content_view / CTA_click / product_view / booking_start / inquiry_submit / checkout_start（Core 契约） / purchase_confirmed（Core 契约）`

考虑用户同意、地区隐私规则、Cookie 选择、数据最小化（见 10）。

### 1.5 引擎集成约束（ADR-SOC-012）

- 复用 GCOS W1/W3 Website Engine。
- **不建第二套 Page/Block/Renderer/Version/Release/Publish 内核。**
- 不绕过 Core 页面发布与安全策略。
- W1/W3 未确认支持的动态绑定能力 → 列为集成契约与适配任务（16 Gap）。
- 独立开发期可用本地模拟适配器，但不得宣称已完成 Core 集成。

---

## 2. CRM & Opportunities（ADR-SOC-013/014）

### 2.1 核心对象

Lead · Contact · Company · Opportunity · Activity · Appointment · Inquiry · Source。

### 2.2 流程

`内容触点 → Growth Page 访问 → CTA → 询单/预约 → Lead → 跟进 → Opportunity → Commerce 订单 → 交付/复购`

### 2.3 线索生命周期

`NEW → QUALIFIED → CONTACTED → ENGAGED → CONVERTED`；结束态 `DISQUALIFIED / LOST / ARCHIVED`。状态变更记录操作者、时间、原因、来源。

### 2.4 边界

- CRM 只管业务线索与客户关系，**不自建资金账户或支付体系**。
- 一个线索可关联多个触点；来源可追溯（见 13 L4）。
- 客户数据导出属高风险操作（见 09）。
- 隐私删除按 10 处理。

---

## 3. 商业转化与 Commerce Core 关联（ADR-SOC-013）

### 3.1 数据引用（不复制）

| 数据 | 权威 | Social 处理 |
|---|---|---|
| 商品 | Commerce Core | 保存商品引用 ID |
| 订单 | Commerce Core | 保存订单引用、状态汇总 |
| 支付 | Payment Core | 不接触 |
| 交付/履约 | Commerce Core | 保存状态引用 |

### 3.2 转化事件（通过 Core 契约）

`checkout_start`、`purchase_confirmed` 通过 Core 契约获取；订单状态以 Core 为权威；退款/取消进入归因修正（见 13）。

### 3.3 归因

商品访问、加购（若 Core 有事件）、订单转化、可归因金额均用 Core 权威口径；Social 只做归因计算与展示，不生成支付事实。区分：平台数据 / GCOS 自有数据 / 归因估算数据。

---

## 4. Global Ads（ADR-SOC-015）

### 4.1 架构范围

与内容管理共享：工作空间、品牌、内容素材、平台连接引用、分析指标、归因体系、权限审计。但广告账户、活动、广告组、预算、花费有**独立领域模型**（见 04）。

### 4.2 业务流程

`Account Connection → Capability Check → Campaign Draft → Review → User Authorization → Platform Submission → Performance Sync → Attribution`

### 4.3 预算安全（Master Architecture 11.3）

| 规则 | 说明 |
|---|---|
| 币种必填 | 预算必须有 currency |
| 权限校验 | 预算变更需 `ads.budget.approve` |
| 阈值确认 | 超过预设阈值二次确认 |
| 预算≠花费 | 预算值与平台实际花费分开记录 |
| 服务费分离 | 不把 GCOS 服务费混入广告支出 |
| 明确授权 | 真实投放需用户授权 |
| 自动调预算 | 有上限、审批、审计，记录 budget_change |
| 不持有资金 | GCOS 不持有商户广告资金，不充值/代投 |

### 4.4 费用区分（必须）

1. 广告平台实际花费（平台回传）。
2. GCOS 产品服务费（Core 计费契约）。
3. AI 处理成本。
4. 媒体存储与处理成本。
5. 其他第三方服务费用。

### 4.5 阶段实施

按平台能力、审核、授权分阶段（见 08）。Google/Meta/TikTok Ads 真实管理需平台审核通过；未通过标 NOT_APPROVED / UNKNOWN，不伪造。

---

## 5. 商业化边界（Master Architecture 17）

### 5.1 收入构成（未来）

Social OS 订阅 · AI 内容处理额度 · 媒体存储/转码用量 · 高级分析 · 团队协作 · 广告管理服务 · 高级自动化。

### 5.2 边界（ADR-SOC-014）

- 正式套餐目录、价格、账单、收款通过 Core 统一商业化与 Payment Core 契约。
- Core 服务端套餐目录与计费能力未正式可用前，Social 只做内部用量观测与明确标注的模拟验证。
- **Social 不得：建钱包、建可提现余额、托管客户资金、实现支付结算、绕过 Core 套餐与 Payment Core。**

### 5.3 用量计量（不收费）

用量维度：AI 任务次数、视频处理时长、转码时长、存储容量、分发流量、平台 API 调用量、同步次数、团队席位、高级分析任务、广告管理功能使用量。落地见 04 `social_usage_event`。

---

## 6. 数据模型引用

见 04 与 05 ERD：`social_growth_page`、`social_growth_touchpoint`、`social_lead`、`social_opportunity`、`social_ad_account`、`social_ad_campaign`、`social_ad_metric_snapshot`、`social_ad_budget_change`、`social_attribution_result`、`social_usage_event`。

---

## 7. 事件引用

`social.growth.touchpoint.recorded` · `social.growth.inquiry.submitted` · `social.lead.created` · `social.opportunity.converted` · `social.growth.page.published` · `social.ads.campaign.synced` · `social.ads.budget.changed` · `social.ads.spend.recorded` · `social.attribution.computed`。详见 07。

---

## 8. 未决事项（进入 16 Gap）

1. Growth Page 与 W1/W3 动态绑定契约（首批模板数量）。
2. Commerce Core 事件契约（checkout_start / purchase_confirmed 字段）。
3. 广告模块首批：只读分析还是完整活动管理。
4. Core 正式套餐目录与计费能力时间线。

---

## 9. 验收标准

- Growth Page 复用 W1/W3，无第二套引擎内核。
- 商品/订单/支付引用 Core，Social 不生成支付事实。
- CRM 无钱包/支付/提现功能。
- 广告预算、实际花费、服务费分离，预算变更有审批与审计。
- 无真实资金操作与真实广告投放（未授权）。
- 动态绑定与 Commerce 事件契约进入 Gap，不虚构。
