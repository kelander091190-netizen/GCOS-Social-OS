# SOC-0.2 Social 架构与数据模型审计（任务书 C）

| 字段 | 值 |
|---|---|
| 任务编号 | GCOS-SOC-0.2-INDEPENDENT-AUDIT-AND-SOC1-READINESS-001 · C |
| 审计日期 | 2026-12-14 |
| 审计对象 | `03_SYSTEM_ARCHITECTURE.md`、`04_DATABASE_AND_DATA_OWNERSHIP.md`、`05_SOCIAL_ERD.mmd`、`07_EVENT_CONTRACTS.md`、`09_SECURITY_AND_IDENTITY.md`、`06_OPENAPI.yaml` |
| 方法 | 文档逐项阅读 + `audit_erd.py` 结构化解析（37 实体字段/PK/FK） |
| 结论 | `PARTIALLY_READY` — 结构自洽，发现 1 项 HIGH 级数据模型缺口 |

---

## 1. 14 项工程级检查

| # | 检查项 | 结论 | 依据 / 发现 |
|---|---|---|---|
| 1 | 模块边界及依赖方向 | PASS（设计层） | 03 §2.4 单向依赖、公开接口通信、dependency-cruiser CI 校验；无代码可验，仅设计判定 |
| 2 | 37 实体字段、主外键、唯一约束 | **PARTIAL** | 37 实体全部有 PK（脚本核验），但**16 张无直接 workspace_id**（见 §2）；唯一约束多为设计描述，未在 DDL 落地（SOC-1 待建） |
| 3 | Workspace 与 Core Tenant 映射 | PASS（设计层） | `core_tenant_id` CHAR(26) 引用、workspace_id 分离（04 §2.1）；不假设相等 |
| 4 | 用户多工作空间权限 | PASS（设计层） | `SOCIAL_WORKSPACE_MEMBER` role 枚举 9 种；成员关系建模完整 |
| 5 | PostgreSQL RLS 与跨租户隔离 | **PARTIAL** | 04 §2.2 fail-closed 策略完整，但 16 张子表无 workspace_id，RLS 需 JOIN 父表（见 §2 SOC2-F02） |
| 6 | OAuth Token 加密、密钥管理、轮换、撤销 | PASS（设计层） | `SOCIAL_CREDENTIAL` 用 `bytea encrypted_credential` + `key_ref` + `rotated_at`；ADR-020 密钥分离 |
| 7 | Outbox 事务一致性 | PASS（设计层） | 03 §7 业务数据与 Outbox 同事务；`SOCIAL_OUTBOX_EVENT` 建模 |
| 8 | BullMQ 重试、死信、任务恢复 | PASS（设计层） | 03 §6.3 幂等/重试/死信/恢复；`SOCIAL_JOB_RUN` 建模 |
| 9 | 内容版本和发布任务状态机 | PASS（设计层） | `SOCIAL_CONTENT_VERSION`、`SOCIAL_PUBLISH_JOB`/`ATTEMPT`/`RECEIPT` 建模 |
| 10 | 发布幂等及多平台部分成功 | PASS（设计层） | ADR-008/009；每版本×连接×任务独立记录；幂等三态（ADR-027） |
| 11 | Webhook 验签、去重、乱序 | PASS（设计层） | `SOCIAL_WEBHOOK_EVENT`；07 消费者去重/乱序/死信设计 |
| 12 | Analytics 指标口径与数据来源 | PASS（设计层） | `SOCIAL_METRIC_DEFINITION`（PK=metric_code）+ 来源标签（ADR-019/016） |
| 13 | 数据删除、导出、保留策略 | **PARTIAL** | 设计有生命周期/隐私策略（10 文档），但 GAP-017 保留期限与地区化策略未定 → `OPEN` |
| 14 | 审计日志及敏感数据保护 | PASS（设计层） | `SOCIAL_AUDIT_LOG`；09 不记录 Token/隐私；SOC-0.1 已脱敏 |

> 说明：SOC-0.1 交付物为**文档与契约设计**，无 Social 业务源码。以上 PASS 均为"设计层自洽"，不等于"运行时已实现"。任务书禁止把 Schema/文档通过等同于产品完成，本审计严格遵守。

---

## 2. 数据模型结构核验（脚本结果）

`audit_erd.py` 对 `05_SOCIAL_ERD.mmd` 的解析结果：

- 实体总数：**37**（与文档声明一致）
- 有 PK 的实体：**37/37**（`ulid id PK` 或 `text metric_code PK` / `ulid event_id PK`）
- 无直接 `workspace_id` 的实体：**16 张**

无直接 workspace_id 的 16 张实体：

| 实体 | 归属方式 | 审计判定 |
|---|---|---|
| SOCIAL_WORKSPACE | 根表（自身即租户边界，以 id 标识） | 合理，无需 workspace_id |
| SOCIAL_CREDENTIAL | 经 `connection_id` → connection → workspace | 子表间接，**RLS 需 JOIN** |
| SOCIAL_CONNECTION_CAPABILITY | 经 connection_id | 子表间接，RLS 需 JOIN |
| SOCIAL_CONNECTION_SYNC_STATE | 经 connection_id | 子表间接，RLS 需 JOIN |
| SOCIAL_CONTENT_VERSION | 经 content_id | 子表间接，RLS 需 JOIN |
| SOCIAL_CONTENT_ASSET | 经 content_id | 子表间接，RLS 需 JOIN |
| SOCIAL_AI_RESULT | 经 task_id | 子表间接，RLS 需 JOIN |
| SOCIAL_MEDIA_VARIANT | 经 asset_id | 子表间接，RLS 需 JOIN |
| SOCIAL_MEDIA_SCAN_RESULT | 经 asset_id | 子表间接，RLS 需 JOIN |
| SOCIAL_PUBLISH_ATTEMPT | 经 job_id | 子表间接，RLS 需 JOIN |
| SOCIAL_PUBLISH_RECEIPT | 经 job_id | 子表间接，RLS 需 JOIN |
| SOCIAL_ENGAGEMENT_REPLY | 经 event_id | 子表间接，RLS 需 JOIN |
| SOCIAL_METRIC_DEFINITION | 全局定义表（metric_code PK） | 合理（跨 workspace 共享定义），但需确认非租户数据 |
| SOCIAL_AD_METRIC_SNAPSHOT | 经 campaign_id/account_id | 子表间接，RLS 需 JOIN |
| SOCIAL_AD_BUDGET_CHANGE | 经 campaign_id | 子表间接，RLS 需 JOIN |
| SOCIAL_WEBHOOK_EVENT | 经 connection_id | 子表间接，RLS 需 JOIN |

### 发现 SOC2-F02（HIGH）

**问题**：`04_DATABASE_AND_DATA_OWNERSHIP.md` §2.2 声明"所有业务表含 workspace_id"，但 ERD 中 15 张子表无直接 workspace_id，仅通过父表 FK 间接归属。

**影响**：RLS 策略若按 04 §2.3 示例（直接 `USING (workspace_id = current_setting(...))`）实现，这些子表将**无法直接套用**，必须 JOIN 父表或在每张子表冗余 workspace_id。若实现时遗漏，将造成跨租户数据泄露。

**修复方案**（已纳入 `SOC02_GAP_CLOSURE_REGISTER.md` 与 SOC-1 任务书）：
1. 方案 A（推荐）：所有子表冗余 `workspace_id` 列，与父表一致，由应用层事务保证同步，RLS 直接校验；
2. 方案 B：子表 RLS 用 `EXISTS (SELECT 1 FROM parent WHERE parent.id = child.fk AND parent.workspace_id = current_setting(...))`，但需确保父表 RLS 不被绕过；
3. 无论哪种，SOC-1 跨租户隔离测试必须覆盖全部 37 表（含 16 张子表），缺上下文 fail-closed。

---

## 3. 架构一致性核验

| 核验项 | 结果 |
|---|---|
| 模块化单体论证 | 03 §2 六维对比 + 5 项拆分触发条件，论证完整 |
| 不直连 Core 私有 DB | 03 §14、04 §1、ADR-006 一致声明 |
| Core 五项风险应对 | 03 §14.3 表格 + 16 Gap 映射完整 |
| 事件信封字段 | 03 §7 定义 event_id/type/version/occurred_at/workspace_id/correlation_id 等 |
| API 前缀统一 | `/api/v1/social/...`（04 §3、03 §11、06 OpenAPI 一致） |
| OpenAPI 合法性 | T1 双验证器 PASS（外部证据，本审计采信） |

---

## 4. 结论

架构与数据模型**设计层自洽**，模块化单体决策论证充分，37 实体结构完整。但存在 1 项 HIGH 级缺口（SOC2-F02，16 张子表 workspace_id/RLS 问题）与 2 项 PARTIAL（保留策略未定、唯一约束未落地 DDL）。

**准入影响**：`SOCIAL_ARCHITECTURE_READINESS = PARTIALLY_READY`。SOC-1 在 RLS 阶段必须关闭 SOC2-F02（覆盖 37 表隔离测试）后才可视为架构就绪。本审计未创建任何业务工程代码或 Migration。
