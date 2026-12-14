# Core 基线证据矩阵（SOC-0.1 审计修复 P1-04）

| 字段 | 值 |
|---|---|
| 文档编号 | CORE-BASELINE-EVIDENCE-001 |
| 生成日期 | 2026-12-14 |
| 目的 | 为每项 Core 能力建立可追溯证据状态，防止把架构判断冒充 Core 原始证据 |
| 状态枚举 | `VERIFIED` / `PARTIALLY_VERIFIED` / `NOT_VERIFIED` / `UNKNOWN` / `BLOCKED_EXTERNAL` / `BLOCKED_AUTH` |

---

## 0. 证据定级规则（严格遵守）

| 状态 | 定义 | 本矩阵是否出现 |
|---|---|---|
| `VERIFIED` | 有 Core 原始证据（源码 / 原始基线报告原件 / 可运行 API 契约）直接核验 | **0 项** — Core 基线原件未归档 |
| `PARTIALLY_VERIFIED` | 有间接来源（Master Architecture v1.0 对基线报告的转述），非原始证据 | 10 项（C-01~C-10） |
| `NOT_VERIFIED` | 声称存在但无任何支撑材料 | BL-01~BL-14 中未被转述覆盖者 |
| `UNKNOWN` | 字段值尚未知 | 具体字段名、类型细节 |
| `BLOCKED_EXTERNAL` | 依赖外部平台/审核 | 用于平台能力，非 Core 基线 |
| `BLOCKED_AUTH` | 需要授权才能核验 | Core 私有仓库/数据库访问 |

**最关键约束（任务书 P1-04）**：

1. 本工作区 `evidence/core-baseline/` 仅含 `.gitkeep`，**《GCOS Core 技术基线报告》原件未归档**。
2. 所有 Core 结论均来自 `Master Architecture v1.0` 第 15.1 / 22.1 节的**文字转述**，属于间接引用。
3. **不得把 ChatGPT 之前的架构判断直接标记为 `VERIFIED`**；无原始证据不得标 VERIFIED。
4. 本矩阵**未访问** `kelander091190-netizen/gcos` 仓库、未读取 Core 源码、未连接 Core 数据库。

---

## 1. Core 能力结论证据（C-01~C-10，来自 Master Architecture 转述）

每项含：能力名称 · 来源文件 · 来源路径 · 证据类型 · 核验方式 · 核验日期 · 结论 · 限制 · 后续动作。

### C-01 用户身份会话机制
- **能力名称**：Core 会话 Cookie `gcos_session` 与 `/auth/me`
- **来源文件**：Master Architecture v1.0（ChatGPT 提供，需求方转交）
- **来源路径**：第 15.1 节、第 22.1 节；转述记录见 `docs/architecture/social-os/v1/01_EXISTING_WORKSPACE_ASSESSMENT.md` §9 C-01
- **证据类型**：文档转述（SECONDARY_INDIRECT），非原始证据
- **核验方式**：文本引用核对；未运行任何 Core 端点、未解码 Cookie
- **核验日期**：2026-12-14
- **结论**：`PARTIALLY_VERIFIED` — 转述明确记载存在会话机制，但无原件/源码佐证
- **限制**：不透明 Cookie 内部结构未确认；禁止解码/伪造/假定为 JWT；Social 无现成验证能力
- **后续动作**：归档 Core 基线原件 → 经 Integration Contract 确认验证端点 → 方可升级 VERIFIED

### C-02 服务间认证 / Token 验证
- **能力名称**：Core 无正式跨进程 M2M / Token 验证端点
- **来源文件**：Master Architecture v1.0
- **来源路径**：第 15.1、22.1 节；转述见 01 评估 §9 C-02
- **证据类型**：文档转述（SECONDARY_INDIRECT）
- **核验方式**：文本引用核对；未做端点探测
- **核验日期**：2026-12-14
- **结论**：`PARTIALLY_VERIFIED` — "未发现"类结论依赖转述完整性，不能排除未记载的能力
- **限制**：禁止假定存在 M2M；开发期用 MockIdentityAdapter
- **后续动作**：Core 基线原件确认后复核；确认前保持待集成契约状态

### C-03 租户标识 tenant_id
- **能力名称**：Core 租户权威标识 `tenant_id`，类型 `CHAR(26)` ULID
- **来源文件**：Master Architecture v1.0
- **来源路径**：第 13.2、22.1 节；转述见 01 评估 §9 C-03
- **证据类型**：文档转述（SECONDARY_INDIRECT）
- **核验方式**：文本引用核对；未读取 Core 表结构
- **核验日期**：2026-12-14
- **结论**：`PARTIALLY_VERIFIED`
- **限制**：精确类型/生成规则需原件确认；不得假设 `merchant_id == tenant_id`
- **后续动作**：核对 Core migration / DDL 原件后升级

### C-04 merchant_id 与 tenant_id 关系
- **能力名称**：不得假设 `merchant_id == tenant_id`
- **来源文件**：Master Architecture v1.0
- **来源路径**：第 13.2、22.1 节；转述见 01 评估 §9 C-04
- **证据类型**：文档转述（SECONDARY_INDIRECT）
- **核验方式**：文本引用核对
- **核验日期**：2026-12-14
- **结论**：`PARTIALLY_VERIFIED`
- **限制**：是约束性判断而非字段实测值；Social 侧独立引用，不假设相等
- **后续动作**：Core 关系模型原件确认后升级

### C-05 RBAC 模型
- **能力名称**：Core 当前 RBAC 为静态能力矩阵，动态 Social 权限未验证
- **来源文件**：Master Architecture v1.0
- **来源路径**：第 15.2、22.1 节；转述见 01 评估 §9 C-05
- **证据类型**：文档转述（SECONDARY_INDIRECT）
- **核验方式**：文本引用核对
- **核验日期**：2026-12-14
- **结论**：`PARTIALLY_VERIFIED`
- **限制**：动态权限空间未经 Core 验证；不得把 Social 权限伪装成 Core 平台管理员权限
- **后续动作**：Core RBAC 契约确认；Social 自有权限双轨校验

### C-06 文件下载授权
- **能力名称**：Core 文件下载授权强绑定商品关系，不可直接用于 Social 媒体
- **来源文件**：Master Architecture v1.0
- **来源路径**：第 15.5、22.1 节；转述见 01 评估 §9 C-06
- **证据类型**：文档转述（SECONDARY_INDIRECT）
- **核验方式**：文本引用核对
- **核验日期**：2026-12-14
- **结论**：`PARTIALLY_VERIFIED`
- **限制**：Social 必须建立独立媒体授权模型
- **后续动作**：Core 文件服务 API 契约确认

### C-07 队列与 Outbox
- **能力名称**：Core 有 BullMQ 与 Outbox 模式，但 Social 常驻 Worker 能力未被证明
- **来源文件**：Master Architecture v1.0
- **来源路径**：第 22.1 节；转述见 01 评估 §9 C-07
- **证据类型**：文档转述（SECONDARY_INDIRECT）
- **核验方式**：文本引用核对
- **核验日期**：2026-12-14
- **结论**：`PARTIALLY_VERIFIED`（模式存在）/ `NOT_VERIFIED`（Social 复用能力）
- **限制**：不得擅自复制不兼容队列；复用条件待 Integration Contract 冻结
- **后续动作**：确认 Core Outbox/queue 契约与兼容性

### C-08 订阅与计费
- **能力名称**：Core 订阅与用量不等于正式商业计费；无确认的服务端套餐目录
- **来源文件**：Master Architecture v1.0
- **来源路径**：第 17.3、22.1 节；转述见 01 评估 §9 C-08
- **证据类型**：文档转述（SECONDARY_INDIRECT）
- **核验方式**：文本引用核对
- **核验日期**：2026-12-14
- **结论**：`PARTIALLY_VERIFIED`
- **限制**：Social 不得建第二套计费；初期仅内部用量观测
- **后续动作**：Core 套餐目录与 Payment Core 契约确认

### C-09 前端嵌入模式
- **能力名称**：Core 前端同源 API + Cookie；独立跨域前端不可假设可直接运行
- **来源文件**：Master Architecture v1.0
- **来源路径**：第 12.5、22.1 节；转述见 01 评估 §9 C-09
- **证据类型**：文档转述（SECONDARY_INDIRECT）
- **核验方式**：文本引用核对
- **核验日期**：2026-12-14
- **结论**：`PARTIALLY_VERIFIED`
- **限制**：Core CORS 缺失；采用同源网关/BFF
- **后续动作**：集成期确认网关契约

### C-10 Migration 权威账本
- **能力名称**：Core Migration 权威账本与磁盘文件存在缺口
- **来源文件**：Master Architecture v1.0
- **来源路径**：第 22.1 节；转述见 01 评估 §9 C-10
- **证据类型**：文档转述（SECONDARY_INDIRECT）
- **核验方式**：文本引用核对
- **核验日期**：2026-12-14
- **结论**：`PARTIALLY_VERIFIED`
- **限制**：Social 使用独立编号空间 `S0001+`，不修改 Core Migration
- **后续动作**：执行任何 Migration 前核对 Core 账本（本次不执行）

---

## 2. 基线项 BL-01~BL-14 证据状态汇总

基础报告 `docs/01-baseline/GCOS_SOCIAL_CORE_BASELINE_REPORT.md` 全部为 `AWAITING_CORE_BASELINE`。按本矩阵重新定级：

| BL | 能力 | 被转述覆盖 | 证据状态 | 支撑来源 |
|---|---|---|---|---|
| BL-01 | 用户身份体系 | 部分（C-01/C-02） | PARTIALLY_VERIFIED | Master 15.1 |
| BL-02 | 商户身份体系 | 否 | NOT_VERIFIED | 无 |
| BL-03 | 租户体系与 tenant_id | 部分（C-03/C-04） | PARTIALLY_VERIFIED | Master 13.2/22.1 |
| BL-04 | 团队成员与 RBAC | 部分（C-05） | PARTIALLY_VERIFIED | Master 15.2 |
| BL-05 | API 认证与服务间调用 | 部分（C-02） | PARTIALLY_VERIFIED | Master 15.1 |
| BL-06 | 文件系统与媒体访问 | 部分（C-06） | PARTIALLY_VERIFIED | Master 15.5 |
| BL-07 | 数据库与 RLS | 否 | NOT_VERIFIED | 无 |
| BL-08 | Outbox/队列/后台任务 | 部分（C-07） | PARTIALLY_VERIFIED | Master 22.1 |
| BL-09 | 订阅与额度计费 | 部分（C-08） | PARTIALLY_VERIFIED | Master 17.3 |
| BL-10 | 前端路由与嵌入 | 部分（C-09） | PARTIALLY_VERIFIED | Master 12.5 |
| BL-11 | 部署结构与环境隔离 | 否 | NOT_VERIFIED | 无 |
| BL-12 | Core 收尾路线 | 否 | NOT_VERIFIED | 无 |
| BL-13 | 事件机制 | 部分（C-07） | PARTIALLY_VERIFIED | Master 22.1 |
| BL-14 | 安全审计与版本兼容 | 否 | NOT_VERIFIED | 无 |

**汇总**：VERIFIED 0 · PARTIALLY_VERIFIED 10 · NOT_VERIFIED 7 · UNKNOWN（字段级细节）若干 · BLOCKED_EXTERNAL 0 · BLOCKED_AUTH 0（未访问 Core 私有资源，故不计）。

---

## 3. 结论

- Core 基线**没有任何项达到 VERIFIED**，因为原始证据（基线报告原件 / 源码 / 可运行契约）均未归档或核验。
- 所有"已知"结论均为 Master Architecture 转述，最高 `PARTIALLY_VERIFIED`。
- 解除路径：归档《GCOS Core 技术基线报告》原件到 `evidence/core-baseline/`，由核验人逐项对照升级状态。在此之前，SOC-1 真实 Core 集成保持 Gate 关闭。
