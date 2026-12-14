# SOC-0.1 全量公开仓库安全扫描报告（T8）

| 字段 | 值 |
|---|---|
| 测试编号 | T8（SOC-0.1-FINAL-EVIDENCE-CLOSURE-001） |
| 执行时间 | 2026-12-14T09:51:10.262689+08:00 |
| 执行目录 | 仓库根（路径脱敏） |
| 工具 | python 3.13.14 + urllib + tarfile（正则分类扫描） |
| 退出码 | 0（扫描正常完成） |
| 判定 | PASS（无真实凭证） |

## 1. 扫描范围

- 当前分支全部公开文件：docs/、evidence/（**含 final-remediation/ 证据目录自身，未排除**）、README.md、.gitignore
- 全部可达 commit 的文件内容：遍历 9 个 commit 的 tarball 并逐文件扫描
- 提交元数据：全部 commit 的 author/committer 邮箱
- 累计扫描文件数：488（当前树 + 历史提交树）
- 历史提交文件数：422

## 2. 规则（分类）

| 类别 | 说明 | 处置 |
|---|---|---|
| REAL_CREDENTIAL | PAT/OAuth token/私钥/secret 赋值/Cookie | 发现即 FAIL，禁止写入日志与报告，要求撤销/轮换 |
| PERSONAL_INFO | 邮箱 | 分类披露；与真实凭证分开评估 |
| INTERNAL_PATH | 本地绝对路径/私有目录 | 分类披露；当前公开树应为 0 |
| PLACEHOLDER | 已脱敏占位符 | 误报，不计风险 |

## 3. 命中统计（分类，区分当前树与历史提交）

| 类别 | 合计 | 当前公开树 | 历史可达提交 |
|---|---|---|---|
| credential | 0 | 0 | 0 |
| personal | 0 | 0 | 0 |
| internal_path | 17 | 0 | 17 |
| placeholder | 130 | 31 | 99 |

区分结论：
- 当前工作树真实凭证：0；当前分支历史（可达提交）真实凭证：0。

## 4. 命中明细（分类处理）

### 4.1 真实凭证（REAL_CREDENTIAL）
0 命中。当前公开树与全部可达历史提交中未发现 PAT/OAuth token/私钥/secret 赋值/Cookie。
说明：对话中曾出现的 PAT 未写入任何仓库文件、历史提交或证据；应按已泄露处理并由用户撤销（见最终报告）。

### 4.2 个人信息（PERSONAL_INFO — 邮箱）
提交元数据邮箱：1 个唯一值（公开 Git 元数据，随 commit 天然公开，非凭证）。
隐私处置：本公开证据包内所有作者/提交者邮箱已脱敏为 `<AUTHOR_EMAIL_REDACTED>`；完整值仅存在于 GitHub commit 元数据（公开可查），不写入任何交付文件、日志或证据。
文件内邮箱命中：0 处（如来自本轮扫描的脱敏前基线快照，脱敏后在证据包中不再出现明文）。
评估：邮箱属个人信息而非凭证；与真实凭证分开评估。非本轮新增泄露，按隐私风险单独披露。

### 4.3 内部路径（INTERNAL_PATH）
当前公开树内部路径命中：**0**（应剔除自我引用证据目录中的脱敏占位符误报）。
历史可达提交内部路径命中：**17**（初始提交曾含内部工作日志；当前版本已删除）。
- [历史提交] 4a77cbeb:docs/04-gates/SOC0_DELIVERY_MANIFEST.md:9 | 工作区 | `<REPO_ROOT>` |
- [历史提交] 4a77cbeb:docs/architecture/social-os/v1/01_EXISTING_WORKSPACE_ASSESSMENT.md:8 | 检查对象 | `<REPO_ROOT>` |
- [历史提交] 4a77cbeb:docs/architecture/social-os/v1/SOC-0.1_AUDIT_REMEDIATION_REPORT.md:21 | 备份完整工作区 | ✅ | `<LOCAL_PATH> 文件，未覆盖原始交付） |
- [历史提交] 235919b7:docs/04-gates/SOC0_DELIVERY_MANIFEST.md:9 | 工作区 | `<REPO_ROOT>` |
- [历史提交] 235919b7:docs/architecture/social-os/v1/01_EXISTING_WORKSPACE_ASSESSMENT.md:8 | 检查对象 | `<REPO_ROOT>` |
- [历史提交] 235919b7:docs/architecture/social-os/v1/SOC-0.1_AUDIT_REMEDIATION_REPORT.md:21 | 备份完整工作区 | ✅ | `<LOCAL_PATH> 文件，未覆盖原始交付） |
- [历史提交] 9afb08a0:docs/04-gates/SOC0_DELIVERY_MANIFEST.md:9 | 工作区 | `<REPO_ROOT>` |
- [历史提交] 9afb08a0:docs/architecture/social-os/v1/01_EXISTING_WORKSPACE_ASSESSMENT.md:8 | 检查对象 | `<REPO_ROOT>` |
- [历史提交] 9afb08a0:docs/architecture/social-os/v1/20_DELIVERY_MANIFEST_SHA256.txt:3 # Workspace: <REPO_ROOT>/docs/architecture/social-os/v1
- [历史提交] 6840d8e1:.workbuddy/memory/2026-12-14.md:8 - 工作区 `<REPO_ROOT>` 从空目录建立完整结构（`docs/`、`phases/SOC-1..6`、`evidence/`）。
- [历史提交] 6840d8e1:docs/04-gates/SOC0_DELIVERY_MANIFEST.md:9 | 工作区 | `<REPO_ROOT>` |
- [历史提交] 6840d8e1:docs/architecture/social-os/v1/01_EXISTING_WORKSPACE_ASSESSMENT.md:8 | 检查对象 | `<REPO_ROOT>` |
- [历史提交] 6840d8e1:docs/architecture/social-os/v1/20_DELIVERY_MANIFEST_SHA256.txt:3 # Workspace: <REPO_ROOT>/docs/architecture/social-os/v1
- [历史提交] cf87f8b3:.workbuddy/memory/2026-12-14.md:8 - 工作区 `<REPO_ROOT>` 从空目录建立完整结构（`docs/`、`phases/SOC-1..6`、`evidence/`）。
- [历史提交] cf87f8b3:docs/04-gates/SOC0_DELIVERY_MANIFEST.md:9 | 工作区 | `<REPO_ROOT>` |
- [历史提交] cf87f8b3:docs/architecture/social-os/v1/01_EXISTING_WORKSPACE_ASSESSMENT.md:8 | 检查对象 | `<REPO_ROOT>` |
- [历史提交] cf87f8b3:docs/architecture/social-os/v1/20_DELIVERY_MANIFEST_SHA256.txt:3 # Workspace: <REPO_ROOT>/docs/architecture/social-os/v1
说明：当前树的命中均为已脱敏占位符被正则宽匹配捕获，非真实私有路径；历史提交中的内部路径为已知残留，是否 rewrite history 由产品负责人决定。

### 4.4 占位符（PLACEHOLDER — 误报）
130 处 `<REPO_ROOT>` / `<LOCAL_PATH>` 等占位符，为证据脱敏产物，不计风险。

## 5. 具体命中来源（文件级）

| 位置 | 类别 | 行 | 规则 | 片段（已脱敏） |
|---|---|---|---|---|
| docs\architecture\social-os\v1\SOC-0.1_FINAL_TEST_RESULTS.json | placeholder | 12 | PLACEHOLDER:redacted | "cwd": "<REPO_ROOT>", |
| docs\architecture\social-os\v1\SOC-0.1_FINAL_TEST_RESULTS.json | placeholder | 25 | PLACEHOLDER:redacted | "cwd": "<REPO_ROOT>", |
| docs\architecture\social-os\v1\SOC-0.1_FINAL_TEST_RESULTS.json | placeholder | 38 | PLACEHOLDER:redacted | "cwd": "<REPO_ROOT>", |
| docs\architecture\social-os\v1\SOC-0.1_FINAL_TEST_RESULTS.json | placeholder | 51 | PLACEHOLDER:redacted | "cwd": "<REPO_ROOT>", |
| docs\architecture\social-os\v1\SOC-0.1_FINAL_TEST_RESULTS.json | placeholder | 64 | PLACEHOLDER:redacted | "cwd": "<REPO_ROOT>", |
| docs\architecture\social-os\v1\SOC-0.1_FINAL_TEST_RESULTS.json | placeholder | 77 | PLACEHOLDER:redacted | "cwd": "<REPO_ROOT>", |
| docs\architecture\social-os\v1\SOC-0.1_FINAL_TEST_RESULTS.json | placeholder | 90 | PLACEHOLDER:redacted | "cwd": "<REPO_ROOT>", |
| docs\architecture\social-os\v1\SOC-0.1_FINAL_TEST_RESULTS.json | placeholder | 103 | PLACEHOLDER:redacted | "cwd": "<REPO_ROOT>", |
| docs\architecture\social-os\v1\SOC-0.1_FINAL_TEST_RESULTS.json | placeholder | 116 | PLACEHOLDER:redacted | "cwd": "<REPO_ROOT>", |
| docs\architecture\social-os\v1\SOC-0.1_FINAL_TEST_RESULTS.json | placeholder | 129 | PLACEHOLDER:redacted | "cwd": "<REPO_ROOT>", |
| docs\architecture\social-os\v1\SOC-0.1_FINAL_TEST_RESULTS.md | placeholder | 8 | PLACEHOLDER:redacted | | 执行目录 | 仓库根（路径已脱敏，见证据 `<REPO_ROOT>`） | |
| docs\architecture\social-os\v1\SOC-0.1_FINAL_TEST_RESULTS.md | placeholder | 12 | PLACEHOLDER:redacted | > 每项测试均提供：测试编号、执行时间、目录、完整命令、工具及版本、实际输出、退出码、状态、证据文件。结构化原始结果见 `evidence/test-results/final-remediation/T1-T10_results.json`；逐项原始输出见对应证据文件。所有证据中的本地绝对路径已脱敏为 `<REPO_ |
| docs\architecture\social-os\v1\SOC-0.1_FINAL_TEST_RESULTS.md | placeholder | 12 | PLACEHOLDER:redacted | > 每项测试均提供：测试编号、执行时间、目录、完整命令、工具及版本、实际输出、退出码、状态、证据文件。结构化原始结果见 `evidence/test-results/final-remediation/T1-T10_results.json`；逐项原始输出见对应证据文件。所有证据中的本地绝对路径已脱敏为 `<REPO_ |
| evidence\test-results\final-remediation\history_security_scan.txt | placeholder | 28 | PLACEHOLDER:redacted | private_path(<LOCAL_PATH> —— 含 1 处内部工作区路径，无真实凭证。 |
| evidence\test-results\final-remediation\history_security_scan.txt | placeholder | 35 | PLACEHOLDER:redacted | - evidence/test-results/final-remediation/ 所有文件已脱敏（<REPO_ROOT>/<LOCAL_PATH> 占位符）， |
| evidence\test-results\final-remediation\history_security_scan.txt | placeholder | 35 | PLACEHOLDER:redacted | - evidence/test-results/final-remediation/ 所有文件已脱敏（<REPO_ROOT>/<LOCAL_PATH> 占位符）， |
| evidence\test-results\final-remediation\openapi_full_validate_script.py | placeholder | 2 | PLACEHOLDER:redacted | sys.path.insert(0, '<LOCAL_PATH>') |
| evidence\test-results\final-remediation\openapi_full_validate_script.py | placeholder | 40 | PLACEHOLDER:redacted | refs = re.findall(r"\$re<LOCAL_PATH>'\"]?#/components/([A-Za-z]+)/([A-Za-z0-9_]+)", raw) |
| evidence\test-results\final-remediation\openapi_structural_scan_script.py | placeholder | 2 | PLACEHOLDER:redacted | sys.path.insert(0, '<LOCAL_PATH>') |
| evidence\test-results\final-remediation\T1-T10_results.json | placeholder | 7 | PLACEHOLDER:redacted | "cwd": "<REPO_ROOT>", |
| evidence\test-results\final-remediation\T1-T10_results.json | placeholder | 20 | PLACEHOLDER:redacted | "cwd": "<REPO_ROOT>", |
| evidence\test-results\final-remediation\T1-T10_results.json | placeholder | 33 | PLACEHOLDER:redacted | "cwd": "<REPO_ROOT>", |
| evidence\test-results\final-remediation\T1-T10_results.json | placeholder | 46 | PLACEHOLDER:redacted | "cwd": "<REPO_ROOT>", |
| evidence\test-results\final-remediation\T1-T10_results.json | placeholder | 59 | PLACEHOLDER:redacted | "cwd": "<REPO_ROOT>", |
| evidence\test-results\final-remediation\T1-T10_results.json | placeholder | 72 | PLACEHOLDER:redacted | "cwd": "<REPO_ROOT>", |
| evidence\test-results\final-remediation\T1-T10_results.json | placeholder | 85 | PLACEHOLDER:redacted | "cwd": "<REPO_ROOT>", |
| evidence\test-results\final-remediation\T1-T10_results.json | placeholder | 98 | PLACEHOLDER:redacted | "cwd": "<REPO_ROOT>", |
| evidence\test-results\final-remediation\T1-T10_results.json | placeholder | 111 | PLACEHOLDER:redacted | "cwd": "<REPO_ROOT>", |
| evidence\test-results\final-remediation\T1-T10_results.json | placeholder | 124 | PLACEHOLDER:redacted | "cwd": "<REPO_ROOT>", |
| evidence\test-results\final-remediation\T10_git_scope.txt | placeholder | 26 | PLACEHOLDER:redacted | origin	http<LOCAL_PATH> (fetch) |
| evidence\test-results\final-remediation\T10_git_scope.txt | placeholder | 27 | PLACEHOLDER:redacted | origin	http<LOCAL_PATH> (push) |
| 370c99d1:docs/architecture/social-os/v1/SOC-0.1_FINAL_TEST_RESULTS.md | placeholder | 8 | PLACEHOLDER:redacted | | 执行目录 | 仓库根（路径已脱敏，见证据 `<REPO_ROOT>`） | |
| 370c99d1:docs/architecture/social-os/v1/SOC-0.1_FINAL_TEST_RESULTS.md | placeholder | 12 | PLACEHOLDER:redacted | > 每项测试均提供：测试编号、执行时间、目录、完整命令、工具及版本、实际输出、退出码、状态、证据文件。结构化原始结果见 `evidence/test-results/final-remediation/T1-T10_results.json`；逐项原始输出见对应证据文件。所有证据中的本地绝对路径已脱敏为 `<REPO_ |
| 370c99d1:docs/architecture/social-os/v1/SOC-0.1_FINAL_TEST_RESULTS.md | placeholder | 12 | PLACEHOLDER:redacted | > 每项测试均提供：测试编号、执行时间、目录、完整命令、工具及版本、实际输出、退出码、状态、证据文件。结构化原始结果见 `evidence/test-results/final-remediation/T1-T10_results.json`；逐项原始输出见对应证据文件。所有证据中的本地绝对路径已脱敏为 `<REPO_ |
| 370c99d1:evidence/test-results/final-remediation/T1-T10_results.json | placeholder | 7 | PLACEHOLDER:redacted | "cwd": "<REPO_ROOT>", |
| 370c99d1:evidence/test-results/final-remediation/T1-T10_results.json | placeholder | 8 | PLACEHOLDER:redacted | "command": "<LOCAL_PATH> <LOCAL_PATH> <REPO_ROOT>\\docs\\architecture\\social-os\\v1\\06_OPENAPI.yaml", |
| 370c99d1:evidence/test-results/final-remediation/T1-T10_results.json | placeholder | 8 | PLACEHOLDER:redacted | "command": "<LOCAL_PATH> <LOCAL_PATH> <REPO_ROOT>\\docs\\architecture\\social-os\\v1\\06_OPENAPI.yaml", |
| 370c99d1:evidence/test-results/final-remediation/T1-T10_results.json | placeholder | 8 | PLACEHOLDER:redacted | "command": "<LOCAL_PATH> <LOCAL_PATH> <REPO_ROOT>\\docs\\architecture\\social-os\\v1\\06_OPENAPI.yaml", |
| 370c99d1:evidence/test-results/final-remediation/T1-T10_results.json | placeholder | 19 | PLACEHOLDER:redacted | "cwd": "<REPO_ROOT>", |
| 370c99d1:evidence/test-results/final-remediation/T1-T10_results.json | placeholder | 20 | PLACEHOLDER:redacted | "command": "python <LOCAL_PATH> <OPENAPI>  (checks V3,V5,V6,V7)", |
| 370c99d1:evidence/test-results/final-remediation/T1-T10_results.json | placeholder | 31 | PLACEHOLDER:redacted | "cwd": "<REPO_ROOT>", |
| 370c99d1:evidence/test-results/final-remediation/T1-T10_results.json | placeholder | 32 | PLACEHOLDER:redacted | "command": "python <LOCAL_PATH> <OPENAPI>  (check V12)", |
| 370c99d1:evidence/test-results/final-remediation/T1-T10_results.json | placeholder | 43 | PLACEHOLDER:redacted | "cwd": "<REPO_ROOT>", |
| 370c99d1:evidence/test-results/final-remediation/T1-T10_results.json | placeholder | 55 | PLACEHOLDER:redacted | "cwd": "<REPO_ROOT>", |
| 370c99d1:evidence/test-results/final-remediation/T1-T10_results.json | placeholder | 67 | PLACEHOLDER:redacted | "cwd": "<REPO_ROOT>", |
| 370c99d1:evidence/test-results/final-remediation/T1-T10_results.json | placeholder | 79 | PLACEHOLDER:redacted | "cwd": "<REPO_ROOT>", |
| 370c99d1:evidence/test-results/final-remediation/T1-T10_results.json | placeholder | 82 | PLACEHOLDER:redacted | "output": "T7 — GitHub 文件数 / PR 差异 / 完整 SHA（基线快照，最终提交后需重新核验）\n数据来源：GitHub REST API / Git Data API（未使用短 SHA）\n核验时间：2026-12-14\n\n仓库：kelander091190-netizen/GCOS-S |
| 370c99d1:evidence/test-results/final-remediation/T1-T10_results.json | placeholder | 91 | PLACEHOLDER:redacted | "cwd": "<REPO_ROOT>", |
| 370c99d1:evidence/test-results/final-remediation/T1-T10_results.json | placeholder | 103 | PLACEHOLDER:redacted | "cwd": "<REPO_ROOT>", |
| 370c99d1:evidence/test-results/final-remediation/T1-T10_results.json | placeholder | 115 | PLACEHOLDER:redacted | "cwd": "<REPO_ROOT>", |
| 370c99d1:evidence/test-results/final-remediation/T1-T10_results.json | placeholder | 118 | PLACEHOLDER:redacted | "output": "## soc-0.1/architecture-freeze\n M .workbuddy/memory/2026-12-14.md\n M docs/01-baseline/GCOS_SOCIAL_CORE_BASELINE_REPORT.md\n M docs/02-contracts/GCO |
| 370c99d1:evidence/test-results/final-remediation/T1-T10_results.json | placeholder | 118 | PLACEHOLDER:redacted | "output": "## soc-0.1/architecture-freeze\n M .workbuddy/memory/2026-12-14.md\n M docs/01-baseline/GCOS_SOCIAL_CORE_BASELINE_REPORT.md\n M docs/02-contracts/GCO |
| 370c99d1:evidence/test-results/final-remediation/T10_git_scope.txt | placeholder | 26 | PLACEHOLDER:redacted | origin	http<LOCAL_PATH> (fetch) |
| 370c99d1:evidence/test-results/final-remediation/T10_git_scope.txt | placeholder | 27 | PLACEHOLDER:redacted | origin	http<LOCAL_PATH> (push) |
| 370c99d1:evidence/test-results/final-remediation/T1_openapi_spec_validation.txt | placeholder | 1 | PLACEHOLDER:redacted | $ <LOCAL_PATH> <LOCAL_PATH> <REPO_ROOT>\docs\architecture\social-os\v1\06_OPENAPI.yaml |
| 370c99d1:evidence/test-results/final-remediation/T1_openapi_spec_validation.txt | placeholder | 1 | PLACEHOLDER:redacted | $ <LOCAL_PATH> <LOCAL_PATH> <REPO_ROOT>\docs\architecture\social-os\v1\06_OPENAPI.yaml |
| 370c99d1:evidence/test-results/final-remediation/T1_openapi_spec_validation.txt | placeholder | 1 | PLACEHOLDER:redacted | $ <LOCAL_PATH> <LOCAL_PATH> <REPO_ROOT>\docs\architecture\social-os\v1\06_OPENAPI.yaml |
| 370c99d1:evidence/test-results/final-remediation/T7_github_state.txt | placeholder | 6 | PLACEHOLDER:redacted | PR #1: http<LOCAL_PATH> |
| 370c99d1:evidence/test-results/final-remediation/history_security_scan.txt | placeholder | 28 | PLACEHOLDER:redacted | private_path(<LOCAL_PATH> —— 含 1 处内部工作区路径，无真实凭证。 |
| 370c99d1:evidence/test-results/final-remediation/history_security_scan.txt | placeholder | 35 | PLACEHOLDER:redacted | - evidence/test-results/final-remediation/ 所有文件已脱敏（<REPO_ROOT>/<LOCAL_PATH> 占位符）， |

## 6. 结论

- 真实凭证：0（PASS）
- 个人信息：0 处邮箱命中，均为公开 Git 元数据作者邮箱，非凭证，单独披露。
- 内部路径：历史残留已在当前版本移除；是否 rewrite history 由产品负责人决定，本任务不擅自重写。
- 扫描未排除证据目录自身；命令均正常完成，未将命令失败解释为无命中。
- 未发现需本任务撤销的真实有效凭证；对话中出现过的 PAT 由用户自行撤销/轮换。