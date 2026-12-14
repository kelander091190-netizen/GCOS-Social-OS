# 19 — 需求追溯矩阵（RTM）

| 字段 | 值 |
|---|---|
| 文档编号 | SOC-0.1-RTM-001 |
| 阶段 | SOC-0.1 |
| 状态 | PROPOSED — 待独立审计 |
| 用途 | 将 Master Architecture v1.0 与 SOC-0.1 任务要求追溯到交付文档 |

---

## 1. 十二业务域追溯

| 域 | 规格文档 | 架构/数据/API/事件落点 |
|---|---|---|
| SOC-01 Workspace & Creator | 02 | 03, 04(social_workspace/member/creator/brand), 05, 06(Workspace), 07, 09, 17 |
| SOC-02 Social Connections | 02 | 03(Platform Adapter), 04(connection/credential/capability), 05, 06(Connection), 08, 09 |
| SOC-03 Content Studio | 02 | 04(content/version/asset), 05, 06(Content), 07, 11 |
| SOC-04 AI Production | 02 | 11, 04(ai_task/result), 05, 06(AI), 07, 15 |
| SOC-05 Media Infrastructure | 02 | 12, 04(media_asset/variant/scan), 05, 06(Media), 07, 09 |
| SOC-06 Publishing Center | 02 | 04(publish_job/receipt), 05, 06(Publishing), 07, 15 |
| SOC-07 Engagement Center | 02 | 04(engagement_event/reply), 05, 06(Engagement), 07, 08, 13 |
| SOC-08 Analytics & Attribution | 02 | 04(metric_snapshot/definition/attribution), 05, 06(Analytics), 07, 13 |
| SOC-09 Creator Growth Page | 02 | 14, 04(growth_page/touchpoint), 05, 06(GrowthPage), 07 |
| SOC-10 CRM & Opportunities | 02 | 14, 04(lead/opportunity), 05, 06(CRM), 07, 13 |
| SOC-11 Global Ads | 02 | 14, 04(ad_account/campaign/metric/budget), 05, 06(Ads), 07, 08 |
| SOC-12 Growth Intelligence | 02 | 13, 04(growth_recommendation), 05, 06(Insights), 07 |

---

## 2. Master Architecture 章节追溯

| Master 章节 | 主题 | 交付文档 |
|---|---|---|
| 1 产品定位 | 战略原则、价值衡量 | 00(索引), 02, 18 |
| 2 用户角色 | 角色、工作空间 | 02 SOC-01, 09 |
| 3 功能模块 | 十二域 | 02（全）, 11, 12 |
| 4 核心流程 | 闭环、归因规则 | 02, 13, 14 |
| 5 平台接入 | Adapter、能力矩阵、Token 安全 | 03, 08, 09 |
| 6 AI 引擎 | 流水线、Provider、人工控制 | 11 |
| 7 发布互动反馈 | 编排、重试、五层反馈、来源标签 | 02 SOC-06/07, 13, 07 |
| 8 分析增长 | 指标口径、同步、Advisor | 04, 13 |
| 9 Growth Page | 页面、追踪、引擎约束 | 14, 09 |
| 10 客户商业化 | CRM、商业化边界 | 14 |
| 11 Global Ads | 架构、预算安全 | 14 |
| 12 总体架构 | 模块化单体、目录、集成 | 03 |
| 13 数据库 | 所有权、编号、实体、Migration | 04, 05 |
| 14 API 事件 | 规范、模块、事件、Outbox | 06, 07 |
| 15 身份安全 | Identity Adapter、权限、高风险、文件 | 09 |
| 16 全球化合规 | 多语言时区币种、隐私、版权 | 10 |
| 17 计费成本 | 用量、成本、边界 | 11, 14, 04 |
| 18 监控运维 | 监控、可靠性、备份恢复 | 03, 15 |
| 19 前端体验 | 导航、状态、工作台、可视化 | 03(前端要点), 15 |
| 20 路线验收 | 阶段路线、验收 | 17, 15, 最终报告 |
| 21 ADR | 18 条决策 | 18 |
| 22 约束未决 | Core 约束、不得假设、未决事项 | 16 Gap, 18 |
| 23 最终定义 | 闭环 | 02, 13 |

---

## 3. SOC-0.1 工作包追溯（WP-A~J）

| 工作包 | 要求 | 交付文档 | 状态 |
|---|---|---|---|
| WP-A | 现有工作区检查 | 01 | 完成 |
| WP-B | 十二域规格（13 项/域） | 02 | 完成 |
| WP-C | 总体架构 + 模块化单体论证 | 03 | 完成 |
| WP-D | 数据库 + 所有权 + ERD | 04, 05 | 完成 |
| WP-E | OpenAPI + 事件 + 能力矩阵 | 06, 07, 08 | 完成 |
| WP-F | 安全身份 + 全球化隐私 | 09, 10 | 完成 |
| WP-G | AI/媒体/反馈增长/增长商业广告 | 11, 12, 13, 14 | 完成 |
| WP-H | 测试策略 | 15 | 完成 |
| WP-I | Gap Register | 16 | 完成 |
| WP-J | SOC-1 任务书 | 17 | 完成 |
| 附加 | ADR | 18 | 完成 |
| 附加 | 追溯矩阵 | 19 | 完成 |
| 附加 | SHA256 Manifest | 20 | 完成 |
| 附加 | 最终报告 | FINAL | 完成 |

---

## 4. 关键约束追溯

| 约束 | 落点 |
|---|---|
| tenant_id CHAR(26) ULID；merchant_id≠tenant_id | 04 §2, 05 ERD, 09 §4, 16 GAP-007 |
| 不复制 Core 身份/租户/支付/计费 | 03 §14, 04 §1, 09, 14, 18 |
| 不假设未验证 Core 能力 | 01 §9, 09 §2, 16 |
| Growth Page 复用 W1/W3 | 02 SOC-09, 14 §1, 18 ADR-012 |
| 内容生产→商业转化闭环 | 02, 13, 14 |
| 五层反馈架构 | 13 |
| 平台能力分级与来源 | 08 |
| 发布 accepted≠verified、幂等 | 02 SOC-06, 04, 07, 15 §9, 18 ADR-009 |
| AI 可追溯、人工确认 | 11, 18 ADR-011 |
| 多租户隔离可验证 | 04 §2, 09 §4, 15 §4-5, 18 ADR-017 |
| Mock 不冒充真实 | 08, 15, 16 GAP-013, 17 |
| 广告预算/花费/服务费分离 | 14 §4.3-4.4, 18 ADR-015 |
| 不真实资金/广告/生产操作 | 17 §11, 18 ADR-018, 16 |

---

## 5. 验收要求追溯（任务书第七节 17 项）

| # | 验收要求 | 证据 |
|---|---|---|
| 1 | 十二域职责无冲突/遗漏 | 02 + 本文 §1 |
| 2 | 内容到商业闭环完整 | 02 §4, 13, 14 |
| 3 | 五层反馈有数据与流程 | 13 |
| 4 | 平台能力矩阵有来源状态 | 08 + evidence |
| 5 | 数据模型与 API 一致 | 04/05 ↔ 06 |
| 6 | 多租户/工作空间隔离可验证 | 04 §2, 15 §4-5 |
| 7 | Core/Social 数据所有权清楚 | 04 §1 |
| 8 | AI/媒体有可执行方案 | 11, 12 |
| 9 | 发布状态机幂等核验 | 02, 04, 07, 15 §9 |
| 10 | Growth Page 不重复引擎 | 14 §1, 18 |
| 11 | Commerce/Payment 不重复 | 14 §3/5 |
| 12 | Ads 预算授权审计边界 | 14 §4 |
| 13 | Gap Register 完整 | 16（27 项） |
| 14 | 测试标准可执行 | 15 |
| 15 | SOC-1 任务书可实施 | 17 |
| 16 | 文档契约一致性检查 | 最终报告 §一致性 |
| 17 | GitHub 提交与 SHA256 | 20 + 最终报告 |

---

## 6. SOC-0.1 审计修复追溯（SOC-0.1-AUDIT-REMEDIATION-001）

| 审计项 | 问题 | 修复落点 | 状态 |
|---|---|---|---|
| P1-01 | SOC-1 准入 Gate 不一致 | 17 §13、16 §8、04-gates §9、FINAL §6（A/B/C 闸门） | 已修复 |
| P1-02 | OpenAPI 写操作不完整 | 06（29 写操作补 Request Schema/x-permission/x-idempotency + x-api-traceability） | 已修复 |
| P1-03 | Core 身份边界不清 | 09 §1.1、03 §14.2、06 securitySchemes、契约 C-01 | 已修复 |
| P1-04 | Core 基线证据缺失 | 新增 `docs/01-baseline/CORE_BASELINE_EVIDENCE_MATRIX.md` + 01/16 交叉引用 | 已修复 |
| P2-01 | 文件数量混淆 | 审计报告以 GitHub API 区分仓库总数/PR 变更数 | 已修复 |
| P2-02 | Commit SHA 过期 | 审计报告分别记录初始/修订/PR HEAD SHA | 已修复 |
| P2-03 | 官方证据分级 | OFFICIAL_API_EVIDENCE.md 四级重构 + 08 联动 | 已修复 |
| P2-04 | 公开仓库日志/敏感信息 | .gitignore + 远程删除工作日志 + 审计报告披露历史残留 | 已修复（历史残留披露） |
| 文档联动 | 只改 Gap 不改任务书 | 01/03/06/08/09/15/16/17/18/19/FINAL 全部同步 | 已执行 |
| 测试验收 | 测试需真实执行 | 审计报告 §6 十项测试真实结果，NOT_RUN 如实标注 | 见审计报告 |

本次修复的详细证据、命令与最终状态见 `SOC-0.1_AUDIT_REMEDIATION_REPORT.md`。

---

## 7. SOC-0.1 最终修复追溯（SOC-0.1-FINAL-REMEDIATION-AND-ACCEPTANCE-001）

| 审计项 | 问题 | 修复落点 | 验收标准 | 测试编号 | 状态 |
|---|---|---|---|---|---|
| P0-01 | DELETE 空 requestBody + 幂等语义 | 06 `revokeConnection`：删空 body、`x-request-body: none`、path 参数 id、optional 幂等键；全量 DELETE 仅此一处 | OpenAPI 3.0.3 校验通过，无无意义请求体 | T1/T2 | 已修复 |
| P0-02 | 幂等键规则冲突 | 06 `info.x-idempotency-policy`（REQUIRED/OPTIONAL/NONE 唯一权威）+ 29 写操作参数一致性 | 29/29 写操作 x-idempotency 与参数匹配 | T2 | 已修复 |
| P0-03 | 标准错误响应缺失/混淆 | 06：10 个错误组件按语义引用；ApiError 统一 envelope + trace_id；删未引用的 StaleData | 400/401/403/404/409/422/429/500/501/503 按需引用，无伪成功 | T2 | 已修复 |
| P0-04 | Request Schema 审查 | 06：ApproveContentRequest.decision 必填、ActionRequest.force 不得绕过校验、无客户端权威字段 | 25 个 Request Schema 无空 Schema/无权字段 | T2 | 已修复 |
| P0-05 | 真实 OpenAPI 规范验证 | 两个独立验证器（openapi-spec-validator / swagger-parser）+ 12 项 V1~V12 脚本 | 12/12 PASS，记录命令/版本/退出码/完整输出 | T1 | 已修复 |
| P1-01 | T1–T10 重跑 | evidence/test-results/final-remediation/（10 项真实执行，原始输出） | 10/10 PASS，无 NOT_RUN 冒充 | T1–T10 | 已修复 |
| P1-02 | 测试编号一致 | 15 §17、FINAL_REMEDIATION_REPORT、FINAL_TEST_RESULTS 统一 T1–T10 | 编号/结论一致 | T1–T10 | 已修复 |
| P1-03 | GitHub 文件/SHA 核验 | T7_github_state.txt（API：main/分支完整 SHA、45 added/0 mod/0 del、PR open） | 以 API 为准，完整 SHA | T7 | 已修复 |
| P2-01 | 最终报告过期内容 | FINAL 重写：42 文件/旧 SHA/22 ADR/A-B-C 等级/旧测试结论全部更正，四类 commit 分列 | 历史事实不被覆盖，数字一致 | T9 | 已修复 |
| P2-02 | 平台证据 A/B/C 残留 | 08 正文旧等级全部替换为四级制；PRIMARY=0 保持 | 无旧等级作权威 | T5 | 已修复 |
| P2-03 | ADR/RTM 联动 | 新增 ADR-SOC-027~029；本 §7 | 决策与实际修复一致 | T5 | 已修复 |
| P2-04 | Core 基线证据保护 | 矩阵 VERIFIED=0、最高 PARTIALLY_VERIFIED 保持不变 | 无新增原始证据不提升等级 | T6 | 已修复 |
| P2-05 | 公开仓库历史安全 | 3 处公开文档私有路径移除；.gitignore；T8 扫描 40 文件 0 命中；历史残留披露 | 当前树无凭证/私有路径，历史风险如实披露 | T8 | 已修复（历史残留披露） |

本轮修复的详细证据、命令与最终状态见 `SOC-0.1_FINAL_REMEDIATION_REPORT.md`、`SOC-0.1_FINAL_TEST_RESULTS.md` 与 `evidence/test-results/final-remediation/`。
