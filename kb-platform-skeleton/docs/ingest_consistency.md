# 入库一致性约束（草案）

本文件定义入库阶段的数据一致性约束与策略。

## 1. dataset_id 约束

- `dataset_id` 必须可解析
- 未提供时使用 `KB_DEFAULT_DATASET_ID`
- dataset 映射不存在时 **fail-fast**

## 2. ingest_engine 约束

- `ingest_engine` 必须在 `{ragflow, ultrarag}`
- 重入库默认沿用最近版本的 ingest_engine

## 3. 文件版本与任务幂等

- `sha256` 用于去重，避免重复本地存储（写入文件系统）
- `file_versions` 使用 `(tenant, space, file_id, version)` 唯一键
- 入库失败后重试不应重复创建 file_version

## 4. 状态回写规范

- `INGESTING`：任务开始执行
- `READY`：目标引擎已完成解析/索引
- `FAILED`：死信或 fail-fast
- `RETRYING`：任务进入重试队列（体现在 `ingest_jobs.status`）

## 5. 结构化审计

- `ingest_jobs.last_error` 保存最后一次错误
- `ingest_job_deadletters` 保留最终失败记录
