# 农业数据导入功能实现说明（基于 RAGFlow）

## 概述

本功能实现了用户通过农业系统前端上传 Excel/PDF/DOCX 文件，利用 **RAGFlow 智能文档解析平台** 进行文档理解、表结构识别、字段映射，并将解析后的数据写入农业系统数据库的完整流程。

### 核心特性

- **智能文档解析**：基于 RAGFlow 的大模型能力，自动识别文档中的表格结构
- **语义字段映射**：通过 RAGFlow Chat Completion API，智能映射中文列名到数据库字段
- **多格式支持**：支持 Excel (.xlsx/.xls)、PDF (.pdf)、Word (.docx) 格式
- **自动表识别**：自动识别数据类型（地块、作物批次、设备等 40 个农业表）
- **统一知识库**：所有农业数据使用单一 RAGFlow 知识库，便于统一管理

## 系统架构

```
┌──────────────────┐         ┌──────────────────┐         ┌──────────────────┐
│   农业系统前端    │         │   农业系统后端    │         │   KB 平台        │
│   (Vue.js)       │         │   (Java Spring)  │         │   (Python FastAPI)│
│                  │         │                  │         │                  │
│ 1. 选择文件      │         │ 1. 接收文件      │         │ 1. 上传到 RAGFlow│
│ 2. 上传文件      │────────▶│ 2. 转发到 KB     │────────▶│ 2. 等待解析完成  │
│ 3. 展示结果      │◀────────│ 3. 写入数据库    │◀────────│ 3. 调用 Chat API │
│                  │         │ 4. 返回结果      │         │ 4. 返回结构化数据│
└──────────────────┘         └──────────────────┘         └──────────────────┘
                                       │
                                       ▼
                              ┌──────────────────┐
                              │   RAGFlow        │
                              │   (Qwen LLM)     │
                              │                  │
                              │ 1. 文档上传      │
                              │ 2. 自动切块      │
                              │ 3. 向量化        │
                              │ 4. 语义理解      │
                              │ 5. 表结构识别    │
                              └──────────────────┘
```

## 技术栈

| 组件 | 技术 | 说明 |
|-----|------|------|
| 前端 | Vue.js + Element UI | 文件上传、结果展示 |
| 农业后端 | Java Spring Boot | 业务逻辑、数据库写入 |
| KB 平台 | Python FastAPI | RAGFlow 适配层 |
| RAGFlow | Qwen LLM | 文档解析、语义理解 |
| 数据库 | MySQL | 农业数据存储 |

## 已创建的文件

### KB 平台侧（Python）

#### 1. 核心解析服务
**文件**: `kb-platform-skeleton/services/kb-api/app/ingest/agriculture_parser.py`

**功能**:
- 调用 RAGFlow API 上传文档
- 等待 RAGFlow 完成文档解析和切块
- 从 RAGFlow 检索提取结构化数据
- 使用 RAGFlow Chat Completion API 进行语义理解
- 数据验证和转换

**关键方法**:
```python
def parse_file(self, file_path: Path) -> Tuple[str, List[Dict[str, Any]], ParseReport]:
    """使用 RAGFlow 解析文件（唯一解析方式）
    
    流程：
    1. 上传文档到 RAGFlow
    2. 等待 RAGFlow 完成解析和切块
    3. 调用 RAGFlow Chat API 进行语义理解
    4. RAGFlow 返回表名和字段映射
    5. 使用识别结果解析数据
    """
```

**配置项**:
- `dataset_id`: `"6ca1944549b911f19c9c3269c456cc69"` - RAGFlow 中创建的农业知识库 ID
- `chat_id`: `"ddb267b34a8811f1871d3269c456cc69"` - RAGFlow Chat ID（用于调用 Chat Completion API）

#### 2. API 接口
**文件**: `kb-platform-skeleton/services/kb-api/app/api/agriculture_api.py`

**接口**:
- `POST /api/kb/agriculture:parse` - 解析农业数据文件

**参数**:
```python
@router.post("/agriculture:parse")
async def parse_agriculture_file(
    file: UploadFile = File(..., description="上传的文件（Excel/PDF/DOCX）"),
    target_table: Optional[str] = Form(None, description="目标表名（可选，自动识别）"),
    dry_run: bool = Form(False, description="测试模式（仅解析不返回数据）"),
)
```

**返回**:
```json
{
  "success": true,
  "file_name": "example.xlsx",
  "file_size": 10240,
  "table_name": "agriculture_land",
  "data": [...],
  "parse_report": {
    "total_rows": 100,
    "successful": 98,
    "failed": 2
  },
  "message": "使用 RAGFlow 成功解析 98 行数据"
}
```

#### 3. 路由挂载
**文件**: `kb-platform-skeleton/services/kb-api/app/api/http.py`

**配置**:
```python
from .agriculture_api import router as agriculture_router
app.include_router(agriculture_router, prefix="/api/kb")
```

#### 4. RAGFlow 配置
**文件**: `kb-platform-skeleton/configs/ragflow.env.example`

```bash
RAGFLOW_BASE_URL=http://127.0.0.1:32657
RAGFLOW_USER=your@email.com
RAGFLOW_PASSWORD=your_password
RAGFLOW_TOKEN=
RAGFLOW_TIMEOUT_SEC=15
RAGFLOW_DATASET_TIMEOUT_SEC=15
RAGFLOW_MAX_CONCURRENCY=4
RAGFLOW_VERIFY_TLS=true
RAGFLOW_DATASET_MAP_PATH=./configs/ragflow_dataset_map.yaml
```

#### 5. 数据集映射
**文件**: `kb-platform-skeleton/services/kb-api/configs/ragflow_dataset_map.yaml`

```yaml
dataset_map:
  agriculture_dataset:
    ragflow_dataset_id: "6ca1944549b911f19c9c3269c456cc69"
    kb_namespace: "agriculture"
    description: "农业系统数据知识库（包含所有农业表）"
    
    tables:
      # 核心农业表（24 个）
      - agriculture_baseinfo           # 基地信息
      - agriculture_batch_task         # 批次任务
      - agriculture_crop_batch         # 作物批次
      - agriculture_employee           # 雇员
      - agriculture_germplasm          # 种质资源
      - agriculture_land               # 地块
      # ... 共 40 个表
```

#### 6. 表结构识别提示词
**文件**: `kb-platform-skeleton/configs/prompts/table_structure_recognition_prompt.md`

**作用**: 指导 RAGFlow 的 LLM 识别表格结构并映射到数据库字段

**示例内容**:
```markdown
# 农业数据表结构识别

请分析以下表格内容，识别：
1. 表名（从 40 个农业表中匹配）
2. 列名映射（中文列名 → 数据库字段名）
3. 置信度评分

支持的表列表：
- agriculture_land: 地块信息表
- agriculture_crop_batch: 作物批次表
- ...

输出格式（JSON）：
{
  "table_name": "agriculture_land",
  "confidence": 0.95,
  "columns": [
    {"excel_column": "地块名称", "db_field": "land_name"},
    {"excel_column": "地块面积", "db_field": "land_area"}
  ]
}
```

### 农业系统后端（Java）

#### 1. Controller 控制器
**文件**: `frog-agriculture-server/frog-agriculture/src/main/java/com/frog/agriculture/controller/AgricultureImportController.java`

**接口**:
```java
@RestController
@RequestMapping("/agriculture/import")
public class AgricultureImportController {
    
    // 上传文件并解析导入
    @PostMapping("/upload")
    public AjaxResult uploadFile(@RequestParam("file") MultipartFile file)
    
    // 查询导入记录
    @GetMapping("/records")
    public TableDataInfo listRecords(ImportRecord importRecord)
    
    // 查询导入详情
    @GetMapping("/records/{id}")
    public AjaxResult getRecordDetail(@PathVariable Long id)
    
    // 删除导入记录
    @DeleteMapping("/records/{ids}")
    public AjaxResult deleteRecords(@PathVariable Long[] ids)
}
```

**核心逻辑**:
```java
// 调用 KB 平台解析接口（使用内存流，不需要临时文件）
private Map<String, Object> callKbPlatformParse(MultipartFile file, String originalFilename) {
    String url = kbPlatformUrl + "/api/kb/agriculture:parse";
    
    HttpHeaders headers = new HttpHeaders();
    headers.setContentType(MediaType.MULTIPART_FORM_DATA);
    
    MultiValueMap<String, Object> body = new LinkedMultiValueMap<>();
    body.add("file", new ByteArrayResource(file.getBytes()) {
        @Override
        public String getFilename() {
            return originalFilename;
        }
    });
    body.add("dry_run", "false");
    
    ResponseEntity<Map> response = restTemplate.postForEntity(url, requestEntity, Map.class);
    return response.getBody();
}
```

#### 2. Domain 对象
**文件**: `frog-agriculture-server/frog-agriculture/src/main/java/com/frog/agriculture/domain/ImportRecord.java`

**字段**:
```java
public class ImportRecord {
    private Long id;              // 导入记录 ID
    private String fileName;      // 文件名
    private Long fileSize;        // 文件大小（字节）
    private String fileType;      // 文件类型（xlsx/pdf/docx）
    private String tableName;     // 目标表名
    private Integer totalRows;    // 总行数
    private Integer successRows;  // 成功行数
    private Integer failedRows;   // 失败行数
    private String status;        // 状态（SUCCESS/FAIL）
    private String errorMessage;  // 错误信息
    private Date importTime;      // 导入时间
    private Long importBy;        // 导入人
}
```

#### 3. Mapper 接口
**文件**: `frog-agriculture-server/frog-agriculture/src/main/java/com/frog/agriculture/mapper/ImportRecordMapper.java`

```java
public interface ImportRecordMapper {
    List<ImportRecord> selectImportRecordList(ImportRecord importRecord);
    ImportRecord selectImportRecordById(Long id);
    int insertImportRecord(ImportRecord importRecord);
    int deleteImportRecordByIds(Long[] ids);
}
```

#### 4. Mapper XML
**文件**: `frog-agriculture-server/frog-agriculture/src/main/resources/mapper/agriculture/ImportRecordMapper.xml`

```xml
<mapper namespace="com.frog.agriculture.mapper.ImportRecordMapper">
    <resultMap type="ImportRecord" id="ImportRecordResult">
        <result property="id" column="id"/>
        <result property="fileName" column="file_name"/>
        <result property="fileSize" column="file_size"/>
        <result property="fileType" column="file_type"/>
        <result property="tableName" column="table_name"/>
        <result property="totalRows" column="total_rows"/>
        <result property="successRows" column="success_rows"/>
        <result property="failedRows" column="failed_rows"/>
        <result property="status" column="status"/>
        <result property="errorMessage" column="error_message"/>
        <result property="importTime" column="import_time"/>
        <result property="importBy" column="import_by"/>
    </resultMap>
</mapper>
```

#### 5. Service 接口
**文件**: `frog-agriculture-server/frog-agriculture/src/main/java/com/frog/agriculture/service/IImportRecordService.java`

```java
public interface IImportRecordService {
    List<ImportRecord> selectImportRecordList(ImportRecord importRecord);
    ImportRecord selectImportRecordById(Long id);
    int insertImportRecord(ImportRecord importRecord);
    int deleteImportRecordByIds(Long[] ids);
}
```

#### 6. Service 实现
**文件**: `frog-agriculture-server/frog-agriculture/src/main/java/com/frog/agriculture/service/impl/ImportRecordServiceImpl.java`

```java
@Service
public class ImportRecordServiceImpl implements IImportRecordService {
    @Autowired
    private ImportRecordMapper importRecordMapper;
    
    @Override
    public List<ImportRecord> selectImportRecordList(ImportRecord importRecord) {
        return importRecordMapper.selectImportRecordList(importRecord);
    }
    
    @Override
    public int insertImportRecord(ImportRecord importRecord) {
        return importRecordMapper.insertImportRecord(importRecord);
    }
}
```

#### 7. 数据导入服务
**文件**: `frog-agriculture-server/frog-agriculture/src/main/java/com/frog/agriculture/service/AgricultureDataImportService.java`

**功能**: 处理解析结果并写入数据库

```java
@Service
public class AgricultureDataImportService {
    
    public Map<String, Object> processParseResult(
        Map<String, Object> parseResult, 
        String fileName, 
        Long fileSize, 
        String fileType
    ) {
        // 1. 创建导入记录
        ImportRecord record = new ImportRecord();
        record.setFileName(fileName);
        record.setFileSize(fileSize);
        record.setFileType(fileType);
        record.setTableName((String) parseResult.get("table_name"));
        
        // 2. 解析数据并写入对应表
        String tableName = (String) parseResult.get("table_name");
        List<Map<String, Object>> data = (List<Map<String, Object>>) parseResult.get("data");
        
        // TODO: 根据 tableName 动态调用对应 Mapper
        // writeDataToTable(tableName, data);
        
        // 3. 更新导入记录
        importRecordMapper.insertImportRecord(record);
        
        return result;
    }
}
```

#### 8. 配置类
**文件**: `frog-agriculture-server/frog-agriculture/src/main/java/com/frog/agriculture/config/HttpConfig.java`

```java
@Configuration
public class HttpConfig {
    
    @Bean
    public RestTemplate restTemplate() {
        RestTemplate restTemplate = new RestTemplate();
        
        // 配置消息转换器
        List<HttpMessageConverter<?>> converters = restTemplate.getMessageConverters();
        converters.add(new MappingJackson2HttpMessageConverter());
        converters.add(new FormHttpMessageConverter());
        
        restTemplate.setMessageConverters(converters);
        
        return restTemplate;
    }
}
```

#### 9. 应用配置
**文件**: `frog-agriculture-server/frog-admin/src/main/resources/application.yml`

```yaml
# KB 平台配置
agriculture:
  kb-platform:
    url: http://localhost:18080  # KB 平台地址

# 文件上传配置
spring:
  servlet:
    multipart:
      max-file-size: 100MB      # 单个文件最大 100MB
      max-request-size: 100MB   # 总上传大小
```

### 农业系统前端（Vue）

#### 1. 上传页面
**文件**: `frog-agriculture-admin/src/views/agriculture/import/index.vue`

**功能**:
- 文件上传组件（拖拽/点击）
- 导入结果展示
- 导入历史列表
- 导入详情查看

**核心组件**:
```vue
<template>
  <div class="import-container">
    <!-- 文件上传 -->
    <el-upload
      drag
      :action="uploadUrl"
      :before-upload="handleBeforeUpload"
      :on-success="handleSuccess"
      :on-error="handleError"
    >
      <i class="el-icon-upload"></i>
      <div class="el-upload__text">
        拖拽文件到此处或<em>点击上传</em>
      </div>
    </el-upload>
    
    <!-- 导入结果 -->
    <el-card v-if="importResult">
      <div slot="header">导入结果</div>
      <el-descriptions :column="2">
        <el-descriptions-item label="文件名">{{ importResult.file_name }}</el-descriptions-item>
        <el-descriptions-item label="表名">{{ importResult.table_name }}</el-descriptions-item>
        <el-descriptions-item label="总行数">{{ importResult.parse_report.total_rows }}</el-descriptions-item>
        <el-descriptions-item label="成功行数">{{ importResult.parse_report.successful }}</el-descriptions-item>
      </el-descriptions>
    </el-card>
    
    <!-- 导入历史 -->
    <el-table :data="historyList">
      <el-table-column prop="fileName" label="文件名" />
      <el-table-column prop="tableName" label="表名" />
      <el-table-column prop="status" label="状态" />
      <el-table-column prop="importTime" label="导入时间" />
    </el-table>
  </div>
</template>
```

#### 2. API 接口
**文件**: `frog-agriculture-admin/src/api/agriculture/import.js`

```javascript
import request from '@/utils/request'

// 上传文件并导入
export function uploadFile(file) {
  const formData = new FormData()
  formData.append('file', file)
  return request({
    url: '/agriculture/import/upload',
    method: 'post',
    data: formData,
    headers: { 'Content-Type': 'multipart/form-data' }
  })
}

// 查询导入记录列表
export function listRecords(query) {
  return request({
    url: '/agriculture/import/records',
    method: 'get',
    params: query
  })
}

// 查询导入详情
export function getRecordDetail(id) {
  return request({
    url: '/agriculture/import/records/' + id,
    method: 'get'
  })
}

// 删除导入记录
export function deleteRecords(ids) {
  return request({
    url: '/agriculture/import/records/' + ids,
    method: 'delete'
  })
}
```

### 数据库

#### 1. SQL 脚本
**文件**: `frog-agriculture-server/sql/agriculture_import_record.sql`

```sql
-- 导入记录表
DROP TABLE IF EXISTS agriculture_import_record;

CREATE TABLE agriculture_import_record (
  id BIGINT(20) NOT NULL AUTO_INCREMENT COMMENT '导入记录 ID',
  file_name VARCHAR(255) NOT NULL COMMENT '文件名',
  file_size BIGINT(20) DEFAULT 0 COMMENT '文件大小（字节）',
  file_type VARCHAR(50) DEFAULT '' COMMENT '文件类型（xlsx/pdf/docx）',
  table_name VARCHAR(100) DEFAULT '' COMMENT '目标表名',
  total_rows INT(11) DEFAULT 0 COMMENT '总行数',
  success_rows INT(11) DEFAULT 0 COMMENT '成功行数',
  failed_rows INT(11) DEFAULT 0 COMMENT '失败行数',
  status VARCHAR(20) DEFAULT '' COMMENT '状态（SUCCESS/FAIL）',
  error_message VARCHAR(1000) DEFAULT '' COMMENT '错误信息',
  import_time DATETIME DEFAULT NULL COMMENT '导入时间',
  import_by BIGINT(20) DEFAULT NULL COMMENT '导入人',
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (id),
  KEY idx_table_name (table_name),
  KEY idx_import_time (import_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='农业数据导入记录表';
```

## 部署步骤

### 1. 环境准备

#### 1.1 RAGFlow 部署
```bash
# 使用 Docker 部署 RAGFlow
docker run -d \
  -p 32657:80 \
  -v /path/to/ragflow/data:/app/data \
  -v /path/to/ragflow/logs:/app/logs \
  --name ragflow \
  infiniflow/ragflow:latest

# 访问 RAGFlow 管理界面
# http://localhost:32657

# 创建农业知识库
# 1. 登录 RAGFlow
# 2. 创建知识库 "Agriculture KB"
# 3. 记录 dataset_id（如：6ca1944549b911f19c9c3269c456cc69）
# 4. 创建 Chat（用于 Chat Completion API）
# 5. 记录 chat_id（如：ddb267b34a8811f1871d3269c456cc69）
```

#### 1.2 数据库初始化
```bash
# 创建数据库
mysql -u root -p -e "CREATE DATABASE frog_agriculture_os DEFAULT CHARACTER SET utf8mb4;"

# 导入表结构
mysql -u root -p frog_agriculture_os < frog-agriculture-server/sql/agriculture_import_record.sql
```

### 2. KB 平台部署

#### 2.1 安装依赖
```bash
cd kb-platform-skeleton
pip install -r requirements.txt
pip install openpyxl pdfplumber python-docx requests
```

#### 2.2 配置 RAGFlow
```bash
cd kb-platform-skeleton/configs

# 复制配置模板
cp ragflow.env.example ragflow.env

# 编辑配置
vim ragflow.env
```

**配置项**:
```bash
RAGFLOW_BASE_URL=http://127.0.0.1:32657
RAGFLOW_USER=admin@example.com
RAGFLOW_PASSWORD=your_password
RAGFLOW_TOKEN=your_token_if_needed
RAGFLOW_DATASET_MAP_PATH=./configs/ragflow_dataset_map.yaml
```

#### 2.3 更新数据集映射
```bash
# 编辑数据集映射文件
vim kb-platform-skeleton/services/kb-api/configs/ragflow_dataset_map.yaml
```

**配置**:
```yaml
dataset_map:
  agriculture_dataset:
    ragflow_dataset_id: "6ca1944549b911f19c9c3269c456cc69"  # 替换为你的 dataset_id
    kb_namespace: "agriculture"
```

#### 2.4 启动 KB 平台
```bash
cd kb-platform-skeleton/services/kb-api

# 方式 1: 直接运行
python -m app.main

# 方式 2: 使用 uvicorn
uvicorn app.main:app --host 0.0.0.0 --port 18080 --reload
```

**访问**:
- API 文档：http://localhost:18080/docs
- 健康检查：http://localhost:18080/health

### 3. 农业系统后端部署

#### 3.1 配置应用
```bash
# 编辑配置文件
vim frog-agriculture-server/frog-admin/src/main/resources/application.yml
```

**配置**:
```yaml
agriculture:
  kb-platform:
    url: http://localhost:18080  # KB 平台地址

server:
  port: 8080
```

#### 3.2 编译启动
```bash
cd frog-agriculture-server

# Maven 编译
mvn clean package -DskipTests

# 启动服务
mvn spring-boot:run

# 或运行 jar
java -jar frog-admin/target/admin.jar
```

**访问**:
- 后端 API: http://localhost:8080
- Swagger: http://localhost:8080/swagger-ui.html

### 4. 农业系统前端部署

#### 4.1 安装依赖
```bash
cd frog-agriculture-admin
npm install
```

#### 4.2 配置代理
```javascript
// vue.config.js 或 vite.config.js
module.exports = {
  devServer: {
    proxy: {
      '/agriculture': {
        target: 'http://localhost:8080',
        changeOrigin: true
      }
    }
  }
}
```

#### 4.3 启动前端
```bash
# 开发模式
npm run dev

# 生产构建
npm run build
```

**访问**:
- 前端界面：http://localhost:8081（或配置的端口）

## 使用流程

### 1. 上传文件导入

1. 访问农业系统前端
2. 进入"数据导入"页面
3. 拖拽或点击上传文件（支持 Excel/PDF/DOCX）
4. 系统自动调用 KB 平台解析文件
5. KB 平台上传文件到 RAGFlow
6. RAGFlow 自动解析文档并创建向量索引
7. KB 平台调用 RAGFlow Chat API 进行语义理解
8. RAGFlow 返回表名和字段映射
9. KB 平台解析数据并返回给农业系统
10. 农业系统将数据写入数据库
11. 页面显示导入结果和统计信息

### 2. 查看导入历史

1. 进入"导入历史"页面
2. 查看历史导入记录列表
3. 点击记录查看导入详情
4. 可删除不再需要的导入记录

### 3. API 调用示例

#### 3.1 使用 curl 调用 KB 平台
```bash
# 上传文件并解析
curl -X POST "http://localhost:18080/api/kb/agriculture:parse" \
  -F "file=@example.xlsx" \
  -F "dry_run=false"
```

#### 3.2 使用 Postman 调用农业后端
```
POST http://localhost:8080/agriculture/import/upload
Content-Type: multipart/form-data

file: [选择文件]
```

#### 3.3 前端调用示例
```javascript
import { uploadFile } from '@/api/agriculture/import'

// 上传文件
const file = document.querySelector('input[type="file"]').files[0]
uploadFile(file).then(response => {
  console.log('导入结果:', response.data)
})
```

## 支持的数据类型

### 核心农业表（24 个）

| 表名 | 中文名 | 识别关键词 | 示例字段 |
|-----|--------|-----------|---------|
| agriculture_baseinfo | 基地信息 | base, 基地，baseinfo | base_name, address |
| agriculture_batch_task | 批次任务 | task, 任务，batch_task | task_name, task_type |
| agriculture_cost_employee | 人工成本 | cost_employee, 人工成本 | employee_name, cost |
| agriculture_cost_machine | 机械成本 | cost_machine, 机械成本 | machine_name, cost |
| agriculture_cost_material | 农资成本 | cost_material, 农资成本 | material_name, cost |
| agriculture_crop_batch | 作物批次 | crop_batch, 作物批次 | batch_name, crop_area |
| agriculture_employee | 雇员 | employee, 员工，staff | emp_name, phone |
| agriculture_germplasm | 种质资源 | germplasm, 种质 | germplasm_name, source |
| agriculture_germplasm_intro | 种质介绍 | germplasm_intro, 种质介绍 | intro_content |
| agriculture_land | 地块信息 | land, 地块 | land_name, land_area |
| agriculture_machine_info | 机械信息 | machine, 机械 | machine_name, model |
| agriculture_machine_type | 机械类型 | machine_type, 机械类型 | type_name |
| agriculture_material_info | 物料信息 | material, 物料 | material_name, spec |
| agriculture_material_type | 物料类型 | material_type, 物料类型 | type_name |
| agriculture_plant_method | 种植方法 | plant_method, 种植方法 | method_name |
| agriculture_standard_job | 标准作业 | standard_job, 标准作业 | job_name |
| agriculture_task_employee | 任务人员 | task_employee, 任务人员 | emp_id, task_id |
| agriculture_task_log | 任务日志 | task_log, 任务日志 | log_content |
| agriculture_trace_code | 追溯码 | trace_code, 追溯码 | code, product_id |
| agriculture_trace_record | 追溯记录 | trace_record, 追溯记录 | record_content |
| agriculture_trace_sellpro | 追溯销售 | trace_sellpro, 销售 | product_name |
| agriculture_trace_shop | 追溯商店 | trace_shop, 商店 | shop_name |
| agriculture_trace_staff | 追溯人员 | trace_staff, 追溯人员 | staff_name |
| agriculture_trace_version | 追溯版本 | trace_version, 版本 | version_no |

### 地块管理表（8 个）

| 表名 | 中文名 | 识别关键词 |
|-----|--------|-----------|
| land_aerial_spray | 航空喷洒 | aerial, spray, 航空喷洒 |
| land_attachment | 地块附件 | attachment, 附件 |
| land_plant_plan | 种植计划 | plant_plan, 种植计划 |
| land_sowing | 播种 | sowing, 播种 |
| land_subsoiling | 深松 | subsoiling, 深松 |
| land_tillage | 整地 | tillage, 整地 |
| land_tillage_fertilization | 整地施肥 | fertilization, 施肥 |
| land_weeding | 除草 | weeding, 除草 |

### 作物生长表（8 个）

| 表名 | 中文名 | 识别关键词 |
|-----|--------|-----------|
| crop_growth_report_first | 生长报告第一期 | growth_report_first, 第一期 |
| crop_growth_report_first_group | 生长报告第一期分组 | growth_report_first_group |
| crop_growth_report_second | 生长报告第二期 | growth_report_second, 第二期 |
| crop_growth_report_third | 生长报告第三期 | growth_report_third, 第三期 |
| crop_growth_report_third_zone | 生长报告第三区分组 | growth_report_third_zone |
| crop_growth_report_fourth | 生长报告第四期 | growth_report_fourth, 第四期 |
| crop_yield_record | 产量记录 | yield_record, 产量 |
| crop_yield_record_zone | 产量记录分区 | yield_record_zone |

## 字段映射示例

### 地块信息表（agriculture_land）

| Excel 列名 | 数据库字段 | 类型 | 说明 |
|-----------|-----------|------|------|
| 地块名称 | land_name | VARCHAR | 地块名称 |
| 地块类型 | land_type | VARCHAR | 地块类型 |
| 地块面积 | land_area | DECIMAL | 面积（亩） |
| 地块描述 | land_description | TEXT | 描述信息 |
| 负责人 | person_in_charge | VARCHAR | 负责人姓名 |
| 联系电话 | contact_phone | VARCHAR | 联系电话 |

### 作物批次表（agriculture_crop_batch）

| Excel 列名 | 数据库字段 | 类型 | 说明 |
|-----------|-----------|------|------|
| 批次名称 | batch_name | VARCHAR | 批次名称 |
| 作物名称 | crop_name | VARCHAR | 作物名称 |
| 种植面积 | crop_area | DECIMAL | 面积（亩） |
| 种植日期 | plant_date | DATE | 种植日期 |
| 预计收获日期 | expected_harvest_date | DATE | 预计收获日期 |
| 地块 ID | land_id | BIGINT | 关联地块 |

### IoT 设备表（iot_device）

| Excel 列名 | 数据库字段 | 类型 | 说明 |
|-----------|-----------|------|------|
| 设备名称 | device_name | VARCHAR | 设备名称 |
| 设备编号 | serial_number | VARCHAR | 设备序列号 |
| 设备类型 | device_type | VARCHAR | 设备类型 |
| 安装位置 | install_location | VARCHAR | 安装位置 |
| 状态 | status | INT | 0-离线 1-在线 |

## RAGFlow 集成详解

### 1. RAGFlow 工作原理

RAGFlow 是一个基于大模型的文档解析和检索平台，在本系统中负责：

1. **文档上传**: 接收 Excel/PDF/DOCX 文件
2. **自动切块**: 将文档切分为多个 chunk（数据块）
3. **向量化**: 使用 embedding 模型将文本转换为向量
4. **语义理解**: 通过 Chat Completion API 理解表格结构
5. **字段映射**: 智能识别 Excel 列名与数据库字段的对应关系

### 2. 调用流程

```python
# 1. 上传文档到 RAGFlow
doc_id = self._upload_to_ragflow(file_path)

# 2. 等待 RAGFlow 完成解析
parsing_status = self._wait_for_parsing(doc_id)
# 状态：UNSTART -> RUNNING -> DONE

# 3. 从 RAGFlow 检索数据块
chunks = self._retrieve_from_ragflow(doc_id)

# 4. 调用 RAGFlow Chat API 进行语义理解
url = f"{base_url}/api/v1/chats_openai/{chat_id}/chat/completions"
payload = {
    "model": "qwen",
    "messages": [{"role": "user", "content": prompt}],
    "stream": False,
    "temperature": 0.1,
    "max_tokens": 4000
}
response = requests.post(url, headers=headers, json=payload)

# 5. 解析 RAGFlow 返回的 JSON
recognition_result = json.loads(json_str)
table_name = recognition_result['table_name']
columns = recognition_result['columns']

# 6. 使用识别结果重新解析数据
data_list = self._reparse_with_recognition(chunks, recognition_result)
```

### 3. 提示词工程

**文件**: `configs/prompts/table_structure_recognition_prompt.md`

**作用**: 指导 RAGFlow 的 LLM 识别表格结构

**示例**:
```markdown
# 农业数据表结构识别

请分析以下表格内容，识别表结构和字段映射。

## 支持的表类型

1. agriculture_land（地块信息）
   - 特征：包含地块名称、面积、类型等字段
   - 关键字段：land_name, land_area, land_type

2. agriculture_crop_batch（作物批次）
   - 特征：包含批次名称、作物、面积、日期等字段
   - 关键字段：batch_name, crop_name, crop_area, plant_date

3. agriculture_employee（员工信息）
   - 特征：包含员工姓名、电话、岗位等字段
   - 关键字段：emp_name, phone, position

## 输出格式

请输出 JSON 格式：
{
  "table_name": "表名",
  "confidence": 0.95,
  "columns": [
    {"excel_column": "Excel 列名", "db_field": "数据库字段名"}
  ],
  "reasoning": "识别理由"
}

## 表格内容

[表格内容将在这里]
```

### 4. 错误处理

```python
try:
    # 调用 RAGFlow
    response = requests.post(url, headers=headers, json=payload, timeout=60)
    response.raise_for_status()
    
    # 解析响应
    result = response.json()
    ragflow_response = result['choices'][0]['message']['content']
    
    # 提取 JSON
    json_match = re.search(r'```json\s*(.*?)\s*```', ragflow_response, re.DOTALL)
    if json_match:
        json_str = json_match.group(1)
        recognition_result = json.loads(json_str)
    
except requests.exceptions.Timeout:
    LOGGER.error("RAGFlow 请求超时")
    raise RuntimeError("RAGFlow 请求超时")
except requests.exceptions.RequestException as e:
    LOGGER.error("RAGFlow 请求失败：%s", e)
    raise RuntimeError(f"RAGFlow 请求失败：{str(e)}")
except json.JSONDecodeError as e:
    LOGGER.error("RAGFlow 返回格式错误：%s", e)
    raise RuntimeError(f"RAGFlow 返回格式错误：{str(e)}")
```

## 注意事项

### 1. 文件大小限制
- 单个文件不超过 100MB
- 建议单个文件不超过 50MB（提升解析速度）

### 2. 支持格式
- Excel: .xlsx, .xls（推荐，解析速度最快）
- PDF: .pdf（包含表格的 PDF）
- Word: .docx（包含表格的 Word 文档）

### 3. 字段映射
- 系统使用 RAGFlow 自动识别并映射字段
- 建议在 Excel 中使用标准列名（参考字段映射示例）
- RAGFlow 会智能识别同义词（如"地块名称"和"地块名"）

### 4. 错误处理
- 导入失败的数据会记录在错误日志中
- 可在导入详情中查看错误信息
- 支持部分成功（部分行导入成功，部分失败）

### 5. 性能优化
- 大文件解析时间较长（30 秒 -2 分钟）
- 建议分批导入（每批不超过 1000 行）
- RAGFlow 解析为异步过程，需要轮询等待

### 6. RAGFlow 配置
- 确保 RAGFlow 服务正常运行
- 正确配置 dataset_id 和 chat_id
- 确保 RAGFlow 知识库包含所有 40 个农业表的元数据

## 开发指南

### 1. 添加新表支持

**步骤**:

1. 在 RAGFlow 提示词文件中添加新表特征
   ```bash
   # 编辑 configs/prompts/table_structure_recognition_prompt.md
   # 添加新表的特征描述和关键字段
   ```

2. 更新数据集映射配置
   ```yaml
   # 编辑 configs/ragflow_dataset_map.yaml
   # 在 tables 列表中添加新表名
   ```

3. 在农业后端添加对应的 Mapper 和 Service
   ```java
   // 创建新的 Mapper 接口和 XML
   // 创建新的 Service 实现
   ```

4. 更新数据导入服务
   ```java
   // 在 AgricultureDataImportService 中添加新表的写入逻辑
   private void writeDataToTable(String tableName, List<Map<String, Object>> data) {
       switch (tableName) {
           case "agriculture_new_table":
               writeNewTableData(data);
               break;
           // ...
       }
   }
   ```

**注意**: 不需要修改 KB 平台代码，RAGFlow 会自动学习新表

### 2. 调试技巧

#### 2.1 查看 KB 平台日志
```bash
# 启动时开启调试日志
export KB_LOG_LEVEL=DEBUG
python -m app.main
```

#### 2.2 查看 RAGFlow 日志
```bash
# Docker 查看日志
docker logs -f ragflow

# 或查看日志文件
tail -f /path/to/ragflow/logs/app.log
```

#### 2.3 测试 RAGFlow 连接
```bash
# 测试 RAGFlow API
curl -X GET "http://localhost:32657/api/v1/datasets" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

#### 2.4 测试 KB 平台解析
```bash
# 使用 curl 测试
curl -X POST "http://localhost:18080/api/kb/agriculture:parse" \
  -F "file=@test.xlsx" \
  -F "dry_run=true"  # 测试模式，不写入数据库
```

### 3. 常见问题

#### Q1: RAGFlow 解析超时
**解决**:
- 增加 `RAGFLOW_TIMEOUT_SEC` 配置
- 检查 RAGFlow 服务状态
- 减小文件大小

#### Q2: 表识别错误
**解决**:
- 优化提示词文件，增加表特征描述
- 在 Excel 中添加更多上下文信息
- 手动指定 `target_table` 参数

#### Q3: 字段映射不准确
**解决**:
- 使用标准列名（参考字段映射示例）
- 在提示词中增加字段映射规则
- 添加字段映射白名单

#### Q4: 导入速度慢
**解决**:
- 分批导入（每批 500-1000 行）
- 使用 Excel 格式（解析速度最快）
- 优化 RAGFlow embedding 模型配置

## API 接口文档

### KB 平台接口

#### POST /api/kb/agriculture:parse
解析农业数据文件

**请求**:
```
POST /api/kb/agriculture:parse
Content-Type: multipart/form-data

file: [文件]
target_table: agriculture_land (可选)
dry_run: false (可选)
```

**响应**:
```json
{
  "success": true,
  "file_name": "example.xlsx",
  "file_size": 10240,
  "table_name": "agriculture_land",
  "data": [
    {"land_name": "地块 A", "land_area": 100.5, ...}
  ],
  "parse_report": {
    "total_rows": 100,
    "successful": 98,
    "failed": 2,
    "skipped": 0
  },
  "message": "使用 RAGFlow 成功解析 98 行数据"
}
```

#### GET /api/kb/agriculture:tables
获取支持的表列表

**响应**:
```json
{
  "tables": [
    {"name": "agriculture_land", "description": "地块信息"},
    {"name": "agriculture_crop_batch", "description": "作物批次"},
    ...
  ]
}
```

### 农业系统接口

#### POST /agriculture/import/upload
上传文件并导入

**请求**:
```
POST /agriculture/import/upload
Content-Type: multipart/form-data

file: [文件]
```

**响应**:
```json
{
  "code": 200,
  "msg": "导入成功",
  "data": {
    "file_name": "example.xlsx",
    "table_name": "agriculture_land",
    "total_rows": 100,
    "success_rows": 98,
    "failed_rows": 2
  }
}
```

#### GET /agriculture/import/records
查询导入记录

**请求**:
```
GET /agriculture/import/records?pageNum=1&pageSize=10
```

**响应**:
```json
{
  "code": 200,
  "msg": "操作成功",
  "rows": [
    {
      "id": 1,
      "fileName": "example.xlsx",
      "tableName": "agriculture_land",
      "status": "SUCCESS",
      "importTime": "2024-01-01 10:00:00"
    }
  ],
  "total": 1
}
```

#### GET /agriculture/import/records/{id}
查询导入详情

**请求**:
```
GET /agriculture/import/records/1
```

**响应**:
```json
{
  "code": 200,
  "msg": "操作成功",
  "data": {
    "id": 1,
    "fileName": "example.xlsx",
    "fileSize": 10240,
    "tableName": "agriculture_land",
    "totalRows": 100,
    "successRows": 98,
    "failedRows": 2,
    "status": "SUCCESS",
    "errorMessage": "",
    "importTime": "2024-01-01 10:00:00"
  }
}
```

#### DELETE /agriculture/import/records/{ids}
删除导入记录

**请求**:
```
DELETE /agriculture/import/records/1,2,3
```

**响应**:
```json
{
  "code": 200,
  "msg": "删除成功"
}
```

## 协作开发说明

### 1. 代码规范

#### Python (KB 平台)
- 遵循 PEP 8 编码规范
- 使用 type hints 标注类型
- 使用 docstring 文档字符串
- 日志使用 `logging` 模块

#### Java (农业后端)
- 遵循阿里巴巴 Java 开发手册
- 使用 Javadoc 注释
- 异常统一抛出或捕获处理
- 日志使用 SLF4J

#### Vue (农业前端)
- 遵循 Vue.js 风格指南
- 组件使用 kebab-case 命名
- 使用 ESLint + Prettier
- 注释使用中文

### 2. 版本控制

```bash
# 分支管理
main          # 主分支（生产）
develop       # 开发分支
feature/xxx   # 功能分支

# 提交规范
feat: 新功能
fix: 修复 bug
docs: 文档更新
style: 代码格式
refactor: 重构
test: 测试
chore: 构建/工具
```

### 3. 测试

#### KB 平台测试
```bash
# 单元测试
pytest tests/

# 集成测试
pytest tests/integration/
```

#### 农业后端测试
```bash
# Maven 测试
mvn test

# 运行指定测试
mvn test -Dtest=AgricultureImportControllerTest
```

#### 前端测试
```bash
# 单元测试
npm run test:unit

# E2E 测试
npm run test:e2e
```

### 4. 部署检查清单

- [ ] RAGFlow 服务正常运行
- [ ] KB 平台配置正确（dataset_id, chat_id）
- [ ] 数据库表结构已创建
- [ ] 农业后端配置正确（KB 平台 URL）
- [ ] 前端代理配置正确
- [ ] 所有服务启动成功
- [ ] 测试上传功能正常
- [ ] 测试导入功能正常

## 后续优化

### 短期优化
1. 实现各表的数据写入逻辑（根据 tableName 动态调用对应 Mapper）
2. 添加异步任务处理（大文件上传）
3. 添加数据预览功能（导入前预览）
4. 添加导入模板下载功能

### 中期优化
1. 添加自定义字段映射功能
2. 添加数据校验规则配置
3. 添加批量导入功能（多文件同时上传）
4. 添加导入进度实时展示

### 长期优化
1. 支持更多文件格式（CSV、TXT 等）
2. 支持跨表关联导入
3. 支持数据更新（Upsert）
4. 支持导入数据版本管理
5. 支持导入数据质量分析

## 联系方式

如有问题或建议，请联系开发团队：
- 后端开发：[联系方式]
- 前端开发：[联系方式]
- RAGFlow 配置：[联系方式]

---

**文档版本**: v2.0  
**最后更新**: 2026-05-09  
**维护者**: 开发团队
