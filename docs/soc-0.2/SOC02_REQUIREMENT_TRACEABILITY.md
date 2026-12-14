# SOC-0.2 需求追溯矩阵

| 字段 | 值 |
|---|---|
| 任务编号 | GCOS-SOC-0.2-INDEPENDENT-AUDIT-AND-SOC1-READINESS-001 |
| 用途 | 将任务书各项要求追溯到本报告交付物与证据 |
| 审计日期 | 2026-12-14 |

---

## 1. 任务书范围（二）追溯

| 范围 | 任务书条款 | 交付报告 | 章节/证据 |
|---|---|---|---|
| A 文档状态与版本统一 | §二.A | `SOC02_INDEPENDENT_AUDIT_REPORT.md` | §2 状态矛盾发现 + 统一定义；README 更新 |
| B Core 集成审计（10 项） | §二.B | `SOC02_CORE_INTEGRATION_EVIDENCE_AUDIT.md` | §1 B-1~B-10 逐项状态 |
| C Social 架构审计（14 项） | §二.C | `SOC02_ARCHITECTURE_AND_DATA_MODEL_AUDIT.md` | §1 表（14 项）+ §2 脚本核验 |
| D 平台 API 官方证据 | §二.D | `SOC02_PLATFORM_API_OFFICIAL_EVIDENCE_AUDIT.md` | §1 字段覆盖 + §2 四平台 |
| E 安全审计 | §二.E | `SOC02_SECURITY_AND_CREDENTIAL_AUDIT.md` | §2 E-1~E-6 |
| F SOC-1 任务书完善 | §二.F | `SOC02_SOC1_FINAL_IMPLEMENTATION_TASKBOOK.md` | §1 M1~M10 |
| Gap 收敛 | §二.C/D/E | `SOC02_GAP_CLOSURE_REGISTER.md` | §1 新增 + §2 复核 |
| 最终门禁 | §六 | `SOC02_FINAL_ACCEPTANCE_REPORT.md` | §2 八门禁 |

---

## 2. Core 能力状态枚举追溯（任务书 B）

| 状态 | 使用位置 |
|---|---|
| VERIFIED | Core 审计 §0（0 项，未使用于任何能力） |
| PARTIALLY_VERIFIED | Core 审计 B-1~B-7、B-9（转述级） |
| NOT_VERIFIED | Core 审计 B-8/B-10、BL 汇总（7 项） |
| BLOCKED_EXTERNAL | 平台审计 §0/§4（应用审核） |
| BLOCKED_AUTH | Core 审计 B-8（需 Core 授权） |
| UNKNOWN | 类名/方法/Migration/测试不可得项 |

---

## 3. 平台证据四级制追溯（任务书 D）

| 状态 | 使用位置 |
|---|---|
| OFFICIAL_PRIMARY_SOURCE_VERIFIED | 平台审计 §0（0 项） |
| OFFICIAL_REFERENCE_INDEXED | 平台审计 §2 TikTok T-01~T-05 |
| SEARCH_RESULT_ONLY | YouTube/Instagram/Facebook 全部 |
| NOT_VERIFIED | 平台审计 §1 字段缺失项 |
| BLOCKED_EXTERNAL | CAP-06 应用审核 |

---

## 4. 禁止事项合规追溯（任务书三）

| 禁止事项 | 合规证据 |
|---|---|
| 1 不修改 GCOS Core 工作区 | 总纲 §6、Core 审计 §0（未访问/未修改） |
| 2 不连 Core 生产数据库 | Core 审计 §0 |
| 3 不执行生产 Migration | SOC-1 任务书 §5（SOC-1 未授权）、总纲 §6 |
| 4 不连真实社交账号 | 平台审计 §4（无真实授权） |
| 5 不用真实平台 Token | 安全审计 §2 E-1、SOC-1 任务书 §3 |
| 6 不实现真实发布/私讯 | 平台审计 §4、总纲 §6 |
| 7 不接真实资金/广告 | SOC-1 任务书 §5 禁止项 |
| 8 不复制 Core 权威体系 | 架构审计 §3、ADR-004/005/006 |
| 9 不删除现有有效证据 | 安全审计 §5（旧 T8 被更全报告取代，信息无损） |
| 10 不合并 PR #1 | 总纲 §6、最终验收报告 GitHub 段 |
| 11 不授权/启动 SOC-1 | 所有报告 SOC-1=NOT_AUTHORIZED |
| 12 不把文档/Schema 通过等同产品完成 | 架构审计 §1 说明、总纲 §5 |

---

## 5. 必交付报告追溯（任务书四，10 份）

| # | 任务书要求文件 | 本交付 | 状态 |
|---|---|---|---|
| 1 | SOC02_INDEPENDENT_AUDIT_REPORT.md | ✅ | 已交付 |
| 2 | SOC02_CORE_INTEGRATION_EVIDENCE_AUDIT.md | ✅ | 已交付 |
| 3 | SOC02_ARCHITECTURE_AND_DATA_MODEL_AUDIT.md | ✅ | 已交付 |
| 4 | SOC02_PLATFORM_API_OFFICIAL_EVIDENCE_AUDIT.md | ✅ | 已交付 |
| 5 | SOC02_SECURITY_AND_CREDENTIAL_AUDIT.md | ✅ | 已交付 |
| 6 | SOC02_GAP_CLOSURE_REGISTER.md | ✅ | 已交付 |
| 7 | SOC02_SOC1_FINAL_IMPLEMENTATION_TASKBOOK.md | ✅ | 已交付 |
| 8 | SOC02_REQUIREMENT_TRACEABILITY.md | ✅ | 本文件 |
| 9 | SOC02_FINAL_ACCEPTANCE_REPORT.md | ✅ | 已交付 |
| 10 | SOC02_DELIVERY_MANIFEST.sha256 | ✅ | 已交付 |

---

## 6. GitHub 交付要求追溯（任务书五）

| 要求 | 追溯 |
|---|---|
| 保留现有架构分支及历史 | 最终验收报告 GitHub 段（分支 HEAD 记录） |
| 独立分支完成 SOC-0.2 | 独立分支 `soc-0.2/independent-audit`，base=`370c99d1` |
| 不改 main | 最终验收报告（main HEAD 核验） |
| 不合并 PR #1 | 最终验收报告（PR #1 open，新建独立 PR） |
| 完整报告 + 证据 + SHA256 | 本报告目录 10 份 + manifest |
| 创建独立 PR | 最终验收报告（PR 编号/链接） |
| 提交前后验证文件数/SHA/HEAD/PR | 最终验收报告 §GitHub 段 |
