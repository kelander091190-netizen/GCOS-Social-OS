# GCOS Social — 独立工作区

> 项目代号：GCOS-SOCIAL  
> 当前阶段：**SOC-0.2（独立审计、问题修复与 SOC-1 开发准入准备）**  
> 阶段状态：**SOC0/SOC0.1/SOC0.2 文档交付 COMPLETE；SOC-1 NOT_AUTHORIZED（等待产品负责人明确授权）**  
> 文档版本：SOC-0.2 Audit 1.0  
> 最后更新：2026-12-14

---

## 0. 状态定义（唯一权威，任务书 A 统一）

| 阶段 | 状态 | 含义 |
|---|---|---|
| SOC-0 | `SOC0_DOCUMENT_DELIVERY_COMPLETE` | 文档已交付；Core 基线原件仍待归档（Gate 阻塞项保留） |
| SOC-0.1 | `SOC01_DOCUMENT_DELIVERY_COMPLETE` | 架构冻结文档与契约交付完成，`PASS_WITH_GAPS` |
| SOC-0.2 | `SOC02_INDEPENDENT_AUDIT_COMPLETE` | 独立审计与准入准备完成（见 `docs/soc-0.2/`） |
| SOC-1 | `NOT_AUTHORIZED` | 等待产品负责人明确授权；授权前不得创建业务工程代码、不得执行 Migration |

> **"文档交付 COMPLETE" ≠ "SOC-1 已授权"**，两者是不同维度。任何文档不得用一个 COMPLETE 概括阶段状态与准入状态。

---

## 1. 本工作区的定位

本工作区是 **GCOS Social 独立开发工作区**，与 GCOS Core 工作区物理隔离。

本工作区当前**不承载任何生产业务代码**，只承载阶段文档、架构契约、平台官方 API 证据、独立审计与缺口登记。

### 硬性边界

| 事项 | 状态 |
|---|---|
| 修改 GCOS Core 工作区源码 | **禁止** |
| 连接 GCOS Core 生产数据库 | **禁止** |
| 连接任何真实生产社交平台账号 | **禁止** |
| 臆测 Core 的接口 / 表名 / 身份字段 / 认证方式 / 文件服务结构 | **禁止** |
| 大规模业务功能开发（SOC-2 及以后） | **未启动** |
| SOC-1 业务工程代码 / Migration（未授权） | **禁止** |
| 真实资金操作 / 订阅购买 | **禁止** |

所有未确认信息在本工作区中统一标记 `UNKNOWN`、`AWAITING_CORE_BASELINE`、`NOT_APPROVED`、`BLOCKED_EXTERNAL`、`NOT_VERIFIED` 或 `BLOCKED_AUTH`。

---

## 2. 阶段路线与完成条件

- SOC-0：项目初始化、Core 基线接收清单、Integration Contract 草案。Gate 见 `docs/04-gates/SOC0_DELIVERY_MANIFEST.md`。
- SOC-0.1：架构冻结（21 份文档 + ADR/RTM/Manifest），交付 `PASS_WITH_GAPS`，详见 `docs/architecture/social-os/v1/SOC-0.1_FINAL_DELIVERY_REPORT.md`。
- SOC-0.2：独立工程审计、Core 集成/架构/平台/安全核验、缺口收敛、SOC-1 任务书完善，详见 `docs/soc-0.2/`。
- SOC-1：**NOT_AUTHORIZED**，须独立审计 + 产品负责人单独授权。

**未通过独立审查并获得明确授权前，不得启动 SOC-1。**

---

## 3. 目录导航

| 路径 | 用途 |
|---|---|
| `docs/00-overview/` | PRD 索引、产品边界、红线清单 |
| `docs/01-baseline/` | Core 基线接收报告、证据矩阵（VERIFIED=0） |
| `docs/02-contracts/` | 集成契约、API 契约、数据所有权矩阵 |
| `docs/03-research/` | 平台能力矩阵、官方 API 证据记录 |
| `docs/04-gates/` | 缺口登记册、SOC-0 交付清单与审查入口 |
| `docs/architecture/social-os/v1/` | SOC-0.1 架构冻结交付物（01~20 + 报告） |
| `docs/soc-0.2/` | SOC-0.2 独立审计报告（10 份） |
| `phases/SOC-1` … `phases/SOC-6` | 预留：各阶段实施目录（当前为空） |
| `evidence/core-baseline/` | 预留：Core 基线报告原件（当前未归档） |
| `evidence/platform-docs/` | 平台官方文档证据（四级分级） |
| `evidence/test-results/` | T1–T10 原始测试证据、安全扫描 |

---

## 4. 交付与审阅

- GitHub 仓库：`kelander091190-netizen/GCOS-Social-OS`
- PR #1：SOC-0.1 架构冻结交付（open，未合并），供独立审阅。
- SOC-0.2：独立分支 + 独立 PR（不合并 PR #1）。
- 原始 PRD 待归档到 `docs/00-overview/GCOS_SOCIAL_PRD_V1.0.md`（当前 `PENDING_ARCHIVE`）。

---

## 5. 状态词汇表

| 标记 | 含义 |
|---|---|
| `UNKNOWN` | 尚未核实，禁止当作事实使用 |
| `AWAITING_CORE_BASELINE` | 必须由 GCOS Core 工作区提供后才能确认 |
| `NOT_VERIFIED` | 声称存在但无支撑材料 |
| `PARTIALLY_VERIFIED` | 仅有间接转述（Master Architecture），非原始证据 |
| `VERIFIED` | 有原始证据（源码/原件/可运行契约）直接核验（当前 Core=0 项） |
| `TBD_BY_CONTRACT` | 需在 Integration Contract 冻结时确定 |
| `NOT_APPROVED` | 平台官方应用审核 / 权限未取得 |
| `BLOCKED_EXTERNAL` | 受外部依赖阻塞，非本工作区可解决 |
| `BLOCKED_AUTH` | 需授权才能核验（Core 私有资源） |
| `NOT_AUTHORIZED` | SOC-1 未获产品负责人授权 |
| `SUPPORTED_WITH_LIMITS` | 官方支持但有明确条件或限制 |
| `NOT_SUPPORTED` | 官方不支持，禁止以非官方方式绕过 |

---

## 6. 下一步

1. 产品负责人审阅 SOC-0.2 独立审计结论（`docs/soc-0.2/SOC02_FINAL_ACCEPTANCE_REPORT.md`）。
2. 归档《GCOS Core 技术基线报告》原件，逐项升级 Core 证据矩阵（当前 VERIFIED=0）。
3. 明确 9 项设计未决事项（GAP-019~027）。
4. 完成立即动作：撤销已泄露 PAT、决定仓库可见性。
5. 若决定推进：产品负责人**单独明确授权** SOC-1；否则保持 `NOT_AUTHORIZED`。
