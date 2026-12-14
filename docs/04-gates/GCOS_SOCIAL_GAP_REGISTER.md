# GCOS Social — 缺口登记册（Gap Register）

| 字段 | 值 |
|---|---|
| 文档编号 | GCOS-SOCIAL-GAP-001 |
| 版本 | Draft 0.1 |
| 阶段 | SOC-0 |
| 状态 | **OPEN — 等待 GCOS Core 基线报告与外部审核** |
| 最后更新 | 2026-12-14 |

---

## 1. 登记册用途

本登记册记录 SOC-0 阶段识别的所有未解决缺口。每个缺口必须有：

- 明确的解除条件。
- 明确的责任归属（当前多为 `UNKNOWN`）。
- 对后续阶段的影响评估。

缺口未解除前，相关设计保持 `UNKNOWN` / `TBD_BY_CONTRACT`，相关实现不得启动。

---

## 2. 缺口总览

| 类别 | 数量 | 状态 |
|---|---|---|
| A. Core 技术基线缺口 | 14 | 全部 OPEN |
| B. 平台能力 / 审核缺口 | 10 | 全部 OPEN |
| C. 架构与契约决策缺口 | 7 | 全部 OPEN |
| D. 外部环境阻塞 | 2 | 全部 OPEN |
| E. 合规与安全确认 | 4 | 全部 OPEN |

---

## 3. A 类 — Core 技术基线缺口

| ID | 缺口 | 对应基线项 | 影响 | 解除条件 | 状态 |
|---|---|---|---|---|---|
| GAP-A01 | 用户身份体系未定义（标识字段、签发方、有效期） | BL-01 | 所有 API 无法实现身份校验 | Core 提供源码与测试用例，核验 VERIFIED | OPEN |
| GAP-A02 | 商户身份体系未定义 | BL-02 | 资源归属无法确定 | Core 提供商户实体与关系定义 | OPEN |
| GAP-A03 | tenant_id 传递与 RLS 机制未定义 | BL-03 / BL-07 | 租户隔离无法实现与验证 | Core 提供中间件、RLS 策略、跨租户拒绝证据 | OPEN |
| GAP-A04 | RBAC 权限模型与校验接口未定义 | BL-04 | 六类角色无法映射 | Core 提供权限模型与校验 SDK | OPEN |
| GAP-A05 | API 认证与服务间调用规范未定义 | BL-05 | API 契约无法冻结 | Core 提供认证流程、错误码表、OpenAPI | OPEN |
| GAP-A06 | 文件服务接口与授权模型未定义 | BL-06 | 媒体上传无法实现；Instagram 公网 URL 要求无法满足 | Core 提供文件服务 API 与安全签名 URL 机制 | OPEN |
| GAP-A07 | 数据库选型 / 迁移工具 / 连接池未定义 | BL-07 | 持久化设计无法冻结 | Core 提供数据库与迁移规范 | OPEN |
| GAP-A08 | Outbox / 队列 / 后台任务基础设施未定义 | BL-08 | 发布任务、重试、死信无法设计 | Core 提供队列实现与幂等样例 | OPEN |
| GAP-A09 | 订阅校验接口未定义 | BL-09 | 模块准入校验无法实现 | Core 提供订阅状态查询接口 | OPEN |
| GAP-A10 | 额度规则权威归属与扣减 API 未定义 | BL-09 / C-09 | 存在双重记账风险 | 契约确定权威归属并冻结额度 API | OPEN |
| GAP-A11 | 前端嵌入方式与菜单注册未定义 | BL-10 | 原生集成设计无法冻结 | Core 提供路由与模块接入说明 | OPEN |
| GAP-A12 | 部署拓扑与环境隔离未定义 | BL-11 | 无法保证测试环境不连生产 | Core 提供部署架构与密钥注入规范 | OPEN |
| GAP-A13 | Phase36 / Phase37 收尾状态未知 | BL-12 | 排期依赖不可评估 | Core 提供状态说明 | OPEN |
| GAP-A14 | 事件机制、schema 版本、幂等约定未定义 | BL-13 | 转化与 Outbox 设计无法冻结 | Core 提供事件定义与 SDK | OPEN |

---

## 4. B 类 — 平台能力 / 审核缺口

| ID | 缺口 | 平台 | 影响 | 解除条件 | 状态 |
|---|---|---|---|---|---|
| GAP-B01 | Social 开发者应用未注册 | 全部 | 所有 Runtime 能力为 `NOT_CONFIGURED` | 完成应用注册并归档配置（不含密钥） | OPEN |
| GAP-B02 | 未提交平台审核 / 未获 Advanced Access | Meta 系列 | 评论、私讯、Webhook 不可用 | 通过 Meta App Review | OPEN — `NOT_APPROVED` |
| GAP-B03 | YouTube API 项目未验证 | YouTube | 上传视频强制 private | 通过 YouTube API 项目审核 | OPEN — `BLOCKED_EXTERNAL` |
| GAP-B04 | TikTok 应用未获 Direct Post 审核 | TikTok | 发布仅 SELF_ONLY | 通过 TikTok 审核 | OPEN — `BLOCKED_EXTERNAL` |
| GAP-B05 | TikTok 官方文档未直接核验 | TikTok | 能力矩阵可信度低 | 逐页直接核验官方 URL 并归档快照 | OPEN |
| GAP-B06 | Instagram Reels 支持表述矛盾 | Instagram | 内容类型适配规则不确定 | 以英文官方文档原文逐段复核 + 实测 | OPEN |
| GAP-B07 | YouTube 定时发布能力未确认 | YouTube | 定时发布设计不确定 | 官方页面复核 + 实测 | OPEN |
| GAP-B08 | 社交平台私讯 API 可用性未确认 | YouTube / TikTok | Inbox 范围不确定 | 官方页面复核 | OPEN |
| GAP-B09 | 平台能力判定所需地区限制数据缺失 | 全部 | 无法按地区判定能力 | 建立地区 × 平台 × 能力数据源 | OPEN |
| GAP-B10 | 未取得任何商户 OAuth 授权 | 全部 | 无法验证真实发布与数据链路 | 在隔离测试环境完成真实授权样本 | OPEN |

---

## 5. C 类 — 架构与契约决策缺口

| ID | 缺口 | 影响 | 解除条件 | 状态 |
|---|---|---|---|---|
| GAP-C01 | Integration Contract 14 项均未冻结 | 无法实现编码 | Core 基线核验通过 + 三方签署 | OPEN |
| GAP-C02 | API 契约路径 / 认证 / 错误码未冻结 | 前端无法对接 | 契约冻结 | OPEN |
| GAP-C03 | 数据模型字段级定义未冻结 | 无法写迁移 | 数据库设计阶段 + Core 基线 | OPEN |
| GAP-C04 | 指标口径归一化规则未定义 | 跨平台对比可能误导 | 定义 metric_definitions 并评审 | OPEN |
| GAP-C05 | 多平台额度扣减时点与失败返还规则未定义 | 账本不一致风险 | 产品配置 + Core 计费契约 | OPEN |
| GAP-C06 | Webhook 租户映射与验签策略未冻结 | 存在越权风险 | 契约冻结 + 测试用例 | OPEN |
| GAP-C07 | 契约测试 CT-01 ~ CT-10 未执行 | 无法证明兼容性 | 冻结后执行并归档日志 | OPEN |

---

## 6. D 类 — 外部环境阻塞

| ID | 缺口 | 影响 | 解除条件 | 状态 |
|---|---|---|---|---|
| GAP-D01 | 平台应用审核周期不可控 | SOC-3 / SOC-4 真实验证受阻 | 平台审核通过；未通过前保持 `BLOCKED_EXTERNAL` 标识 | OPEN |
| GAP-D02 | 商业授权 / 真实支付能力未启用 | 额度购买不可用 | 正式 Provider 与商业授权完成 | OPEN |

---

## 7. E 类 — 合规与安全确认

| ID | 缺口 | 影响 | 解除条件 | 状态 |
|---|---|---|---|---|
| GAP-E01 | 评论 / 私讯数据保留期限未定 | 隐私合规风险 | 法务 / 合规确认并写入契约 | OPEN |
| GAP-E02 | 跨境数据传输评估未完成 | 地区上线风险 | 完成评估并确定可用地区 | OPEN |
| GAP-E03 | 平台管理员访问私讯的授权流程未定 | 越权风险 | 定义最小权限 + 访问审计 + 合规依据 | OPEN |
| GAP-E04 | 独立安全审计执行主体未定 | SOC-6 准入不清 | Core 基线 BL-14 确认 | OPEN |

---

## 8. 缺口解除流程

```
发现缺口
   │
   ▼
登记到本文件（ID / 影响 / 解除条件 / 状态）
   │
   ▼
责任方提供可验证材料
   │
   ▼
核验（核验方法见 BASELINE_REPORT 第 3 节）
   │
   ├── 失败 → 保持 OPEN，记录失败原因
   │
   ▼
状态改为 RESOLVED，记录解除日期与证据路径
   │
   ▼
更新所有引用该缺口状态的文档
```

---

## 9. 当前 Gate 判定

| Gate 项 | 结果 |
|---|---|
| A 类缺口全部 RESOLVED | ❌ 0/14 |
| B 类中影响 SOC-1 的缺口已明确标识 | ✅ 已标识（全部 `NOT_APPROVED` / `BLOCKED_EXTERNAL`） |
| C 类缺口有明确解除路径 | ✅ 已定义 |
| D / E 类缺口不影响 SOC-0 交付完整性 | ✅ 不影响 |
| 可进入 SOC-1 | ❌ 不可（A 类未解除） |

**SOC-1 能力闸门（与 `docs/architecture/social-os/v1/17_SOC1_IMPLEMENTATION_TASKBOOK.md` §13 / `16_GAP_REGISTER.md` §8 统一）**：`SOC-1_STATUS: NOT_AUTHORIZED`。能力分三类——

- **A 可独立开发（Mock-only）**：领域模型、Workspace/Creator、内容、AI/媒体 Adapter、发布状态机、互动、Analytics、Growth Page 适配层、CRM、Growth Intelligence、队列——授权后可用明确标记的 Mock 在独立工作区推进。
- **B 等待 Core 契约（仅 Mock Adapter）**：Core Session 验证、Tenant/Merchant 映射、动态 RBAC、Core 商品/订单/支付/退款引用、订阅计费、W1/W3 契约——未验证不得宣称真实集成。
- **C 等待外部审核（闸门保持）**：真实账号授权/发布/评论私信/广告/平台数据/Provider——不得以 Mock 冒充生产能力。

统一规则：A 类与 B 类接口定义可在授权后独立推进；真实 Core 集成（B 类实现）与 C 类受各自 Gate 限制。本分类不授予 SOC-1 启动权限。
