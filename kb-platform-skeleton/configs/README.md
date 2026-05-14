# configs

此目录用于存放 KB 服务的配置清单与默认参数。

建议约定：
- `env.example`：服务启动所需的环境变量模板
- `namespaces.yaml`：namespace 定义
- `datasets.yaml`：dataset 注册清单
- `search_defaults.yaml`：检索默认参数
- `ragflow_dataset_map.yaml`：KB dataset → Ragflow dataset 映射
- `ultrarag_dataset_map.yaml`：KB dataset → UltraRAG dataset 映射
- `ragflow.env.example` / `ultrarag.env.example`：可选引擎配置模板
- `env.example`：包含 `KB_DEFAULT_DATASET_ID` 默认入库目标

