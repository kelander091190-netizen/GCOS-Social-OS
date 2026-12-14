# 15 — 测试策略与验收标准（WP-H）

| 字段 | 值 |
|---|---|
| 文档编号 | SOC-0.1-TEST-001 |
| 阶段 | SOC-0.1 |
| 状态 | PROPOSED — 待独立审计 |
| 原则 | 所有外部 Provider 必须清楚标记 Mock/Sandbox，不得冒充真实平台验证 |

---

## 1. 测试分层

```
E2E 测试（关键业务闭环）
  ↑
安全 / 性能 / 故障恢复测试
  ↑
API 集成测试（真实测试库）
  ↑
契约测试（Adapter / OpenAPI / 事件）
  ↑
单元测试（仓储层 Mock，快速）
```

---

## 2. 单元测试

- 模拟仓储层，保持快速。
- 覆盖：状态机转换、业务规则、指标口径计算、归因模型、权限判断逻辑、错误映射。
- 不为速度在集成测试里 mock 服务层（Master Architecture 注意事项对应）。
- 领域层（packages/domain）为纯 TS，无框架依赖，便于单测。

---

## 3. API 集成测试

- 使用真实测试数据库（容器或事务回滚），不 mock 服务层。
- 覆盖 06_OPENAPI 中每个端点：
  - 认证（有效/过期/撤销会话）。
  - 权限（角色 × 端点矩阵）。
  - DTO 校验（非法输入 400）。
  - 幂等（相同 Idempotency-Key）。
  - 分页（cursor/limit）。
  - 错误结构（ApiError，无堆栈）。
- 请求 ID 贯穿验证。

---

## 4. 数据库隔离测试（强制）

| 测试 | 期望 |
|---|---|
| workspace A 读 workspace B 内容 | 失败（404/无数据） |
| workspace A 写 workspace B 资源 | 失败 |
| tenant A 读 tenant B 任意表 | 失败 |
| 缺少租户上下文的查询 | fail-closed（RLS 拒绝） |
| 运行时角色 BYPASSRLS | 不存在 |
| 连接池上下文泄漏 | 不存在（事务结束重置） |
| 后台任务跨工作空间读取 | 失败 |
| Webhook 无账号映射访问数据 | 失败 |

---

## 5. RLS 测试

- 验证策略：每个含 workspace_id/core_tenant_id 的表。
- SET LOCAL 上下文后可见本租户数据；不设置则查询为空或被拒。
- 跨租户 UPDATE/DELETE 均失败。
- 事务回滚后上下文不残留。

---

## 6. 平台 Adapter Contract Tests

- 每个 Adapter 实现统一接口契约测试（authorize / publish / getPublishStatus / fetchAnalytics / handleWebhook / validateContent 等）。
- 使用 **Mock/Sandbox Provider**，明确标记，不连真实平台。
- 验证：不支持能力返回明确状态（SUPPORTED/LIMITED/MANUAL_REQUIRED/UNAVAILABLE/UNKNOWN），不返回假成功。
- 验证：平台特殊字段不污染通用模型。
- 真实平台验证必须在应用审核通过 + 真实授权后单独进行，且明确标注（见 08 CAP-06）。

---

## 7. AI Provider Mock Tests

- Mock LLM/STT/TTS/Translation/Video Provider。
- 验证 Adapter 可替换、模型不写死。
- 验证任务记录（provider/model/成本/版本/确认状态）。
- 验证人工控制：AI 结果默认草稿，高风险动作需确认。
- Mock 与真实严格区分标记，不冒充。

---

## 8. 媒体处理测试

- 分片上传、断点续传、完整性校验。
- MIME/类型双重校验；病毒扫描 Mock（CLEAN/REJECTED）。
- 未 CLEAN 文件无法下载/发布。
- 转码/缩略图变体生成（Mock 或本地 FFmpeg 测试样本）。
- 签名 URL 时效与状态校验。
- 异步流水线不阻塞 HTTP。

---

## 9. 发布幂等测试

| 场景 | 期望 |
|---|---|
| 相同 idempotency_key 重复请求 | 返回首次结果，不重复发布 |
| 三平台部分成功 | 三个独立任务，状态分别正确 |
| API ACCEPTED 后未 VERIFIED | 不标 PUBLISHED |
| 超时结果未知 | 先回查，不重发；无回查→UNKNOWN |
| Worker 重启 | 任务可恢复，不重复提交 |
| 队列重复消息 | 幂等消费，不重复发布 |
| 取消排期 | 未执行任务可取消，已执行不可 |
| 平台限流 | 退避重试，不绕过 |

---

## 10. Outbox 与 Queue 测试

- 业务数据与 Outbox 同事务：失败回滚两者，成功两者都在。
- 重复 event_id 不产生重复副作用。
- 乱序事件可处理。
- 死信可定位与重放。
- Worker 崩溃恢复。
- Webhook 验签与重放保护、幂等去重。

---

## 11. E2E 测试（关键闭环）

覆盖 Master Architecture 第 4、10 部分闭环：

1. 创建 workspace → 创作者档案 → 连接（Mock）→ 内容 → AI 生产（Mock）→ 多平台排期发布（Mock）→ 发布核验 → 表现数据（Mock）→ Growth Page 访问 → 询单 → Lead → Opportunity → 订单引用（Core Mock）→ 归因 → 增长建议。
2. 互动处理 → 转线索闭环。
3. 广告草稿 → 授权 → 提交（Mock/Sandbox）→ 表现同步 → 归因。

> E2E 中的外部平台与 Core 均以 Mock/Sandbox 实现，明确标记；真实链路在集成阶段单独验证。

---

## 12. 安全测试

- 越权访问（横向 workspace/tenant、纵向角色）。
- Token 泄露扫描（日志、响应、任务消息、URL、localStorage 检查）。
- 私有媒体未授权访问。
- 未扫描文件公开使用。
- 重复任务重复发布。
- Webhook 签名绕过/重放。
- 高风险操作无审计。
- CSRF/XSS/SSRF 基础用例。
- 依赖漏洞扫描（SCA）。

---

## 13. 性能测试

- API 延迟与错误率基线。
- 队列积压与 Worker 吞吐。
- 媒体处理耗时。
- 大文件上传/转码资源占用。
- 数据库慢查询（N+1 检测）。
- 缓存命中率。
- 并发发布（限流内）。

---

## 14. 故障恢复测试

- 数据库备份恢复演练（有备份文件 ≠ 有恢复能力）。
- 对象存储恢复。
- 凭证密钥恢复。
- Worker/队列崩溃恢复。
- 平台 API 超时与限流恢复。
- 恢复后数据一致性检查。
- RPO/RTO 目标验证（目标值待定，进 Gap）。

---

## 15. 验收标准（对齐 Master Architecture 20.3）

### 功能验收
十二域核心流程可用；发布状态区分 accepted/published/verified；Growth Page/CRM/归因/建议可用；广告按能力开放。

### 安全验收
跨 workspace/tenant 失败；未授权不可发布/改预算；Token 不泄露；私有媒体不可访问；未扫描文件不可用；重复消费不重复发布；Webhook 有验签与重放保护；高风险有审计。

### 可靠性验收
Worker 崩溃可恢复；重复消息安全；超时不重复发布；授权过期可识别；同步失败可重试；死信可处理；备份可恢复；监控告警到位。

### 商业验收
自有页面访问可追踪；询单成线索；线索关联来源；订单引用 Core；归因可解释；广告费与服务费分离；用量可计量；收费只走 Core。

---

## 16. 测试证据要求

每项验收保留：源码位置、测试代码、原始日志、数据库验证结果、截图（UI）、失败场景证据、最终状态。**不得仅提交 AI 自生成的 PASS 报告。**

---

## 17. SOC-0.1 审计修复测试执行记录（P1/P2 修复）

本节为 SOC-0.1 审计修复阶段新增的**契约层文档测试**（非业务代码测试）。十项测试的真实命令、结果、失败信息、修复记录与最终状态统一记录在 `SOC-0.1_AUDIT_REMEDIATION_REPORT.md` §6。要点：

1. OpenAPI YAML 语法验证（结构扫描：缩进/重复键/引用目标）。
2. OpenAPI Schema 与引用完整性（49 个 $ref 全部解析）。
3. API 路径与产品需求追溯（`x-api-traceability` 覆盖 SOC-01~SOC-12）。
4. Core Identity Mock 边界（09 §1.1 六条 + 03/06/契约一致）。
5. SOC-1 Gate 一致性（四类文档 A/B/C 闸门统一）。
6. Core 基线证据状态（矩阵 VERIFIED 0、最高 PARTIALLY_VERIFIED）。
7. 文件数量与 Commit SHA（以 GitHub API 返回为准）。
8. 敏感信息扫描（交付文件凭证零命中）。
9. Markdown 链接与文档引用检查。
10. Git diff 与提交范围检查（更新原 PR #1，不新建）。

未实际执行的测试在审计报告中标记 `NOT_RUN`，不以 PASS 代替。

---

## 18. 最终修复阶段 T1–T10 真实执行结果（SOC-0.1-FINAL-REMEDIATION-AND-ACCEPTANCE-001）

本轮按任务书 P1 要求**重新真实执行**全部十项契约层测试，不继承旧 PASS。原始命令、工具版本、退出码、完整输出与证据文件见：

- 结构化结果：`evidence/test-results/final-remediation/T1-T10_results.json`
- 逐项原始输出：`evidence/test-results/final-remediation/T1_*.txt` ~ `T10_*.txt`
- 人类可读汇总：`SOC-0.1_FINAL_TEST_RESULTS.md`

| 测试 | 验收内容 | 结果 | 证据文件 |
|---|---|---|---|
| T1 | OpenAPI YAML + 3.0.3 规范验证（双验证器 + 12 项检查） | PASS | T1_openapi_spec_validation.txt |
| T2 | Schema/Response/Parameter/$ref 完整性 | PASS | T2_schema_ref_integrity.txt |
| T3 | 十二域 API Traceability 一致性（49/49） | PASS | T3_api_traceability.txt |
| T4 | Core Identity 边界与 Mock 标记 | PASS | T4_core_identity_boundary.txt |
| T5 | 三类 SOC-1 Gate 一致性 | PASS | T5_soc1_gate_consistency.txt |
| T6 | Core 基线证据等级（VERIFIED=0） | PASS | T6_core_baseline_evidence.txt |
| T7 | GitHub 文件数/PR 差异/完整 SHA | PASS | T7_github_state.txt |
| T8 | 凭证/私有路径扫描（40 文件 0 命中） | PASS | T8_credential_scan.txt |
| T9 | Markdown 链接与文档引用 | PASS | T9_markdown_links.txt |
| T10 | Git 变更范围与授权边界（remote 无凭证） | PASS | T10_git_scope.txt |

注意：T1 的 OpenAPI 规范验证使用真正的 `openapi-spec-validator 0.7.1` 与 `@apidevtools/swagger-parser 10.1.1`，**不是正则或自制结构扫描**；结构扫描（V3~V12）作为补充检查，与规范验证互补。
