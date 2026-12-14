# SOC-0.1 最终测试结果（T1–T10）

| 字段 | 值 |
|---|---|
| 文档编号 | SOC-0.1-FINAL-TEST-001 |
| 任务 | SOC-0.1-FINAL-REMEDIATION-AND-ACCEPTANCE-001；SOC-0.1-FINAL-EVIDENCE-CLOSURE-001 |
| 执行日期 | 2026-12-14 |
| 执行目录 | 仓库根（路径已脱敏，见证据 `<REPO_ROOT>`） |
| 性质 | 契约层文档/证据测试（非业务代码测试）；EVIDENCE-CLOSURE-001 本轮**重新真实执行全部 T1–T10**，不继承旧 PASS |
| 汇总 | **10 / 10 PASS** |

> 每项测试均提供：测试编号、执行时间、目录、完整命令、工具及版本、实际输出、退出码、状态、证据文件。结构化原始结果见 `evidence/test-results/final-remediation/T1-T10_results.json`；逐项原始输出见对应证据文件。所有证据中的本地绝对路径已脱敏为 `<REPO_ROOT>` / `<LOCAL_PATH>` 占位符。

---

## 1. 测试环境

| 工具 | 版本 | 用途 |
|---|---|---|
| Python | 3.13.14 | 验证脚本 / 结构扫描 / 正则检查 |
| PyYAML | 6.0.2 | YAML 语法解析 |
| openapi-spec-validator | 0.7.1 | OpenAPI 3.0.3 规范验证（真正解析器） |
| jsonschema | 4.26.0 | 规范验证依赖 |
| Node.js | v22.23.4 | 第二验证器运行时 |
| @apidevtools/swagger-parser | 10.1.1 | $ref 解析交叉验证 |
| git | 随环境 | 变更范围 / remote 检查 |
| GitHub MCP connector | REST | 仓库 / 分支 / PR / commit 状态 |

验证器安装于隔离临时目录（`E:/soc-verify`），**未修改项目正式依赖、未提交进仓库**。

---

## 2. 逐项结果

### T1 — OpenAPI YAML 语法 + 3.0.3 规范验证：**PASS**
- 时间：2026-12-14T08:52:22+08:00；退出码 0
- 命令：`python <isolated>/full_validate.py <OPENAPI>`；工具见 §1
- 输出摘要：12 项检查（V1~V12）全部 PASS，`"failed": 0`；幂等策略实际断言 10/10 存在
- 交叉验证：swagger-parser 10.1.1 `SWAGGER_PARSER_VALIDATE=PASS version=3.0.3 paths=41`
- 说明：使用真正的 OpenAPI 3.0.3 解析器，**非正则/自制结构扫描**
- 证据：`T1_openapi_spec_validation.txt`、`openapi_full_validation.json`、`openapi_swagger_parser.txt`

### T2 — Schema/Response/Parameter/$ref 完整性：**PASS**
- 时间：2026-12-14T08:52:22+08:00；退出码 0
- 输出摘要：`total_refs=389 unresolved=0`；Request Schema 28 写操作带 body、0 坏引用；Response 引用 0 坏；Path 参数 0 缺失
- 证据：`T2_schema_ref_integrity.txt`

### T3 — 十二域 API Traceability 一致性：**PASS**
- 输出摘要：`domains=12 actual_ops=49 defined_entries=49 uncovered=0 dup=0`
- 证据：`T3_api_traceability.txt`

### T4 — Core Identity 边界与 Mock 标记：**PASS**
- 输出摘要：4 份文档命中 `MockIdentityAdapter`、`AWAITING_INTEGRATION_CONTRACT`、“禁止解码/不伪造”，边界一致
- 证据：`T4_core_identity_boundary.txt`

### T5 — 三类 SOC-1 Gate 一致性：**PASS**
- 输出摘要：跨 27 份 md 扫描，`NOT_AUTHORIZED`、`A 类/B 类/C 类`、`BLOCKED_EXTERNAL`、`BLOCKED_AUTH` 均存在且表述统一
- 证据：`T5_soc1_gate_consistency.txt`

### T6 — Core 基线证据等级：**PASS**
- 输出摘要：证据矩阵存在、`VERIFIED` 声明为“0 项”、最高 `PARTIALLY_VERIFIED`，无原始证据不提升等级
- 证据：`T6_core_baseline_evidence.txt`

### T7 — GitHub 文件数 / PR 差异 / 完整 SHA：**PASS**
- 输出摘要：main `f99ee66c…`、分支 HEAD `370c99d…`、PR open；changed_files=67 / added=67 / commits=8；分支 68 文件；本地与远程 68/68 逐字节一致
- 证据：`T7_github_state.txt` + `github_baseline_state.txt/json`

### T8 — 全量公开仓库与可达历史安全扫描：**PASS**
- 输出摘要：扫描 486 文件（当前树 + 9 个可达 commit 的 422 文件，不排除证据目录）；真实凭证 0；个人信息（邮箱 1 唯一值）已脱敏；内部路径当前树 0 / 历史 17；占位符误报分离
- 证据：`T8_full_repository_security_scan.md`、`history_security_scan.txt`

### T9 — Markdown 内部链接与文档引用：**PASS**
- 输出摘要：扫描全部 md 的相对链接，0 断链
- 证据：`T9_markdown_links.txt`

### T10 — 最终授权范围与 Git 提交合规：**PASS**
- 输出摘要：10 项结构化检查（工作树状态/授权文件范围/未改 main/未建 PR/未合并 PR/未碰 Core/无业务实现/无凭证写入/parent=最新 HEAD/未覆盖未知提交）；无法验证项标 NOT_VERIFIED
- 证据：`T10_final_scope_acceptance.md`

---

## 3. 说明与限制

1. T7 为提交前基线的 GitHub API 实测快照；本轮证据闭环提交后的最终 HEAD 以 GitHub API 实时值为准（自引用约束，不在报告内硬编码）。
2. T8 **不排除**证据目录自身，覆盖全部可达 commit；产物内本地路径与邮箱已统一脱敏；命令均正常完成，未将命令失败解释为无命中。
3. T10 的无法独立验证项标 NOT_VERIFIED，不自动 PASS。所有测试真实执行，无 `NOT_RUN` 冒充 PASS。
