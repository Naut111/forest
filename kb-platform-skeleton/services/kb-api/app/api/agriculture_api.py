from __future__ import annotations

"""农业数据上传 API - 使用 RAGFlow 智能解析上传的文件。

职责：
- 接收文件上传（Excel/PDF/DOCX）
- 调用 RAGFlow 进行文档解析和数据提取
- 利用 RAGFlow 的向量化和语义检索能力
- 返回解析结果供农业系统写入数据库
"""

import logging
import tempfile
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from ..ingest.agriculture_parser import AgricultureDataParser

LOGGER = logging.getLogger("kb.api.agriculture")

router = APIRouter()

# 支持的文件格式
ALLOWED_EXTENSIONS = {".pdf", ".xlsx", ".xls", ".docx", ".jpg", ".jpeg", ".png"}


@router.post("/agriculture:parse")
async def parse_agriculture_file(
    file: UploadFile = File(..., description="上传的文件（Excel/PDF/DOCX）"),
    target_table: Optional[str] = Form(None, description="目标表名（可选，自动识别）"),
    dry_run: bool = Form(False, description="测试模式（仅解析不返回数据）"),
):
    """解析农业数据文件（使用 RAGFlow）
    
    使用 RAGFlow 进行智能文档解析：
    1. 上传文档到 RAGFlow 知识库
    2. RAGFlow 自动解析文档并创建向量索引
    3. 通过语义检索提取结构化数据
    4. 返回解析结果供农业系统写入数据库
    5. 文件永久保存在 RAGFlow 知识库中，可用于后续检索和问答
    
    支持的文件格式:
    - Excel (.xlsx, .xls): 地块信息、作物批次、设备信息等
    - PDF (.pdf): 包含表格的 PDF 文档
    - DOCX (.docx): 包含表格的 Word 文档
    - 图片 (.jpg, .jpeg, .png): 包含表格/数据的图片，RAGFlow 会自动 OCR 识别
    
    自动检测的数据类型:
    - 地块信息 (agriculture_land)
    - 作物批次 (agriculture_crop_batch)
    - 种质资源 (agriculture_germplasm)
    - IoT 设备 (iot_device)
    - IoT 产品 (iot_product)
    - 员工信息 (agriculture_employee)
    - 农事任务 (agriculture_batch_task)
    - 物料信息 (agriculture_material_info)
    - 资产数据 (asset_data)
    
    Args:
        file: 上传的文件
        target_table: 目标表名（可选，如果不提供则自动识别）
        dry_run: 测试模式（仅解析不返回数据）
    
    Returns:
        解析结果，包含表名、数据和解析报告
    """
    # 验证文件扩展名
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"不支持的文件格式：{file_ext}，仅支持 {', '.join(ALLOWED_EXTENSIONS)}"
        )
    
    try:
        # 保存上传文件到临时目录
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_ext) as tmp_file:
            content = await file.read()
            tmp_file.write(content)
            tmp_file_path = Path(tmp_file.name)
        
        LOGGER.info("File saved to: %s", tmp_file_path)
        
        try:
            # 使用 RAGFlow 解析文件，传递原始文件名
            parser = AgricultureDataParser(dry_run=dry_run)
            table_name, data_list, report = parser.parse_file(tmp_file_path, original_filename=file.filename)
            
            # 如果指定了目标表，覆盖自动识别的结果
            if target_table:
                table_name = target_table
            
            # 构建响应
            response = {
                "success": True,
                "file_name": file.filename,
                "file_size": len(content),
                "table_name": table_name,
                "parse_report": {
                    "total_rows": report.total_rows,
                    "successful": report.successful,
                    "failed": report.failed,
                    "skipped": report.skipped,
                },
                "data": data_list if not dry_run else [],
                "message": f"使用 RAGFlow 成功解析 {report.successful} 行数据",
            }
            
            if report.errors:
                response["errors"] = report.errors[:20]
                response["total_errors"] = len(report.errors)
            
            if dry_run:
                response["message"] = "测试模式：使用 RAGFlow 解析，未返回数据"
                response["data"] = []
            
            return response
        
        finally:
            # 清理临时文件
            try:
                tmp_file_path.unlink()
            except Exception:
                pass
    
    except ValueError as e:
        LOGGER.error("Validation error: %s", e)
        raise HTTPException(status_code=400, detail=str(e))
    except TimeoutError as e:
        LOGGER.error("RAGFlow timeout: %s", e)
        raise HTTPException(status_code=504, detail=f"RAGFlow 解析超时：{str(e)}")
    except Exception as e:
        LOGGER.exception("Failed to parse agriculture file with RAGFlow")
        raise HTTPException(status_code=500, detail=f"RAGFlow 解析失败：{str(e)}")


@router.get("/agriculture:tables")
async def list_agriculture_tables():
    """获取支持的农业数据表列表"""
    from ..ingest.agriculture_parser import AgricultureDataParser
    
    tables = {}
    for key, table_name in AgricultureDataParser.TABLE_MAPPINGS.items():
        if table_name not in tables:
            tables[table_name] = []
        tables[table_name].append(key)
    
    return {
        "tables": [
            {
                "table_name": table_name,
                "aliases": aliases,
            }
            for table_name, aliases in tables.items()
        ]
    }
