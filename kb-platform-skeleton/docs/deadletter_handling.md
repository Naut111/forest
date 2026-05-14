# 死信归档与复处理（草案）

本文件定义入库任务进入死信后的处理流程与建议。

## 1. 触发条件

- 入库失败超过 `KB_INGEST_MAX_ATTEMPTS`
- 错误被判定为 `fail-fast`（fatal）
- 任务进入 `DEAD` 并写入 `ingest_job_deadletters`

## 2. 归档内容

死信记录包含：
- job_id / file_version_id / dataset_id / ingest_engine
- attempts / last_error / created_at

## 3. 复处理流程（手工）

1. 定位死信记录
2. 修复根因（配置/依赖/权限/数据）
3. 重新入队（生成新的 ingest_jobs 记录）
4. 观察新的 job 是否成功

## 4. 建议的自动化能力（待实现）

- `POST /api/kb/ingest/deadletters/{dead_id}:requeue`
- `POST /api/kb/ingest/deadletters:bulk_requeue`
- `GET /api/kb/ingest/deadletters`（分页/筛选）

## 5. 复处理注意事项

- 避免直接复用旧 job_id（建议新建任务）
- 建议保留原死信记录以便审计
- 大规模重放前先做小批量验证
