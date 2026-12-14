# 12 — 媒体基础设施架构（WP-G / 2）

| 字段 | 值 |
|---|---|
| 文档编号 | SOC-0.1-MEDIA-001 |
| 阶段 | SOC-0.1 |
| 状态 | PROPOSED — 待独立审计 |
| 依据 | Master Architecture 第 3.5、15.5 部分 |

---

## 1. 定位与边界

独立媒体基础设施，**不能把 GCOS Core 商品文件下载服务当作 Social 媒体服务**（Core 文件下载授权强绑定商品关系）。

六层架构：

1. Media Ingestion（接收）
2. Media Storage（私有对象存储）
3. Media Processing（转码/裁切/字幕/缩略图）
4. Media Delivery（受控读取与分发）
5. Media Lifecycle（保留/删除/归档）
6. Media Security（扫描/隔离/授权）

---

## 2. 上传（Ingestion）

- 大文件分片上传。
- 断点续传（upload session + 已上传分片记录）。
- 上传完整性校验（checksum）。
- MIME 与文件类型**双重校验**（扩展名 + 魔数 + MIME）。
- 病毒扫描。
- API：`POST /media/init-upload` → `PUT /media/{id}/chunk` → `POST /media/{id}/complete`。
- 上传不在 HTTP 请求中同步等待转码（complete 返回 202，触发异步流水线）。

---

## 3. 存储（Storage）

- S3-compatible **私有**对象存储，默认非公开。
- object_key 由 Social 生成，含 workspace 隔离前缀。
- 存储供应商与地区策略为未决事项（进入 16 Gap）。
- 存储生命周期策略（保留/归档/删除）。

---

## 4. 处理（Processing）

- 视频转码（多分辨率输出）。
- 缩略图生成。
- 音频提取。
- 字幕文件处理。
- 画面比例转换（供平台适配）。
- FFmpeg Worker 独立进程（`social:media` 队列）。
- 处理任务重试、超时、失败隔离；变体状态见 04 `social_media_variant`。
- 生产级 FFmpeg 转码集群能力尚未存在（进入 16 Gap）。

---

## 5. 分发（Delivery）

- 受控读取：签名 URL（有时效），下载前校验：
  1. 资源归属（workspace_id）
  2. 工作空间权限
  3. 扫描状态（CLEAN）
  4. 处理状态（READY）
  5. 下载时效
- 防盗链策略（适用时）。
- **未 CLEAN 文件不得获得下载签名 URL。**
- 平台发布所需公网 URL（如 Instagram image_url）使用**短期签名 URL**，不得使用公开目录（与 Core 基线 Gap 关联）。
- SSRF 防护：对平台拉取的外部 URL 做白名单校验。

---

## 6. 生命周期（Lifecycle）

- 状态机：`INITIATED / UPLOADING / UPLOADED / SCANNING / CLEAN / PROCESSING / READY / REJECTED / FAILED / DELETED`。
- 保留策略：按数据类可配置（具体期限待合规确认）。
- 归档与删除：软删 → 对象存储删除 → 元数据清理。
- 删除策略与授权撤销联动。

---

## 7. 安全（Security）

- 病毒扫描：扫描通过才置 CLEAN，进入发布流程。
- 隔离：扫描失败 REJECTED，隔离存储。
- 授权：独立媒体授权模型（见 09），不复用 Core 商品下载授权。
- 身份文件与普通媒体完全隔离。
- 私有桶默认；签名 URL 时效。
- 审计：上传、下载、删除记录 actor/workspace/time。

---

## 8. 数据模型

见 04 文档：`social_media_asset`、`social_media_variant`、`social_media_scan_result`。

关键字段：object_key、mime_type、size_bytes、checksum、scan_status、processing_status、duration、metadata。

---

## 9. 事件

- `social.media.uploaded`
- `social.media.scan.completed`
- `social.media.processing.completed`
- `social.media.deleted`

详见 07 事件契约。

---

## 10. 与外部 Provider 的关系

- 媒体处理与 AI 生产分工：Media 负责基础转码/缩略图/字幕封装，AI 负责内容理解与生成（见 11）。
- 平台 Adapter 消费 READY 媒体进行发布（见 06/08）。
- 平台公网 URL 需求通过短期签名 URL 满足。

---

## 11. 未决事项（进入 16 Gap）

1. 视频分片上传与转码能力缺口（Core 未提供，Social 自建）。
2. 生产级对象存储供应商与地区策略。
3. 病毒扫描引擎选型。
4. 媒体保留期限（合规确认）。

---

## 12. 验收标准

- 分片上传、断点续传、完整性校验可验证。
- MIME 双重校验 + 病毒扫描生效。
- 未 CLEAN 文件无法下载或发布。
- 上传不阻塞等待转码（异步）。
- 签名 URL 限时且校验归属/扫描/处理状态。
- 媒体授权独立于 Core 商品下载。
- Worker 崩溃可恢复，处理失败可重试。
