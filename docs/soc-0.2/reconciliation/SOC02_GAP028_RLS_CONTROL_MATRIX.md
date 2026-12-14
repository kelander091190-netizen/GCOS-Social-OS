# SOC2-GAP-028 — 逐表 RLS 隔离控制矩阵（补正）

| 字段 | 值 |
|---|---|
| 任务编号 | GCOS-SOC-0.2-FINAL-EVIDENCE-RECONCILIATION-001 §二.5 |
| Gap 编号 | SOC2-GAP-028（原 SOC2-F02） |
| 严重度 | HIGH |
| 状态 | OPEN（SOC-1 授权后实施；本补正只给方案，不建 DDL） |
| 数据来源 | `05_SOCIAL_ERD.mmd` 真实字段（脚本逐实体解析）、`04_DATABASE_AND_DATA_OWNERSHIP.md` §2.2/§2.3、`SOC02_ARCHITECTURE_AND_DATA_MODEL_AUDIT.md` §2 |
| 核验方法 | Python 正则解析 ERD 37 实体的字段名/PK/FK，逐表判定归属路径 |

---

## 1. 精确基线数字（修正原报告口径）

对 `05_SOCIAL_ERD.mmd` 逐实体解析（脚本真实执行）：

| 指标 | 数值 |
|---|---|
| 实体总数 | 37 |
| 有 PK 的实体 | 37/37 |
| 含直接 `workspace_id` 字段的实体 | **21** |
| 无直接 `workspace_id` 的实体 | **16** |
| ├─ 属合理例外（无需隔离） | **2**（`SOCIAL_WORKSPACE` 根表、`SOCIAL_METRIC_DEFINITION` 全局定义表） |
| └─ 需通过父表 JOIN 或冗余才可实现 RLS | **14** |

**修正说明**：原 `SOC02_ARCHITECTURE_AND_DATA_MODEL_AUDIT.md` §2 写"16 张"，同文档 SOC2-F02 又写"15 张子表"，`SOC02_GAP_CLOSURE_REGISTER.md` 写"16 张子表"。本补正统一为：**16 张无直接 workspace_id，其中 2 张合理、14 张为真实 RLS 风险子表**。原"15 张"系将 `SOCIAL_WORKSPACE` 排除后未同时排除全局定义表所致，口径不一致。

---

## 2. 两种隔离方案（SOC-1 实施时二选一，全表统一）

| 方案 | 做法 | 优点 | 缺点/前提 |
|---|---|---|---|
| **A（推荐）冗余列** | 每张子表增加 `workspace_id` 列，由应用层在同一事务内从父表写入并保持同步；RLS 直接 `USING (workspace_id = current_setting('app.workspace_id'))` | RLS 策略统一、无需 JOIN、性能可控、fail-closed 简单 | 需保证冗余同步不漂移；Migration 需回填历史数据；写入路径必须强制赋值 |
| **B（JOIN 父表）** | 子表 RLS 用 `EXISTS (SELECT 1 FROM parent WHERE parent.id = child.fk AND parent.workspace_id = current_setting('app.workspace_id'))` | 无冗余、单一数据源 | 多级链路需多层 JOIN；父表 RLS 若被绕过则子表连锁失效；性能开销大；`SOCIAL_WEBHOOK_EVENT` 无 FK 无法适用 |

**统一要求（两方案都必须满足）**：
1. 运行时数据库角色**无 `BYPASSRLS`**；迁移角色与运行时角色分离；
2. 事务开始即 `SET LOCAL app.workspace_id`（及 `app.core_tenant_id`），缺上下文 **fail-closed**（任何查询返回 0 行）；
3. 隔离测试覆盖全部 37 表（含 14 张风险子表 + 2 张合理例外需验证为只读/全局）；
4. 禁止在子表上单独关闭 RLS 或使用 `SECURITY DEFINER` 绕过。

---

## 3. 逐表控制矩阵（16 张无直接 workspace_id 实体）

> 归属路径基于 ERD 真实 FK 字段。方案 A=冗余 workspace_id；方案 B=EXISTS JOIN 父表。

| # | 实体 | 实际 FK 字段（ERD 原文） | 归属路径到 workspace | 合理例外? | 方案 A | 方案 B | 关键风险/备注 |
|---|---|---|---|---|---|---|---|
| 1 | `SOCIAL_WORKSPACE` | `core_tenant_id`（CHAR26，Core 引用） | 自身即租户边界（id=workspace_id） | 是（根表） | 不适用 | 不适用 | 以 `core_tenant_id` 对 Core 做边界，不与 merchant_id 混同 |
| 2 | `SOCIAL_METRIC_DEFINITION` | 无 FK（`metric_code` PK） | 全局共享定义，不属任何 workspace | 是（全局） | 不适用 | 不适用 | 需验证为**只读/全局**；不得含租户数据；SOC-1 测试确认非租户 |
| 3 | `SOCIAL_CREDENTIAL` | `connection_id` | connection → `SOCIAL_PLATFORM_CONNECTION.workspace_id`（1 级） | 否 | 加 workspace_id，与 connection 一致 | JOIN connection | **高敏感**（encrypted_credential）；泄漏影响大；写入时强制赋值 |
| 4 | `SOCIAL_CONNECTION_CAPABILITY` | `connection_id` | connection → workspace_id（1 级） | 否 | 同 #3 | JOIN connection | — |
| 5 | `SOCIAL_CONNECTION_SYNC_STATE` | `connection_id` | connection → workspace_id（1 级） | 否 | 同 #3 | JOIN connection | — |
| 6 | `SOCIAL_CONTENT_VERSION` | `content_id` | content → `SOCIAL_CONTENT.workspace_id`（1 级） | 否 | 加 workspace_id，与 content 一致 | JOIN content | 版本含 content_payload，敏感 |
| 7 | `SOCIAL_CONTENT_ASSET` | `content_version_id`、`media_asset_id` | **二级**：content_version → content → workspace；或 media_asset → workspace | 否 | 加 workspace_id（两条路径须一致） | 双层 JOIN 或选一父表 | **修正**：原报告写"经 content_id"错误，实际无 content_id 字段，是 content_version_id；两父表归属须校验一致 |
| 8 | `SOCIAL_AI_RESULT` | `task_id` | task → `SOCIAL_AI_TASK.workspace_id`（1 级） | 否 | 加 workspace_id | JOIN ai_task | result_payload 可能含 AI 派生内容 |
| 9 | `SOCIAL_MEDIA_VARIANT` | `media_asset_id` | media_asset → `SOCIAL_MEDIA_ASSET.workspace_id`（1 级） | 否 | 加 workspace_id | JOIN media_asset | — |
| 10 | `SOCIAL_MEDIA_SCAN_RESULT` | `media_asset_id` | media_asset → workspace_id（1 级） | 否 | 同 #9 | JOIN media_asset | — |
| 11 | `SOCIAL_PUBLISH_ATTEMPT` | `job_id` | job → `SOCIAL_PUBLISH_JOB.workspace_id`（1 级） | 否 | 加 workspace_id | JOIN publish_job | — |
| 12 | `SOCIAL_PUBLISH_RECEIPT` | `publish_job_id` | publish_job → `SOCIAL_PUBLISH_JOB.workspace_id`（1 级） | 否 | 加 workspace_id | JOIN publish_job（注意字段是 publish_job_id，非 job_id） | **修正**：原报告写"经 job_id"，实际字段名为 publish_job_id |
| 13 | `SOCIAL_ENGAGEMENT_REPLY` | `event_id` | event → `SOCIAL_ENGAGEMENT_EVENT.workspace_id`（1 级） | 否 | 加 workspace_id | JOIN engagement_event | — |
| 14 | `SOCIAL_AD_METRIC_SNAPSHOT` | `campaign_id` | campaign → `SOCIAL_AD_CAMPAIGN.workspace_id`（1 级） | 否 | 加 workspace_id | JOIN ad_campaign | — |
| 15 | `SOCIAL_AD_BUDGET_CHANGE` | `campaign_id` | campaign → workspace_id（1 级） | 否 | 同 #14 | JOIN ad_campaign | 含审批人/金额，敏感 |
| 16 | `SOCIAL_WEBHOOK_EVENT` | **无任何 FK**（字段仅 id/external_id/source/verified/received_at） | **无法归属到 workspace** | 否 | **必须先加 workspace_id（及可选 connection_id）列，再按方案 A** | **方案 B 不可用**（无 FK 可 JOIN） | **最高风险（本补正新发现）**：原报告称"经 connection_id"错误，ERD 中根本没有 connection_id。此表当前无任何租户维度，若不补 schema，任何 RLS 策略都无法隔离 → **阻断项** |

---

## 4. 本补正新发现（相对原 SOC-0.2 报告）

| ID | 发现 | 严重度 | 处置 |
|---|---|---|---|
| GAP028-N1 | `SOCIAL_WEBHOOK_EVENT` 无任何 FK 字段，无法归属 workspace，原报告"经 connection_id"错误 | **HIGH（阻断）** | SOC-1 Migration 前必须先为该表补 `workspace_id`（及 `connection_id`）列并回填；否则该表 RLS 无法实施 |
| GAP028-N2 | `SOCIAL_CONTENT_ASSET` 实际 FK 为 `content_version_id`+`media_asset_id`（二级链路），原报告"经 content_id"错误 | MEDIUM | 方案 A 须校验两条父路径归属一致；方案 B 需双层 JOIN |
| GAP028-N3 | `SOCIAL_PUBLISH_RECEIPT` FK 字段名为 `publish_job_id`（非 `job_id`） | LOW | 实施时按真实字段名 JOIN，避免写错导致 RLS 失效 |
| GAP028-N4 | 16 张"子表"措辞不精确（含 1 根表 + 1 全局表），原报告"15 张"口径并存 | LOW | 统一为"16 张无直接 workspace_id，其中 14 张真实风险子表" |

---

## 5. 测试验收要求（SOC-1 M3/M9 执行）

### 5.1 必测用例（每表）

| 用例 | 期望 | 判定标准 |
|---|---|---|
| T-RLS-1：workspace A 上下文读 workspace B 的子表行 | 0 行返回 | 跨租户读全失败 |
| T-RLS-2：workspace A 上下文写 workspace B 的父表所系子表 | 失败/拒绝 | 跨租户写全失败 |
| T-RLS-3：缺 `app.workspace_id` 上下文查询任意子表 | 0 行返回（fail-closed） | 无上下文全失败 |
| T-RLS-4：运行时角色尝试 `SET ROLE` 或绕过 RLS | 权限不足 | 无 BYPASSRLS、无绕过 |
| T-RLS-5（方案 A 专属）：人为制造子表 workspace_id 与父表不一致 | 被约束/检测 | 冗余不漂移（触发器或校验） |
| T-RLS-6（#7 专属）：content_version 与 media_asset 父路径归属不一致 | 被拒绝 | 双路径一致 |
| T-RLS-7（#16 专属）：补 schema 后对 webhook_event 做 T-RLS-1~4 | 全失败/0 行 | 补列后隔离生效 |

### 5.2 覆盖矩阵

| 表类别 | 表数 | 必测用例 |
|---|---|---|
| 含 workspace_id 的表 | 21 | T-RLS-1/2/3/4 |
| 风险子表（#3~#15） | 13 | T-RLS-1/2/3/4（+ 方案专属） |
| 二级链路子表（#7） | 1 | T-RLS-1/2/3/4/6 |
| 无 FK 子表（#16） | 1 | 补 schema 后 T-RLS-1/2/3/4/7（**前置阻断**） |
| 合理例外（#1/#2） | 2 | 验证根表边界、全局表只读非租户 |

**总计**：37 表全覆盖；原始测试日志须随 SOC-1 验收报告提交（M10）。

---

## 6. 判定

| 问题 | 结论 |
|---|---|
| GAP-028 是否具备可实施的隔离方案？ | **部分具备** — 方案 A/B 明确，14 张需 JOIN 子表（含 1 张二级链路）可直接套用；但 `SOCIAL_WEBHOOK_EVENT` 因无 FK 属**前置阻断项**，必须先补 schema |
| 是否已落地实现？ | **否** — SOC-1 未启动、无 DDL/运行时；本补正仅提供设计与测试要求 |
| 是否可以据此授权 SOC-1？ | **否** — 架构就绪仍为 `PARTIALLY_READY`，须在 SOC-1 M3 关闭 GAP-028（含 N1 阻断项）后才可视为就绪 |
