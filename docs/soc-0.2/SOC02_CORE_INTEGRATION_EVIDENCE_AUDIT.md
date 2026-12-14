# SOC-0.2 Core 集成证据审计（任务书 B）

| 字段 | 值 |
|---|---|
| 任务编号 | GCOS-SOC-0.2-INDEPENDENT-AUDIT-AND-SOC1-READINESS-001 · B |
| 审计日期 | 2026-12-14 |
| 证据来源 | `docs/01-baseline/CORE_BASELINE_EVIDENCE_MATRIX.md`、`GCOS_SOCIAL_CORE_BASELINE_REPORT.md`、`docs/01-baseline/` 证据目录、`evidence/core-baseline/` |
| 状态枚举 | `VERIFIED` / `PARTIALLY_VERIFIED` / `NOT_VERIFIED` / `BLOCKED_EXTERNAL` / `BLOCKED_AUTH` / `UNKNOWN` |
| 核心约束 | 不得以文档自我引用代替源码证据；缺失证据不得猜测；不得擅自修改 GCOS Core |

---

## 0. 证据可得性前置声明

审计前首先核验 Core 原始证据是否可得：

| 检查 | 结果 |
|---|---|
| `evidence/core-baseline/` 内容 | 仅 `.gitkeep`，**《GCOS Core 技术基线报告》原件未归档** |
| 是否访问 `kelander091190-netizen/gcos` 仓库 | 否（任务书禁止修改 Core，且未获源码访问授权） |
| 是否连接 Core 数据库 | 否 |
| 是否存在可运行的 Core API 契约原件 | 否 |
| 依据来源 | 仅 Master Architecture v1.0 §15.1/§22.1 的**文字转述**（SECONDARY_INDIRECT） |

**结论**：所有 Core 能力在本审计中**最高只能达到 `PARTIALLY_VERIFIED`**，无一项可标 `VERIFIED`。这是证据可得性决定的客观上限，不是审计保守化。

---

## 1. 逐项核验（任务书 B 的 10 项）

### B-1 身份认证与 Session 验证 → `PARTIALLY_VERIFIED`
- 转述结论：Core 会话 Cookie `gcos_session` + `/auth/me` 存在（Master 15.1/22.1；C-01）。
- 证据类型：文档转述；未运行端点、未解码 Cookie。
- 限制：`gcos_session` 内部结构未确认；禁止解码/伪造/假定 JWT；Social 无现成验证能力。
- 对应缺口：GAP-002（CRITICAL，M2M/验证 API 缺失）。
- 解除条件：归档 Core 基线原件 + 经 Integration Contract 确认验证端点。

### B-2 Core Tenant 与 Social Workspace 映射 → `PARTIALLY_VERIFIED`
- 转述结论：`tenant_id` 为 `CHAR(26)` ULID（C-03）；`merchant_id ≠ tenant_id`（C-04）。
- 证据类型：文档转述；未读取 Core 表结构/migration。
- 限制：精确类型与生成规则待原件确认；Social `workspace_id` 与 `core_tenant_id` 分离设计已遵循。
- 对应缺口：GAP-007（resolved-by-design，集成待验证）。

### B-3 Core RBAC 与 Social 权限映射 → `PARTIALLY_VERIFIED`
- 转述结论：Core RBAC 为静态能力矩阵，动态 Social 权限未验证（C-05）。
- 限制：不得把 Social 权限伪装成 Core 平台管理员权限；Social 自有权限层双轨校验。
- 对应缺口：GAP-004（HIGH）。

### B-4 用户和商户身份引用 → `PARTIALLY_VERIFIED`
- 转述结论：用户身份经 Core（C-01），商户租户身份 Core 权威（C-03）；Social 仅存 `core_user_id`/`core_tenant_id` 引用（04 §1.1）。
- 限制：BL-02（商户身份体系）无转述覆盖 → `NOT_VERIFIED`，见 §2。
- 无 Core 原始身份 schema 可核验。

### B-5 Core 订阅、套餐和额度权威归属 → `PARTIALLY_VERIFIED`
- 转述结论：Core 订阅与用量不等于正式商业计费；无确认的服务端套餐目录（C-08）。
- 限制：Social 不得建第二套计费，初期仅内部用量观测。
- 对应缺口：GAP-005（HIGH）。

### B-6 媒体存储适配 → `PARTIALLY_VERIFIED`
- 转述结论：Core 文件下载授权强绑定商品关系，不可直接用于 Social 媒体（C-06）。
- 限制：Social 必须建立独立媒体授权模型；private 桶 + 签名 URL。
- 对应缺口：GAP-006（HIGH）。

### B-7 Outbox、BullMQ 和 Worker 适配 → `PARTIALLY_VERIFIED`（模式）/ `NOT_VERIFIED`（复用能力）
- 转述结论：Core 有 BullMQ 与 Outbox 模式，但 Social 常驻 Worker 能力未被证明（C-07）。
- 架构应对：Social 使用独立队列实例/前缀 `social:*`，不假设复用 Core Worker（03 §6.1）。
- 限制：不得复制不兼容队列；复用条件待 Integration Contract 冻结。

### B-8 Core API 的真实可用性 → `NOT_VERIFIED` / `BLOCKED_AUTH`
- 未运行任何 Core 端点；无可运行契约原件；未获 Core 私有资源访问授权。
- 判定：无法核验真实可用性，标记 `BLOCKED_AUTH`（需授权）+ `NOT_VERIFIED`。不得推定可用。

### B-9 W1/W3 页面引用及集成边界 → `PARTIALLY_VERIFIED`
- 转述结论：Core 前端同源 API + Cookie，独立跨域前端不可假设可运行（C-09）；Growth Page 复用 W1/W3（ADR-SOC-012）。
- 限制：Core CORS 缺失；采用同源网关/BFF；实际 W1/W3 绑定契约待集成（GAP-014）。

### B-10 Core 与 Social 的独立部署和故障隔离 → `NOT_VERIFIED`
- 基线报告 BL-11（部署结构与环境隔离）无转述覆盖 → `NOT_VERIFIED`。
- 架构设计主张独立数据库/队列/编号空间（03 §14.1），但无 Core 部署原件佐证隔离真实性。
- 判定：设计为 PARTIALLY，真实隔离能力 `NOT_VERIFIED`。

---

## 2. 基线项 BL-01~BL-14 状态汇总（复核）

复核 `CORE_BASELINE_EVIDENCE_MATRIX.md` §2，与本次逐项结论一致：

| 状态 | 数量 | 明细 |
|---|---|---|
| VERIFIED | 0 | 无 |
| PARTIALLY_VERIFIED | 10 | BL-01/03/04/05/06/08/09/10/13（+C-01~C-10） |
| NOT_VERIFIED | 7 | BL-02（商户身份）、BL-07（DB/RLS）、BL-11（部署隔离）、BL-12（收尾路线）、BL-14（安全/兼容）等 |

> 精确计数以证据矩阵为准；本审计未发现任何可升级为 VERIFIED 的新证据，故维持 VERIFIED=0。

---

## 3. 证据路径、类名/方法/API/Migration/测试记录要求

任务书 B 要求"记录文件路径、类名、方法、API、Migration、测试及其证据来源"。本审计如实记录可得性：

| 证据类型 | 可得性 | 记录 |
|---|---|---|
| 文件路径 | 部分（仅 Master Architecture 章节号与转述文档路径） | Master §15.1/22.1；01 评估 §9 C-01~C-10 |
| 类名 / 方法 | **不可得** | Core 源码未访问，标记 `UNKNOWN`，不虚构类名 |
| API 端点 | 转述级（`/auth/me`、`channels.list` 等属平台非 Core） | Core API 仅 `gcos_session`/`/auth/me` 转述，未核验 |
| Migration | **不可得**（Core 磁盘文件与账本有缺口，GAP-001） | Social 用独立 `S0001`，不修改 Core |
| 测试 | **不可得** | 未提供 Core 测试证据 |

**关键声明**：以上"不可得"不是审计缺漏，而是 Core 原始证据未提供的客观事实。按任务书要求保留阻塞状态，未擅自修改 GCOS Core。

---

## 4. 结论与准入影响

- Core 集成证据状态：**NOT_READY**。
- VERIFIED=0 是硬门槛未达：SOC-1 真实 Core 集成（B 类实现）必须保持 Gate 关闭。
- 解除路径（按优先级）：① 归档《GCOS Core 技术基线报告》原件到 `evidence/core-baseline/`；② 授权核验 Core 源码/契约；③ 冻结 M2M/Token 验证契约（GAP-002）；④ 逐项升级证据矩阵至 VERIFIED。
- 在完成上述前，仅允许 A 类 Mock-only 开发与 B 类接口定义（需产品负责人授权），不得宣称真实 Core 集成完成。
