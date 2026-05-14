-- Metadata DB schema v2 (平台级企业 RAG)
-- 支持标准 metadata 字段、版本替换闭环、治理审计

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS tenants (
  tenant_id TEXT PRIMARY KEY,
  name TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS spaces (
  space_id TEXT PRIMARY KEY,
  tenant_id TEXT NOT NULL,
  name TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  FOREIGN KEY (tenant_id) REFERENCES tenants(tenant_id)
);

CREATE TABLE IF NOT EXISTS folders (
  folder_id TEXT PRIMARY KEY,
  tenant_id TEXT NOT NULL,
  space_id TEXT NOT NULL,
  parent_folder_id TEXT,
  name TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  updated_at TEXT NOT NULL DEFAULT (datetime('now')),
  FOREIGN KEY (tenant_id) REFERENCES tenants(tenant_id),
  FOREIGN KEY (space_id) REFERENCES spaces(space_id),
  FOREIGN KEY (parent_folder_id) REFERENCES folders(folder_id)
);

CREATE INDEX IF NOT EXISTS idx_folders_tenant_space ON folders(tenant_id, space_id);

CREATE TABLE IF NOT EXISTS tags (
  tag_id TEXT PRIMARY KEY,
  tenant_id TEXT NOT NULL,
  space_id TEXT NOT NULL,
  name TEXT NOT NULL,
  color TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  UNIQUE (tenant_id, space_id, name),
  FOREIGN KEY (tenant_id) REFERENCES tenants(tenant_id),
  FOREIGN KEY (space_id) REFERENCES spaces(space_id)
);

CREATE TABLE IF NOT EXISTS files (
  file_id TEXT PRIMARY KEY,
  tenant_id TEXT NOT NULL,
  space_id TEXT NOT NULL,
  folder_id TEXT,
  original_name TEXT NOT NULL,
  ext TEXT,
  size_bytes INTEGER NOT NULL,
  sha256 TEXT NOT NULL,
  storage_path TEXT NOT NULL,
  attributes_json TEXT,        -- JSON: 标准 metadata 字段
  doc_type TEXT,               -- clean_text|pdf|structured|whitepaper|policy|institution|document
  source TEXT,                 -- 来源标识
  doc_version TEXT,            -- 文档版本号
  effective_date TEXT,         -- 生效日期
  owner TEXT,                  -- 文档责任人
  region TEXT,                 -- 适用地区
  language TEXT DEFAULT 'zh-CN',
  security_level TEXT DEFAULT 'internal',  -- public|internal|confidential|restricted
  is_deleted INTEGER NOT NULL DEFAULT 0,
  created_by TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  updated_at TEXT NOT NULL DEFAULT (datetime('now')),
  UNIQUE (tenant_id, space_id, sha256),
  FOREIGN KEY (tenant_id) REFERENCES tenants(tenant_id),
  FOREIGN KEY (space_id) REFERENCES spaces(space_id),
  FOREIGN KEY (folder_id) REFERENCES folders(folder_id)
);

CREATE INDEX IF NOT EXISTS idx_files_tenant_space ON files(tenant_id, space_id);
CREATE INDEX IF NOT EXISTS idx_files_folder ON files(folder_id);
CREATE INDEX IF NOT EXISTS idx_files_doc_type ON files(tenant_id, space_id, doc_type);
CREATE INDEX IF NOT EXISTS idx_files_lifecycle ON files(tenant_id, space_id, is_deleted);

CREATE TABLE IF NOT EXISTS file_tags (
  tenant_id TEXT NOT NULL,
  space_id TEXT NOT NULL,
  file_id TEXT NOT NULL,
  tag_id TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  PRIMARY KEY (tenant_id, space_id, file_id, tag_id),
  FOREIGN KEY (tenant_id) REFERENCES tenants(tenant_id),
  FOREIGN KEY (space_id) REFERENCES spaces(space_id),
  FOREIGN KEY (file_id) REFERENCES files(file_id),
  FOREIGN KEY (tag_id) REFERENCES tags(tag_id)
);

CREATE TABLE IF NOT EXISTS file_versions (
  file_version_id TEXT PRIMARY KEY,
  tenant_id TEXT NOT NULL,
  space_id TEXT NOT NULL,
  file_id TEXT NOT NULL,
  version INTEGER NOT NULL,
  dataset_id TEXT NOT NULL,
  sha256 TEXT NOT NULL,
  storage_path TEXT NOT NULL,
  ingest_engine TEXT NOT NULL DEFAULT 'ragflow',
  status TEXT NOT NULL,          -- NEW|STORED|ENQUEUED|INGESTING|READY|FAILED|DELETED
  lifecycle_status TEXT NOT NULL DEFAULT 'active',  -- active|superseded|deprecated|deleted
  replaces_file_version_id TEXT,           -- replace_of
  superseded_by_file_version_id TEXT,      -- superseded_by
  canonical_doc_id TEXT,
  governance_version TEXT DEFAULT 'v1',
  governance_warnings_json TEXT,  -- JSON array: 治理警告
  error TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  updated_at TEXT NOT NULL DEFAULT (datetime('now')),
  UNIQUE (tenant_id, space_id, file_id, version),
  FOREIGN KEY (tenant_id) REFERENCES tenants(tenant_id),
  FOREIGN KEY (space_id) REFERENCES spaces(space_id),
  FOREIGN KEY (file_id) REFERENCES files(file_id)
);

CREATE INDEX IF NOT EXISTS idx_file_versions_status ON file_versions(tenant_id, space_id, status);
CREATE INDEX IF NOT EXISTS idx_file_versions_lifecycle ON file_versions(lifecycle_status);
CREATE INDEX IF NOT EXISTS idx_file_versions_replaces ON file_versions(replaces_file_version_id);

CREATE TABLE IF NOT EXISTS ragflow_datasets (
  tenant_id TEXT NOT NULL,
  space_id TEXT NOT NULL,
  dataset_key TEXT NOT NULL,
  dataset_id TEXT NOT NULL,
  name TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  PRIMARY KEY (tenant_id, space_id, dataset_key),
  FOREIGN KEY (tenant_id) REFERENCES tenants(tenant_id),
  FOREIGN KEY (space_id) REFERENCES spaces(space_id)
);

CREATE TABLE IF NOT EXISTS ragflow_documents (
  tenant_id TEXT NOT NULL,
  space_id TEXT NOT NULL,
  file_version_id TEXT NOT NULL,
  dataset_id TEXT NOT NULL,
  document_id TEXT NOT NULL,
  status TEXT NOT NULL,
  chunk_count INTEGER,
  last_checked_at TEXT,
  error TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  updated_at TEXT NOT NULL DEFAULT (datetime('now')),
  PRIMARY KEY (tenant_id, space_id, file_version_id),
  FOREIGN KEY (tenant_id) REFERENCES tenants(tenant_id),
  FOREIGN KEY (space_id) REFERENCES spaces(space_id),
  FOREIGN KEY (file_version_id) REFERENCES file_versions(file_version_id)
);

CREATE TABLE IF NOT EXISTS document_index (
  tenant_id TEXT NOT NULL,
  space_id TEXT NOT NULL,
  ingest_engine TEXT NOT NULL,
  dataset_id TEXT NOT NULL,
  doc_id TEXT NOT NULL,
  file_version_id TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  PRIMARY KEY (tenant_id, space_id, ingest_engine, dataset_id, doc_id),
  FOREIGN KEY (file_version_id) REFERENCES file_versions(file_version_id)
);

CREATE INDEX IF NOT EXISTS idx_document_index_file_version ON document_index(file_version_id);

CREATE TABLE IF NOT EXISTS ingest_jobs (
  job_id TEXT PRIMARY KEY,
  tenant_id TEXT NOT NULL,
  space_id TEXT NOT NULL,
  file_version_id TEXT NOT NULL,
  job_type TEXT NOT NULL,
  dataset_id TEXT NOT NULL,
  ingest_engine TEXT NOT NULL DEFAULT 'ragflow',
  status TEXT NOT NULL,
  attempts INTEGER NOT NULL DEFAULT 0,
  next_run_at TEXT NOT NULL DEFAULT (datetime('now')),
  last_error TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  updated_at TEXT NOT NULL DEFAULT (datetime('now')),
  FOREIGN KEY (tenant_id) REFERENCES tenants(tenant_id),
  FOREIGN KEY (space_id) REFERENCES spaces(space_id),
  FOREIGN KEY (file_version_id) REFERENCES file_versions(file_version_id)
);

CREATE INDEX IF NOT EXISTS idx_ingest_jobs_next ON ingest_jobs(status, next_run_at);

CREATE TABLE IF NOT EXISTS ingest_job_deadletters (
  dead_id TEXT PRIMARY KEY,
  job_id TEXT NOT NULL,
  tenant_id TEXT NOT NULL,
  space_id TEXT NOT NULL,
  file_version_id TEXT NOT NULL,
  dataset_id TEXT NOT NULL,
  ingest_engine TEXT NOT NULL,
  job_type TEXT NOT NULL,
  attempts INTEGER NOT NULL,
  last_error TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_ingest_deadletters_job ON ingest_job_deadletters(job_id);

-- 治理审计表：记录每次入库的治理结果
CREATE TABLE IF NOT EXISTS governance_audit (
  audit_id TEXT PRIMARY KEY,
  tenant_id TEXT NOT NULL,
  space_id TEXT NOT NULL,
  file_version_id TEXT NOT NULL,
  job_id TEXT NOT NULL,
  governance_version TEXT NOT NULL DEFAULT 'v1',
  steps_executed TEXT,           -- JSON array of step names
  warnings_json TEXT,            -- JSON array of warnings
  errors_json TEXT,              -- JSON array of errors
  pre_clean_applied INTEGER DEFAULT 0,
  metadata_complete INTEGER DEFAULT 0,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  FOREIGN KEY (file_version_id) REFERENCES file_versions(file_version_id)
);

CREATE INDEX IF NOT EXISTS idx_governance_audit_version ON governance_audit(file_version_id);
