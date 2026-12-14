# GCOS Social — 独立工作区

> 项目代号：GCOS-SOCIAL  
> 当前阶段：**SOC-0（项目初始化 / Core 基线接收核验 / Integration Contract 建立）**  
> 阶段状态：**IN_PROGRESS — 等待 GCOS Core 真实技术基线报告**  
> 文档版本：SOC-0 Draft 0.1  
> 最后更新：2026-12-14

---

## 1. 本工作区的定位

本工作区是 **GCOS Social 独立开发工作区**，与 GCOS Core 工作区物理隔离。

本工作区当前**不承载任何生产业务代码**，只承载 SOC-0 阶段的项目初始化、基线接收清单、集成契约草案、平台官方 API 能力核验与缺口登记。

### 硬性边界

| 事项 | 状态 |
|---|---|
| 修改 GCOS Core 工作区源码 | **禁止** |
| 连接 GCOS Core 生产数据库 | **禁止** |
| 连接任何真实生产社交平台账号 | **禁止** |
| 臆测 Core 的接口 / 表名 / 身份字段 / 认证方式 / 文件服务结构 | **禁止** |
| 大规模业务功能开发（SOC-2 及以后） | **未启动** |
| 真实资金操作 / 订阅购买 | **禁止** |

所有未确认信息在本工作区中统一标记 `UNKNOWN`、`AWAITING_CORE_BASELINE`、`NOT_APPROVED` 或 `BLOCKED_EXTERNAL`。

---

## 2. SOC-0 目标与完成条件

SOC-0 的目标只有三个：

1. **项目初始化**：建立独立目录结构、文档体系、证据归档机制。
2. **GCOS Core 技术基线接收与核验**：定义必须接收的基线项、接收格式与核验方法。由于 Core 基线报告尚未到位，本阶段只产出**接收清单与核验标准**，不产出任何被猜测填充的基线内容。
3. **Integration Contract 建立**：产出契约草案，所有依赖 Core 的字段保持 `TBD / UNKNOWN`，并明确冻结条件。

SOC-0 的完成条件（Gate）见 `docs/04-gates/SOC0_DELIVERY_MANIFEST.md`。  
**未通过独立审查前，不得启动 SOC-1。**

---

## 3. 目录导航

| 路径 | 用途 |
|---|---|
| `docs/00-overview/` | PRD 索引、产品边界、红线清单 |
| `docs/01-baseline/` | Core 技术基线接收报告与核验清单 |
| `docs/02-contracts/` | 集成契约、API 契约、数据所有权矩阵 |
| `docs/03-research/` | 平台能力矩阵、官方 API 证据记录 |
| `docs/04-gates/` | 缺口登记册、SOC-0 交付清单与审查入口 |
| `docs/05-architecture/` | 预留：SOC-1 架构设计（当前为空） |
| `docs/06-decisions/` | 预留：架构决策记录 ADR（当前为空） |
| `phases/SOC-1` … `phases/SOC-6` | 预留：各阶段实施目录（当前为空） |
| `evidence/core-baseline/` | 预留：Core 基线报告原件与核验记录 |
| `evidence/platform-docs/` | 预留：平台官方文档快照与证据 |

---

## 4. SOC-0 核心交付物

| # | 文件 | 状态 |
|---|---|---|
| 1 | `docs/01-baseline/GCOS_SOCIAL_CORE_BASELINE_REPORT.md` | Draft 0.1 — 等待 Core 基线填充 |
| 2 | `docs/02-contracts/GCOS_SOCIAL_INTEGRATION_CONTRACT.md` | Draft 0.1 — 未冻结 |
| 3 | `docs/02-contracts/GCOS_SOCIAL_API_CONTRACT.yaml` | Draft 0.1 — 未冻结 |
| 4 | `docs/02-contracts/GCOS_SOCIAL_DATA_OWNERSHIP.md` | Draft 0.1 — 部分 UNKNOWN |
| 5 | `docs/04-gates/GCOS_SOCIAL_GAP_REGISTER.md` | Draft 0.1 |
| 6 | `docs/03-research/PLATFORM_CAPABILITY_MATRIX.md` | Draft 0.1 — 待官方复核项已标注 |
| 7 | `docs/04-gates/SOC0_DELIVERY_MANIFEST.md` | 当前文件 |

---

## 5. 状态词汇表

| 标记 | 含义 |
|---|---|
| `UNKNOWN` | 尚未核实，禁止当作事实使用 |
| `AWAITING_CORE_BASELINE` | 必须由 GCOS Core 工作区提供后才能确认 |
| `TBD_BY_CONTRACT` | 需在 Integration Contract 冻结时确定 |
| `NOT_APPROVED` | 平台官方应用审核 / 权限未取得 |
| `BLOCKED_EXTERNAL` | 受外部依赖阻塞，非本工作区可解决 |
| `SUPPORTED_WITH_LIMITS` | 官方支持但有明确条件或限制 |
| `NOT_SUPPORTED` | 官方不支持，禁止以非官方方式绕过 |

---

## 6. 下一步

1. GCOS Core 工作区提供真实技术基线报告。
2. 将基线原件归档至 `evidence/core-baseline/`，逐项执行核验。
3. 将核验结果回填 `GCOS_SOCIAL_CORE_BASELINE_REPORT.md`。
4. 冻结 `GCOS_SOCIAL_INTEGRATION_CONTRACT.md` 与 `GCOS_SOCIAL_API_CONTRACT.yaml`。
5. 提交独立审查；审查通过后才能进入 SOC-1。
