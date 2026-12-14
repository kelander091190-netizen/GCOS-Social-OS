# 13 — 创作者反馈系统与增长智能（WP-G / 3）

| 字段 | 值 |
|---|---|
| 文档编号 | SOC-0.1-FEEDBACK-001 |
| 阶段 | SOC-0.1 |
| 状态 | PROPOSED — 待独立审计 |
| 依据 | Master Architecture 第 7.3、7.4、8.4 部分 |

---

## 1. 五层反馈架构（Master Architecture 7.3）

| 层级 | 领域 | 解决的问题 | 主要数据 | 来源 |
|---|---|---|---|---|
| L1 | Publishing Intelligence | 内容到底有没有发布成功？ | 发布状态、回执、核验 | OFFICIAL_API / WEBHOOK |
| L2 | Engagement Intelligence | 用户是否与内容互动？ | 评论、提及、互动事件 | OFFICIAL_API / WEBHOOK / MANUAL |
| L3 | Performance Intelligence | 内容实际表现如何？ | 播放/互动/点击/粉丝 | OFFICIAL_API / GCOS_OWN |
| L4 | Attribution Intelligence | 内容是否带来访问、询单、订单？ | 触达点、线索、订单引用 | GCOS_OWN / Commerce Core / AI_DERIVED |
| L5 | Creator Growth Intelligence | 下一步应该怎样增长？ | 汇总分析、建议、实验 | AI_DERIVED / 全域数据 |

### 1.1 层间数据流

```
L1 发布核验
  → L2 互动反馈
    → L3 表现数据
      → L4 归因结果
        → L5 增长建议
          → 反哺下一轮内容策略
```

每层输出作为下一层输入，但各层数据独立存储、独立标注来源，不混用口径。

---

## 2. L1 Publishing Intelligence

- 关注：QUEUED → SUBMITTING → ACCEPTED → PUBLISHING → PUBLISHED → VERIFIED。
- 关键规则：ACCEPTED ≠ PUBLISHED；PUBLISHED 需平台成功证据；VERIFIED 需回查或可信回执。
- UNKNOWN / ACTION_REQUIRED 明确处理，不伪装成功。
- 数据来源：平台 API 回执、Webhook、状态回查（verification_source 字段）。
- 详见 02 SOC-06、04 publish_receipt、07 事件。

---

## 3. L2 Engagement Intelligence

- 关注：评论、提及、互动事件、通知、人工记录。
- 按平台能力区分官方读取 vs MANUAL_REQUIRED（见 08）。
- 人工记录标 MANUAL，不伪装官方数据。
- 状态：NEW → ACKNOWLEDGED → IN_PROGRESS → REPLIED / CONVERTED / IGNORED / CLOSED。
- 互动可转线索，接入 L4/CRM。

---

## 4. L3 Performance Intelligence

- 关注：内容表现、账号表现、系列表现、互动率、点击、粉丝变化、数据更新时间、账号健康度。
- 指标口径管理：metric_code/name/来源/公式/粒度/币种/时区/窗口/是否估算/口径版本（见 04 metric_definition）。
- 互动率必须明确分母（播放量/曝光量/触达人数）。
- 数据状态：FRESH/DELAYED/STALE/PARTIAL/UNAVAILABLE；延迟不标实时。

---

## 5. L4 Attribution Intelligence

### 5.1 归因模型

| 模型 | 说明 |
|---|---|
| First-touch | 首次可识别触点 |
| Last-touch | 最后一次符合规则的触点 |
| Linear | 符合规则的多个触点均分权重 |
| Position-based | 按预设权重分配 |
| Unattributed | 无法可靠归因 |

默认采用可解释规则，不把 AI 估算当财务事实。

### 5.2 归因记录（见 04 attribution_result）

- 归因模型版本、归因窗口、触点顺序、触点时间、来源类型、来源置信度、订单状态、退款/取消状态、最终归因权重。
- 订单与金额以 Commerce Core 为权威，Social 只保存引用。
- **不能把订单全部归因给最后发布的视频。**
- 一个订单按确定规则生成唯一归因结果；一个订单可关联多个可能触点。

### 5.3 触点来源

Growth Page 触达点（page_view / CTA_click / inquiry_submit 等）、平台内容引用、广告触点。详见 02 SOC-09/10/14。

---

## 6. L5 Creator Growth Intelligence（AI Growth Advisor）

### 6.1 四步处理

1. **数据汇总**：获取事实数据（来自 L1-L4）。
2. **数据分析**：识别趋势、异常、关联。
3. **策略生成**：提出可执行建议。
4. **结果回收**：记录是否采纳及后续效果。

### 6.2 建议类型

内容建议 · 发布策略建议 · 平台策略建议 · 客户转化建议 · 页面优化建议 · 广告优化建议 · 商业化建议。

### 6.3 建议必备要素（Master Architecture 3.12 / 8.4）

| 要素 | 说明 |
|---|---|
| 数据依据 | 引用的事实数据 |
| 统计时间范围 | 数据窗口 |
| 数据来源 | OFFICIAL_API / GCOS_OWN 等 |
| 样本量 | 数据量 |
| 置信度 | 高/中/低 |
| 推断说明 | 如何从数据得出 |
| 建议动作 | 可执行动作 |
| 预期影响 | 预期效果 |
| 风险与限制 | 不确定性 |

### 6.4 边界

- 不把相关性表述为因果关系。
- 不把估算说成平台官方数据。
- 建议可生成任务，但不绕过授权自动执行高风险动作（见 11 人工控制）。
- 样本不足 → 低置信度，不生成强建议；数据 STALE → 标注过期。

---

## 7. 数据来源标签体系（Master Architecture 7.4）

`OFFICIAL_API / OFFICIAL_WEBHOOK / GCOS_OWN / MANUAL / IMPORTED / AI_DERIVED / ESTIMATED`

每条数据记录：采集时间、平台事件时间、最近更新时间、数据完整性、数据可信度、原始数据引用、计算口径版本。

---

## 8. 与 AI Production 的关系

- L5 使用 AI Provider（同 11 的 Adapter）进行分析与建议生成。
- 但 L5 是"经营智能"，AI Production 是"内容生产"，任务类型不同。
- 两者都遵守：可追溯、人工确认、成本记录、不自动执行高风险动作。

---

## 9. 验收标准

- 五层各有明确数据、流程、来源与状态机。
- 每层数据独立标注来源与口径，不混用。
- 归因模型可解释，含模型版本与窗口；订单以 Core 为权威。
- AI 建议含全部必备要素，区分相关性与因果、估算与事实。
- 无未经授权自动执行的高风险动作。
- 数据来源标签体系在指标与事件中落地（见 04/07）。
