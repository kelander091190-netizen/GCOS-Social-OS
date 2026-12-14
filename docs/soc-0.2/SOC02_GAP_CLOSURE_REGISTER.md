# SOC-0.2 缺口收敛登记册（任务书 C/E 汇总）

| 字段 | 值 |
|---|---|
| 任务编号 | GCOS-SOC-0.2-INDEPENDENT-AUDIT-AND-SOC1-READINESS-001 |
| 审计日期 | 2026-12-14 |
| 基础 | `16_GAP_REGISTER.md`（GAP-001~027）+ 本轮审计发现 SOC2-F01~F05 |
| 严重度 | CRITICAL（阻断集成/安全）· HIGH（阻断某域）· MEDIUM（影响体验/范围）· LOW |
| 字段 | ID · 严重度 · 状态 · 影响模块 · 证据 · 修复方案 · 前置条件 · 归属阶段 · 关闭标准 |

---

## 1. 本轮新增缺口（SOC-0.2 审计发现）

### SOC2-GAP-028（原 SOC2-F02）16 张子表无直接 workspace_id，RLS 隔离风险
- 严重度：HIGH
- 状态：OPEN
- 影响模块：数据库、RLS、全部子表（16 张）
- 证据：`audit_erd.py` 解析 `05_SOCIAL_ERD.mmd`：37 实体全部有 PK，但 16 张无直接 workspace_id；与 `04_DATABASE_AND_DATA_OWNERSHIP.md` §2.2"所有业务表含 workspace_id"表述不符
- 修复方案：子表冗余 `workspace_id`（推荐）或 RLS `EXISTS` JOIN 父表；跨租户测试覆盖全部 37 表
- 前置条件：SOC-1 数据库 Migration 阶段（授权后）
- 归属阶段：SOC-1（B 类 Mock-only 可执行，需授权）
- 关闭标准：37 表隔离测试通过、缺上下文 fail-closed、无绕过角色

### SOC2-GAP-029（原 SOC2-F01）状态术语跨文档不一致
- 严重度：MEDIUM
- 状态：**CLOSED-BY-AUDIT**（本审计统一定义）
- 影响模块：README、FINAL 报告、SOC0 manifest、SOC-1 任务书
- 证据：`README.md`=IN_PROGRESS、FINAL=COMPLETE、任务书=PLANNED/NOT_AUTHORIZED、SOC0 manifest=BLOCKED 并存
- 修复方案：统一为 SOC0/SOC0.1/SOC0.2 交付 COMPLETE + SOC-1 NOT_AUTHORIZED 双维度标注
- 归属阶段：SOC-0.2（本审计，已落地到 `SOC02_INDEPENDENT_AUDIT_REPORT.md` §2 与 README 更新）
- 关闭标准：所有公开文档状态自洽，无 COMPLETE 与 NOT_AUTHORIZED 混用

### SOC2-GAP-030 平台官方原文 PRIMARY=0
- 严重度：MEDIUM
- 状态：OPEN（BLOCKED_EXTERNAL — 直连不可用）
- 影响模块：平台 Adapter、发布、互动、分析
- 证据：`OFFICIAL_API_EVIDENCE.md` 四级分级，PRIMARY=0；08 矩阵 SEARCH_RESULT_ONLY
- 修复方案：恢复官方原文直连或由有权限方归档原文快照；逐页核验补齐 10 字段
- 归属阶段：SOC-0.2 后续 / 平台审核阶段（C 类闸门）
- 关闭标准：四平台原文快照归档，PRIMARY>0，字段完整

### SOC2-GAP-031 PAT 待撤销
- 严重度：HIGH
- 状态：OPEN（用户侧动作）
- 影响模块：仓库安全
- 证据：对话中出现 PAT；T8 确认未写入文件，但应按泄露处理
- 修复方案：用户在 GitHub 侧撤销/轮换该 PAT
- 归属阶段：产品负责人（立即）
- 关闭标准：PAT 已撤销确认，无有效泄露凭证

### SOC2-GAP-032 仓库可见性建议 Private
- 严重度：MEDIUM
- 状态：OPEN（需授权）
- 影响模块：仓库安全
- 证据：GitHub API `private=false`；历史 17 处内部路径残留
- 修复方案：产品负责人授权后设为 Private；或确认保持 public 并接受残留披露
- 归属阶段：产品负责人
- 关闭标准：可见性决策已执行并记录

---

## 2. 原有核心缺口状态复核（GAP-001~018）

| ID | 严重度 | 原状态 | 本轮复核 | 归属 |
|---|---|---|---|---|
| GAP-001 | HIGH | OPEN | OPEN（Social 独立账本 S0001 已设计） | SOC-1 |
| GAP-002 | CRITICAL | OPEN | OPEN（M2M/验证 API 缺失，阻断真实集成） | Core 团队+负责人 |
| GAP-003 | HIGH | OPEN | OPEN（同源 BFF 设计缓解） | SOC-1/集成期 |
| GAP-004 | HIGH | OPEN | OPEN（动态 RBAC 待验证） | SOC-1/集成期 |
| GAP-005 | HIGH | OPEN | OPEN（无套餐目录，Social 仅计量） | Core 团队 |
| GAP-006 | HIGH | OPEN | OPEN（独立媒体授权模型设计中） | SOC-2（媒体） |
| GAP-007 | HIGH | resolved-by-design | 保持（设计遵循，集成待验证） | SOC-1 |
| GAP-008 | MEDIUM | OPEN | OPEN（Core 基线原件未归档，VERIFIED=0） | 需求方 |
| GAP-009~018 | 各 | OPEN | 保持 OPEN（详见 16_GAP_REGISTER.md） | 各阶段 |

设计未决 GAP-019~027（9 项）：本审计**未自行假定**，保持 OPEN，须在 SOC-0.2 审计或后续 ADR 由产品负责人确定。

---

## 3. 收敛统计

| 严重度 | 数量（含新增） |
|---|---|
| CRITICAL | 2（GAP-002、GAP-013） |
| HIGH | 13 + SOC2-028 + SOC2-031 = 15 |
| MEDIUM | 5 + SOC2-029(已关闭) + SOC2-030 + SOC2-032 = 8 |
| 设计未决 | 9 |
| 本轮关闭 | 1（SOC2-029） |

---

## 4. 关闭流程

```
发现 → 登记（ID/严重度/状态/影响/证据/方案/前置/归属/关闭标准）
     → 前置满足 → 执行方案 → 验证 → CLOSED → 更新所有引用文档
```

> PRIORITY：SOC2-031（PAT 撤销）为立即动作；SOC2-028（RLS 子表）为 SOC-1 授权后首要工程项；GAP-002/GAP-013 为真实集成前置，保持 Gate 关闭。
