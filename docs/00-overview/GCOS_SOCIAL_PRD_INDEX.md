# GCOS Social PRD 结构化索引与约束基线

> 文档编号：GCOS-SOCIAL-PRD-001  
> 版本：V1.0  
> 原文来源：由项目发起人在会话中完整提供（`GCOS Social — 全球社交媒体运营中心 完整产品需求文档（PRD）与独立开发实施规范`）  
> 本文件性质：**结构化索引 + 硬约束提炼**，不是 PRD 原文替身。  
> 原文归档状态：`PENDING_ARCHIVE`（待发起人将原文落盘至 `docs/00-overview/GCOS_SOCIAL_PRD_V1.0.md`）  
> 最后更新：2026-12-14

---

## 1. 项目身份

| 项目 | 值 |
|---|---|
| 项目名称 | GCOS Social — 全球社交媒体运营中心 |
| 项目代号 | GCOS-SOCIAL |
| 项目性质 | GCOS 原生业务模块，独立工作区开发 |
| 最终交付形态 | 原生嵌入 GCOS 商户管理后台 |
| 开发模式 | 独立开发、标准化接口、统一身份体系、最终集成 |
| 第一版范围 | 内容创作、多平台账号授权、多平台发布、数据分析、评论私讯、流量转化、额度订阅 |
| 第一版排除 | 广告投放系统 |
| 开发状态 | SOC-0 进行中；SOC-1 及以后未启动 |

---

## 2. PRD 章节索引

| 部分 | 主题 | SOC-0 相关性 |
|---|---|---|
| 第一部分 | 项目定位与总体战略 | 产品边界确认 |
| 第二部分 | 双工作区与系统集成总原则 | **核心：Integration Contract 依据** |
| 第三部分 | 用户角色与权限体系 | 基线项：Core RBAC |
| 第四部分 | 整体功能架构（九大业务中心） | 范围基线 |
| 第五部分 | Social Dashboard 运营总览 | SOC-1+ |
| 第六部分 | Content Studio 内容创作中心 | SOC-2 |
| 第七部分 | Social Account Center 社交账号中心 | SOC-2，平台能力调研依据 |
| 第八部分 | Platform Capability Matrix 平台能力矩阵 | **核心：本期调研输出** |
| 第九部分 | Publishing Center 多平台发布中心 | SOC-3 |
| 第十部分 | Analytics Center 数据分析中心 | SOC-3 |
| 第十一部分 | Engagement Inbox 评论与私讯中心 | SOC-4 |
| 第十二部分 | Conversion Center 流量转化中心 | SOC-4，依赖 Core 事件 |
| 十三部分 | Quota & Subscription 额度与订阅中心 | SOC-5，依赖 Core 计费 |
| 十四部分 | Social Platform Admin 平台管理中心 | SOC-5 |
| 十五部分 | 数据库与数据架构 | **核心：数据所有权矩阵依据** |
| 十六部分 | API 与系统集成架构 | **核心：API 契约依据** |
| 十七部分 | 前端产品设计规范 | SOC-1+ |
| 十八部分 | 安全、隐私和合规 | 全阶段强制 |
| 十九部分 | 第一版暂不实现的功能 | 范围红线 |
| 二十部分 | 核心业务流程总览 | SOC-1+ |
| 二十一部分 | 开发阶段与执行顺序 | **核心：SOC-0 阶段定义** |
| 二十二部分 | 测试与验收标准 | 各阶段 Gate |
| 二十三部分 | 正式开发禁止事项 | **全阶段强制红线** |
| 二十四部分 | 第一版最终交付标准 | 最终 Gate |
| 二十五部分 | 最终产品愿景 | 战略背景 |

---

## 3. SOC-0 阶段定义（PRD 第二十一部分）

### 3.1 阶段目标

在 Social 大规模开发前，获取 GCOS Core 的真实技术接口和系统边界。

### 3.2 必做盘点项（14 项）

1. Core 身份体系
2. Core 租户体系
3. Core RBAC
4. Core API 认证
5. Core 文件系统
6. Core 数据库和 RLS
7. Core Outbox / BullMQ 基础设施
8. Core 订阅和额度
9. Core 前端路由
10. Core 部署结构
11. Core 当前项目收尾路线（Phase36 / Phase37）
12. 形成 Integration Contract
13. 形成 Social 适配清单
14. 形成 Gap Register

### 3.3 规定交付物

- `GCOS_SOCIAL_CORE_BASELINE_REPORT.md`
- `GCOS_SOCIAL_INTEGRATION_CONTRACT.md`
- `GCOS_SOCIAL_API_CONTRACT.yaml`
- `GCOS_SOCIAL_DATA_OWNERSHIP.md`
- `GCOS_SOCIAL_GAP_REGISTER.md`

### 3.4 准入门槛

> "SOC-0 完成后才能冻结正式开发架构。"  
> "先取得 Core 真实基线，再冻结 Social 集成契约，再独立开发，最后原生集成。"  
> "这条原则优先于任何为了快速完成而临时做出的技术决定。"

---

## 4. 架构原则基线（PRD 第二部分）

**独立业务域 + 统一身份体系 + 标准 API + 独立数据责任 + 最终原生集成。**

- Core 是身份、商户、租户的**唯一权威来源**。
- Social 是社交媒体业务数据的**唯一权威来源**。
- 两个项目不得开发成完全互不相干的系统。
- 不得把两个项目所有业务代码混在一起。
- Social 不得重新建立用户注册、商户注册、租户创建体系。
- 在没有取得 Core 真实基线前，**不得自行猜测接口、数据库表名、身份字段、认证方式或文件服务结构**。

---

## 5. Integration Contract 必含 14 项（PRD 2.3）

| # | 契约项 | 当前状态 |
|---|---|---|
| 1 | 用户身份由谁提供 | `AWAITING_CORE_BASELINE` |
| 2 | 商户身份由谁提供 | `AWAITING_CORE_BASELINE` |
| 3 | tenant_id 如何传递 | `AWAITING_CORE_BASELINE` |
| 4 | 团队成员权限如何验证 | `AWAITING_CORE_BASELINE` |
| 5 | API 如何认证 | `AWAITING_CORE_BASELINE` |
| 6 | 数据库如何分工 | 已定方向，表级细节 `AWAITING_CORE_BASELINE` |
| 7 | 文件如何访问 | `AWAITING_CORE_BASELINE` |
| 8 | 事件如何传递 | `AWAITING_CORE_BASELINE` |
| 9 | 额度如何扣减 | `AWAITING_CORE_BASELINE` |
| 10 | 订阅如何验证 | `AWAITING_CORE_BASELINE` |
| 11 | 前端如何嵌入 | `AWAITING_CORE_BASELINE` |
| 12 | 如何部署 | `AWAITING_CORE_BASELINE` |
| 13 | 如何进行安全审计 | 方向已定，流程 `TBD_BY_CONTRACT` |
| 14 | 如何进行版本兼容 | `TBD_BY_CONTRACT` |

---

## 6. 九大业务中心（PRD 第四部分）

1. Social Dashboard — 运营总览
2. Content Studio — 内容创作中心
3. Social Account Center — 社交账号中心
4. Publishing Center — 发布管理中心
5. Analytics Center — 数据分析中心
6. Engagement Inbox — 评论与私讯中心
7. Conversion Center — 流量转化中心
8. Quota & Subscription — 额度与订阅中心
9. Social Platform Admin — 平台管理中心

---

## 7. 数据所有权（PRD 15.4，摘要）

| 数据类型 | 权威系统 |
|---|---|
| 用户身份 / 商户身份 / 租户 / 团队与角色 | GCOS Core |
| 社交账号授权 / OAuth Token / 社媒内容 / 发布记录 / 社媒指标 | GCOS Social |
| 评论和私讯副本 | GCOS Social（受平台权限与保留政策约束） |
| 订单 / 支付 / 订阅权威记录 | GCOS Core |
| 社媒用量明细 | GCOS Social |
| 套餐和额度规则 | `TBD_BY_CONTRACT`（避免双重记账） |

完整矩阵见 `docs/02-contracts/GCOS_SOCIAL_DATA_OWNERSHIP.md`。

---

## 8. 23 条正式开发禁止事项（PRD 第二十三部分）

以下为**全阶段强制红线**，SOC-0 及其后续所有阶段均不得违反：

1. 不得擅自修改 GCOS Core 工作区。
2. 不得将 Core 的假设接口当作真实接口。
3. 不得自行建立第二套权威身份体系。
4. 不得绕过 GCOS 租户隔离。
5. 不得使用生产数据库。
6. 不得执行未经授权的生产 Migration。
7. 不得接入真实资金操作。
8. 不得将 Sandbox 冒充 Live。
9. 不得伪造平台 API 成功结果。
10. 不得用静态 JSON 冒充真实运营数据。
11. 不得用 InMemory 作为最终业务持久化方案。
12. 不得把社交账号 Token 暴露给前端。
13. 不得用非官方方式绕过平台限制。
14. 不得未经商户确认自动发布内容。
15. 不得未经授权自动发送客户私讯。
16. 不得为追求功能数量牺牲安全。
17. 不得为了快速完成而建立重复业务表。
18. 不得创建与 Core 不兼容的计费体系。
19. 不得将 Social 代码直接复制进 Core。
20. 不得在未通过独立审计前宣称可集成。

（PRD 原文列举 20 条编号项，此处逐条照录。）

---

## 9. 第一版范围排除（PRD 第十九部分）

- 付费广告系统（Google Ads / Meta Ads / TikTok Ads / 充值 / 预算扣款 / 竞价 / 自动优化 / 跨平台的预算调度）——仅预留扩展架构。
- 完整专业级视频剪辑软件。
- AI 全自动无人审核发布。
- AI 自动私讯客户。
- 自动化社交账号注册。
- 非官方平台数据抓取。
- 账号养号 / 粉丝购买 / 虚假互动 / 自动批量关注 / 自动批量点赞 / 未授权营销群发。

---

## 10. 状态标注约定

凡本索引中标记为 `AWAITING_CORE_BASELINE` / `UNKNOWN` / `TBD_BY_CONTRACT` 的内容，在 Core 基线到位并通过核验前，**不得**在任何设计评审、代码实现或对外说明中被当作既定事实使用。
