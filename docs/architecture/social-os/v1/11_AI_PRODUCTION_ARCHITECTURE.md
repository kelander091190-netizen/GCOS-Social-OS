# 11 — AI 内容生产架构（WP-G / 1）

| 字段 | 值 |
|---|---|
| 文档编号 | SOC-0.1-AI-001 |
| 阶段 | SOC-0.1 |
| 状态 | PROPOSED — 待独立审计 |
| 依据 | Master Architecture 第 6 部分；ADR-SOC-011 |

---

## 1. 定位

AI Production 是核心差异化能力，覆盖视频生产、语言处理、营销内容生成与质量控制。所有结果**默认草稿/建议**，可追溯、可人工确认、可回滚，AI 不覆盖创作者原始文件。

---

## 2. AI 生产流水线

```
原始素材
  → 文件检查与安全扫描（SOC-05，未 CLEAN 不进入）
  → 媒体解析
       ├─ 音频提取
       ├─ 语音识别 (STT)
       ├─ 场景检测
       └─ 画面分析
  → 内容理解
       ├─ 摘要
       ├─ 主题
       ├─ 重点片段
       └─ 内容结构
  → AI 生产
       ├─ 短视频片段
       ├─ 字幕
       ├─ 翻译
       ├─ 标题与文案
       └─ 封面
  → 人工检查与修改
  → 平台格式适配
  → 发布检查
```

---

## 3. AI Provider 抽象（Adapter）

### 3.1 支持的能力类型

| 能力 | Provider 类型 |
|---|---|
| LLM | 文案/标题/摘要/建议 |
| Speech-to-Text | 字幕生成 |
| Text-to-Speech | 配音 |
| Translation | 多语言翻译/本地化 |
| Image Generation | 封面/素材建议 |
| Video Processing | 拆条/转码/裁切建议 |
| Embedding / Retrieval | 有明确用途时（如内容检索） |

### 3.2 Adapter 接口（目标契约）

```
generate(prompt, params, inputRefs) -> resultRef
transcribe(audioRef, lang) -> textRef
translate(textRef, targetLang, glossary) -> translatedRef
summarize(contentRef, params) -> summaryRef
generateImage(prompt, params) -> assetRef
processVideo(videoRef, operation, params) -> assetRef
estimateCost(task) -> { estimated, currency, source }
getStatus(taskId) -> status
cancel(taskId) -> bool
```

### 3.3 模型选择不写死

- 业务代码只依赖 Adapter 接口。
- Provider/Model 由工作空间或平台配置决定（含首选与备选，属于未决事项，见 16 Gap）。
- 支持 Mock Provider 用于测试，与真实严格区分。

---

## 4. 任务记录（可追溯）

每个任务记录（落地见 04 `social_ai_task` / `social_ai_result`）：

| 字段 | 说明 |
|---|---|
| Provider / Model | 使用的服务与模型 |
| 输入输出类型 | input/output |
| 输入文件引用 | input_reference |
| 处理参数 | params 摘要 |
| 预计成本 / 实际成本 | estimated/actual（币种） |
| 处理时间 | 耗时 |
| 结果状态 | QUEUED/RUNNING/SUCCEEDED/FAILED/CANCELLED/NEED_REVIEW |
| 失败原因 | error |
| 结果版本 | result version |
| 用户是否确认 | user_confirmed |
| 是否人工修改 | human_modified |
| 来源标记 | AI_DERIVED |

### 4.1 AI 生成结果元信息（Master Architecture 3.4）

必须标明：使用的模型或服务、生成时间、输入素材引用、用户指令/任务模板、生成参数摘要、结果版本、用户是否确认、是否经过人工修改。

---

## 5. 任务调度与异步

- AI 任务通过 `social:ai` 队列异步执行，不在 HTTP 请求中等待。
- 每任务有唯一 ID、幂等键、重试策略、超时、最大尝试。
- 昂贵任务执行前估算成本或检查预算额度（见第 7 节）。
- 失败可重试/取消；Worker 崩溃可恢复；死信可处理。

---

## 6. 人工控制原则（Master Architecture 6.3）

AI 生成结果默认草稿/建议。以下操作必须用户确认或明确授权的自动化策略：

| 操作 | 要求 |
|---|---|
| 发布到外部平台 | 用户确认 |
| 回复外部用户 | 用户确认 |
| 发送商业消息 | 用户确认 |
| 修改广告预算 | 用户确认 + 审批 |
| 删除原始内容 | 二次确认 |
| 产生费用 | 预算检查 + 确认 |
| 对外公开用户内容 | 用户确认 |

- AI 不得擅自覆盖创作者原始文件（ADR-SOC-011）。
- 未经授权不得用私有素材训练模型。

---

## 7. 成本控制

- 每项昂贵任务执行前估算成本或检查预算额度。
- 支持：任务预算、用户额度、工作空间额度、日/月用量、异常消耗告警、任务取消、处理优先级、成本归属、供应商成本报告。
- `social_usage_event` 记录用量（计量，不收费）。
- 正式收费走 Core 计费契约（SOC-11/17 部分，见 14/16 Gap）。
- **Social 不得自建钱包/支付/资金托管。**

---

## 8. 质量控制（Master Architecture 3.4）

- 字幕准确性检查。
- 画面比例检查。
- 音频质量检查。
- 文案敏感内容检查。
- 重复内容提示。
- 版权与素材授权提示。
- 发布前检查清单。

检查结果作为 PUBLISHING 前置校验（SOC-06 validateContent）。

---

## 9. 人工修改与回滚

- AI 结果作为新版本写入 `social_content_version` 或 `social_ai_result`，不覆盖原文。
- 人工修改记录 `human_modified=true`。
- 可回滚到修改前版本（版本号机制）。
- 原始素材保持不可变。

---

## 10. 未决事项（进入 16 Gap）

1. AI Provider 首选与备选供应商。
2. 视频处理部署位置与成本模型。
3. Embedding/Retrieval 的具体用途与数据治理。

---

## 11. 验收标准

- Provider 可替换，业务代码不写死模型。
- 每个 AI 结果可追溯到输入、模型、参数、版本、确认状态。
- AI 不覆盖原文，人工修改可回滚。
- 高风险动作需用户确认，不自动执行。
- Mock Provider 测试与真实 Provider 严格区分。
- 成本可估算、可计量、可告警。
