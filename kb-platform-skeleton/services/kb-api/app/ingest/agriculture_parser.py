from __future__ import annotations

"""农业数据解析器 - 完全依赖 RAGFlow 进行智能文档解析。

职责：
- 调用 RAGFlow API 上传文档
- 等待 RAGFlow 完成文档解析和切块
- 从 RAGFlow 检索提取结构化数据
- 使用 RAGFlow 语义理解识别表结构（通过 Prompt 配置）
- 数据验证和转换
- 返回结构化数据供农业系统写入数据库

添加新表：
1. 在 configs/prompts/table_structure_recognition_prompt.md 中添加表特征
2. RAGFlow 会自动学习并识别新表
3. 不需要修改代码

注意：
- 完全依赖 RAGFlow 语义理解
- 不使用本地字段映射
- 不使用本地表名检测
- 所有识别逻辑由 RAGFlow 大模型处理
"""

import logging
import re
import time
import json
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from ..adapters.ragflow import RagflowClient, load_config

LOGGER = logging.getLogger("kb.agriculture.parser")


@dataclass
class ParseReport:
    """解析报告"""
    total_rows: int = 0
    successful: int = 0
    failed: int = 0
    skipped: int = 0
    errors: List[Dict[str, Any]] = field(default_factory=list)


class AgricultureDataParser:
    """农业数据解析器 - 完全依赖 RAGFlow 语义理解
    
    功能：
    1. 上传文件到 RAGFlow 知识库
    2. 触发文档解析和向量化
    3. 从 RAGFlow 检索提取结构化数据
    4. 返回解析结果供农业系统写入数据库
    5. 文件永久保存在 RAGFlow 知识库中，可用于后续检索和问答
    """
    
    def __init__(self, dry_run: bool = False):
        """初始化解析器
        
        Args:
            dry_run: 仅解析不返回数据（用于测试）
        """
        self.dry_run = dry_run
        self.ragflow_client = RagflowClient(load_config())
        # 农业数据集 ID（RAGFlow 中创建的实际知识库 ID）
        self.dataset_id = "6ca1944549b911f19c9c3269c456cc69"
        self.kb_namespace = "agriculture"
        # RAGFlow Chat ID（用于调用 Chat Completion API）
        self.chat_id = "ddb267b34a8811f1871d3269c456cc69"
    
    def _normalize_field_name(self, field_name: str) -> str:
        """标准化字段名（仅做基础格式化，具体映射由 RAGFlow 处理）"""
        field_name = field_name.strip()
        
        # 转换为小写，替换空格和特殊字符
        normalized = field_name.lower()
        normalized = re.sub(r'[\s\-\(\)]+', '_', normalized)
        normalized = re.sub(r'[^\w\u4e00-\u9fff]+', '_', normalized)
        
        return normalized
    
    def parse_file(self, file_path: Path, original_filename: str = None) -> Tuple[str, List[Dict[str, Any]], ParseReport]:
        """使用 RAGFlow 解析文件（唯一解析方式）
        
        流程：
        1. 上传文档到 RAGFlow 进行智能解析（临时使用）
        2. 同时将文件上传到 RAGFlow 知识库进行长期存储和检索
        3. 等待 RAGFlow 完成解析和切块
        4. 调用 RAGFlow Chat API 进行语义理解
        5. RAGFlow 返回表名和字段映射
        6. 使用识别结果解析数据
        
        Args:
            file_path: 临时文件路径
            original_filename: 原始文件名（用于 RAGFlow 存储）
        
        Returns:
            (table_name, data_list, report)
        """
        file_ext = file_path.suffix.lower()
        
        LOGGER.info("使用 RAGFlow 解析文件：%s (格式：%s)", file_path, file_ext)
        
        if file_ext not in [".xlsx", ".xls", ".pdf", ".docx", ".jpg", ".jpeg", ".png"]:
            raise ValueError(f"不支持的文件格式：{file_ext}，仅支持 Excel/PDF/DOCX/图片 文件")
        
        try:
            # 1. 上传文档到 RAGFlow 知识库，传递原始文件名
            LOGGER.info("正在上传文档到 RAGFlow...")
            doc_id = self._upload_to_ragflow(file_path, original_filename)
            LOGGER.info("文档上传成功，doc_id: %s", doc_id)
            
            # 2. 等待 RAGFlow 完成解析
            LOGGER.info("正在等待 RAGFlow 解析文档...")
            parsing_status = self._wait_for_parsing(doc_id)
            LOGGER.info("文档解析完成，状态：%s", parsing_status)
            
            # 3. 从 RAGFlow 检索提取数据
            LOGGER.info("正在从 RAGFlow 检索数据...")
            chunks = self._retrieve_from_ragflow(doc_id)
            LOGGER.info("检索到 %d 个数据块", len(chunks))
            
            # 4. 使用 RAGFlow 语义理解解析为结构化数据
            table_name, data_list, report = self._parse_chunks_to_structured_data(chunks, doc_id)
            
            return table_name, data_list, report
            
        except Exception as e:
            LOGGER.exception("RAGFlow 解析失败")
            raise RuntimeError(f"RAGFlow 解析失败：{str(e)}")
    
    def _upload_to_ragflow(self, file_path: Path, original_filename: str = None) -> str:
        """上传文档到 RAGFlow
        
        Args:
            file_path: 临时文件路径
            original_filename: 原始文件名（用于 RAGFlow 存储）
        """
        try:
            import requests
            
            # 构建上传请求（正确的 API 路径）
            url = f"{self.ragflow_client._config.base_url}/api/v1/datasets/{self.dataset_id}/documents"
            
            # 获取请求头，但移除 Content-Type（让 requests 自动设置 multipart/form-data）
            headers = self.ragflow_client._headers()
            headers.pop("Content-Type", None)
            
            # 使用原始文件名（如果提供），否则使用临时文件名
            upload_name = original_filename if original_filename else file_path.name
            
            with open(file_path, 'rb') as f:
                files = {'file': (upload_name, f, 'application/octet-stream')}
                
                # 添加额外的元数据，确保文档名称被正确存储
                data = {
                    'name': upload_name,
                    'document_name': upload_name
                }
                
                response = requests.post(url, headers=headers, files=files, data=data,
                                       timeout=self.ragflow_client._config.upload_timeout_sec)
                response.raise_for_status()
                
                result = response.json()
                if result.get('code') != 0:
                    raise RuntimeError(f"上传失败：{result.get('message', 'Unknown error')}")
                
                # RAGFlow 返回文档列表
                docs = result.get('data', [])
                if not docs:
                    raise RuntimeError("RAGFlow 返回的文档列表为空")
                
                doc_id = docs[0].get('id')
                if not doc_id:
                    raise RuntimeError("RAGFlow 返回的 doc_id 为空")
                
                # 触发文档解析（RAGFlow 需要手动触发解析）
                LOGGER.info("触发文档解析，doc_id: %s", doc_id)
                self._trigger_parsing(doc_id)
                
                return str(doc_id)
                
        except Exception as e:
            LOGGER.error("上传到 RAGFlow 失败：%s", e)
            raise
    
    def _trigger_parsing(self, doc_id: str):
        """触发 RAGFlow 文档解析
        
        RAGFlow 上传文档后需要手动触发解析，使用 POST /api/v1/datasets/{dataset_id}/chunks
        """
        try:
            import requests
            
            url = f"{self.ragflow_client._config.base_url}/api/v1/datasets/{self.dataset_id}/chunks"
            headers = self.ragflow_client._headers()
            
            # 使用 trigger_chunks API 触发解析
            payload = {"document_ids": [doc_id]}
            response = requests.post(url, headers=headers, json=payload, timeout=10)
            response.raise_for_status()
            
            result = response.json()
            if result.get('code') != 0:
                LOGGER.warning("触发解析响应异常：%s", result.get('message'))
            else:
                LOGGER.info("文档解析已触发")
                
        except Exception as e:
            LOGGER.error("触发文档解析失败：%s", e)
            raise
    
    def _wait_for_parsing(self, doc_id: str, timeout: int = 300, poll_interval: int = 5) -> str:
        """等待 RAGFlow 完成文档解析
        
        Args:
            doc_id: 文档 ID
            timeout: 超时时间（秒）
            poll_interval: 轮询间隔（秒）
            
        Returns:
            解析状态
        """
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            try:
                status = self._get_parsing_status(doc_id)
                LOGGER.info("文档 %s 解析状态：%s", doc_id, status)
                
                # RAGFlow 状态：UNSTART, RUNNING, DONE, FAIL
                if status in ['DONE', '1']:  # 解析完成
                    return status
                elif status in ['FAIL', '3', 'ERROR']:  # 解析失败
                    raise RuntimeError(f"文档解析失败：{doc_id}")
                
                # 继续等待（UNSTART 或 RUNNING）
                time.sleep(poll_interval)
                
            except Exception as e:
                LOGGER.warning("获取解析状态失败：%s", e)
                time.sleep(poll_interval)
        
        raise TimeoutError(f"文档解析超时（{timeout}秒）：{doc_id}")
    
    def _get_parsing_status(self, doc_id: str) -> str:
        """获取文档解析状态"""
        try:
            import requests
            
            # 使用列表查询获取文档状态（单个文档 API 返回的是文件内容）
            url = f"{self.ragflow_client._config.base_url}/api/v1/datasets/{self.dataset_id}/documents"
            headers = self.ragflow_client._headers()
            
            response = requests.get(url, headers=headers, timeout=10, params={"page": 1, "page_size": 100})
            
            # 检查响应是否为空
            if not response.text or not response.text.strip():
                LOGGER.warning("RAGFlow 返回空响应，文档可能正在处理中")
                return "RUNNING"
            
            response.raise_for_status()
            
            result = response.json()
            # RAGFlow 返回格式：{"code": 0, "data": {"docs": [...]}}
            data = result.get('data', {})
            docs = data.get('docs', [])
            
            # 查找目标文档
            doc_data = None
            for doc in docs:
                if doc.get('id') == doc_id:
                    doc_data = doc
                    break
            
            if not doc_data:
                LOGGER.warning("未找到文档 %s，可能正在处理中", doc_id)
                return "RUNNING"
            
            # RAGFlow 使用 run 字段表示处理状态：UNSTART, RUNNING, DONE, FAIL
            run_status = doc_data.get('run', '')
            
            # 也检查 chunk_count 判断是否解析完成
            chunk_count = doc_data.get('chunk_count', 0)
            
            # 优先返回 run 状态
            if run_status:
                return str(run_status)
            
            # 如果 chunk_count > 0，说明解析完成
            if chunk_count > 0:
                return "DONE"
            
            return "RUNNING"
            
        except requests.exceptions.JSONDecodeError as e:
            LOGGER.warning("JSON 解析失败，文档可能正在处理中")
            return "RUNNING"
        except Exception as e:
            LOGGER.error("获取解析状态失败：%s", e)
            raise
    
    def _retrieve_from_ragflow(self, doc_id: str, topk: int = 100) -> List[Dict[str, Any]]:
        """从 RAGFlow 获取指定文档的所有 chunk
        
        直接调用文档 chunk API，只获取当前文档的 chunk，不涉及其他文档。
        避免语义检索因内容类型不同（表格/图片/文本）导致匹配不到的问题。
        """
        try:
            import requests
            
            url = f"{self.ragflow_client._config.base_url}/api/v1/datasets/{self.dataset_id}/documents/{doc_id}/chunks"
            headers = self.ragflow_client._headers()
            
            params = {"page": 1, "page_size": topk}
            
            LOGGER.info("获取文档 chunk：%s", url)
            response = requests.get(url, headers=headers, params=params, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            
            if result.get('code') != 0:
                raise RuntimeError(f"获取 chunk 失败：{result.get('message', 'Unknown error')}")
            
            data = result.get('data', {})
            raw_chunks = data.get('chunks', []) if isinstance(data, dict) else []
            
            chunks = []
            for chunk in raw_chunks:
                chunk_dict = {
                    'doc_id': str(doc_id),
                    'chunk_id': str(chunk.get('id', '')),
                    'content': chunk.get('content', '') or chunk.get('content_with_weight', ''),
                    'title': chunk.get('doc_name', '') or chunk.get('document_name', ''),
                    'score': 1.0,
                    'payload': chunk
                }
                chunks.append(chunk_dict)
            
            LOGGER.info("文档 %s 共获取 %d 个 chunk", doc_id, len(chunks))
            
            return chunks
            
        except Exception as e:
            LOGGER.error("获取文档 chunk 失败：%s", e)
            raise
    
    def _parse_chunks_to_structured_data(self, chunks: List[Dict[str, Any]], doc_id: str = None) -> Tuple[str, List[Dict[str, Any]], ParseReport]:
        """使用 RAGFlow 语义理解解析 chunk 为结构化数据
        
        Args:
            chunks: RAGFlow 返回的 chunk 列表
            doc_id: 文档 ID（用于调用 RAGFlow 对话 API）
            
        Returns:
            (表名，数据列表，解析报告)
        """
        if not chunks:
            LOGGER.warning("没有检索到任何 chunk 数据，doc_id: %s", doc_id)
            report = ParseReport()
            report.errors.append({"message": "RAGFlow 没有解析出任何数据，请检查图片质量或文件格式"})
            return "agriculture_unknown", [], report
        
        # 使用 RAGFlow 语义理解识别表结构
        return self._use_ragflow_semantic_understanding(doc_id, chunks)
    
    def _use_ragflow_semantic_understanding(self, doc_id: str, chunks: List[Dict[str, Any]]) -> Tuple[str, List[Dict[str, Any]], ParseReport]:
        """使用 RAGFlow Chat Completion API 进行语义理解识别表结构
        
        通过调用 RAGFlow Chat API，让 RAGFlow 的 LLM（Qwen）智能识别 Excel 表头并映射到数据库字段
        
        Args:
            doc_id: 文档 ID
            chunks: RAGFlow 返回的 chunk 列表
            
        Returns:
            (表名，数据列表，解析报告)
        """
        try:
            import requests
            
            # 1. 读取提示词文件
            # 路径：kb-platform-skeleton/configs/prompts/table_structure_recognition_prompt.md
            prompt_template_path = Path(__file__).parent.parent.parent.parent.parent / 'configs' / 'prompts' / 'table_structure_recognition_prompt.md'
            
            if prompt_template_path.exists():
                with open(prompt_template_path, 'r', encoding='utf-8') as f:
                    prompt_template = f.read()
            else:
                raise FileNotFoundError(f"提示词文件不存在：{prompt_template_path}")
            
            # 2. 提取表格内容（前几行作为样本）
            sample_table = self._extract_table_sample(chunks)
            
            LOGGER.info("提取的表格样本（前 200 字符）：%s", sample_table[:200])
            
            # 3. 构建完整的提示词（替换占位符）
            prompt = prompt_template.replace("[表格内容将在这里]", sample_table)
            
            LOGGER.info("发送给 RAGFlow 的提示词长度：%d 字符", len(prompt))
            LOGGER.debug("提示词前 500 字符：%s", prompt[:500])
            
            # 4. 调用 RAGFlow Chat Completion API
            # API 端点：POST /api/v1/chats_openai/{chat_id}/chat/completions
            url = f"{self.ragflow_client._config.base_url}/api/v1/chats_openai/{self.chat_id}/chat/completions"
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.ragflow_client._config.token}"
            }
            
            payload = {
                "model": "qwen",  # RAGFlow 会自动解析
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "stream": False,  # 非流式，一次性返回
                "temperature": 0.1,  # 低温度，确保输出稳定
                "max_tokens": 4000  # 足够长的输出
            }
            
            LOGGER.info("调用 RAGFlow Chat Completion API：%s", url)
            response = requests.post(url, headers=headers, json=payload, timeout=60)
            response.raise_for_status()
            
            result = response.json()
            ragflow_response = result.get('choices', [{}])[0].get('message', {}).get('content', '')
            
            LOGGER.info("RAGFlow Chat API 响应长度：%d 字符", len(ragflow_response))
            LOGGER.info("RAGFlow Chat API 响应内容（前 1000 字符）：%s", ragflow_response[:1000])
            
            # 5. 解析 RAGFlow 返回的 JSON
            try:
                # 尝试从响应中提取 JSON（可能包含 markdown 代码块）
                # 先尝试提取 ```json ... ``` 块
                json_match = re.search(r'```json\s*(.*?)\s*```', ragflow_response, re.DOTALL)
                if json_match:
                    json_str = json_match.group(1)
                else:
                    # 尝试提取第一个 JSON 对象
                    json_match = re.search(r'\{.*\}', ragflow_response, re.DOTALL)
                    if json_match:
                        json_str = json_match.group()
                    else:
                        LOGGER.error("无法从响应中提取 JSON，完整响应：%s", ragflow_response)
                        raise ValueError("无法从响应中提取 JSON")
                
                recognition_result = json.loads(json_str)
                
                content_type = recognition_result.get('content_type', 'table')
                table_name = recognition_result.get('table_name', 'agriculture_unknown')
                
                LOGGER.info("RAGFlow 语义理解结果：内容类型=%s, 表名=%s, 置信度=%.2f", 
                           content_type, table_name, recognition_result.get('confidence', 0))
                
                # 6. 根据内容类型使用不同的解析方法
                if content_type == 'text':
                    # 纯文本：从文本中提取结构化数据
                    return self._parse_text_content(chunks, recognition_result)
                else:
                    # 表格：使用原有的表格解析方法
                    return self._reparse_with_recognition(chunks, recognition_result)
                
            except json.JSONDecodeError as e:
                LOGGER.error("RAGFlow 返回的 JSON 解析失败：%s", e)
                LOGGER.error("响应内容（前 500 字符）：%s", ragflow_response[:500])
                raise RuntimeError(f"RAGFlow 返回格式错误：{str(e)}")
                
        except Exception as ragflow_error:
            LOGGER.error("调用 RAGFlow Chat API 失败：%s", ragflow_error)
            raise RuntimeError(f"RAGFlow 语义理解失败：{str(ragflow_error)}")
    
    def _extract_table_sample(self, chunks: List[Dict[str, Any]], max_rows: int = 5) -> str:
        """从 chunks 中提取表格样本
        
        Args:
            chunks: RAGFlow 返回的 chunk 列表
            max_rows: 最大行数
            
        Returns:
            表格样本字符串
        """
        sample_lines = []
        
        for i, chunk in enumerate(chunks[:3]):
            content = chunk.get('content', '')
            lines = content.strip().split('\n')
            
            for line in lines[:max_rows]:
                if line.strip():
                    sample_lines.append(line)
        
        return '\n'.join(sample_lines[:max_rows * 3])
    
    def _parse_text_content(self, chunks: List[Dict[str, Any]], recognition_result: Dict[str, Any]) -> Tuple[str, List[Dict[str, Any]], ParseReport]:
        """解析纯文本内容，从文本中提取结构化数据
        
        Args:
            chunks: RAGFlow 返回的 chunk 列表
            recognition_result: RAGFlow 返回的识别结果（包含 field_mapping）
            
        Returns:
            (表名，数据列表，解析报告)
        """
        table_name = recognition_result.get('table_name', 'agriculture_unknown')
        field_mapping = recognition_result.get('field_mapping', [])
        
        LOGGER.info("纯文本解析：表名=%s, 提取字段数=%d", table_name, len(field_mapping))
        
        report = ParseReport()
        all_data = []
        
        # 构建数据记录（从 field_mapping 中提取 db_field 和 db_value）
        data_record = {}
        
        for mapping in field_mapping:
            db_field = mapping.get('db_field', '')
            db_value = mapping.get('db_value', '')
            
            if db_field and db_value:
                data_record[db_field] = db_value
        
        # 添加默认字段
        default_fields = recognition_result.get('default_fields', {})
        for key, value in default_fields.items():
            if key not in data_record:
                if value == 'now()':
                    data_record[key] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                else:
                    data_record[key] = value.strip("'")
        
        if data_record:
            all_data.append(data_record)
            report.successful = 1
            report.total_rows = 1
            LOGGER.info("纯文本解析成功，提取数据：%s", data_record)
        else:
            report.failed = 1
            report.total_rows = 1
            report.errors.append({"message": "未能从文本中提取有效数据"})
            LOGGER.warning("纯文本解析失败：未提取到任何数据")
        
        return table_name, all_data, report
    
    def _reparse_with_recognition(self, chunks: List[Dict[str, Any]], recognition_result: Dict[str, Any]) -> Tuple[str, List[Dict[str, Any]], ParseReport]:
        """使用识别结果重新解析数据
        
        Args:
            chunks: RAGFlow 返回的 chunk 列表
            recognition_result: RAGFlow 返回的识别结果
            
        Returns:
            (表名，数据列表，解析报告)
        """
        table_name = recognition_result.get('table_name', 'agriculture_unknown')
        columns = recognition_result.get('columns', [])
        
        # 构建字段映射
        field_mapping = {}
        for col in columns:
            excel_col = col.get('excel_column', '')
            db_field = col.get('db_field', '')
            if excel_col and db_field:
                field_mapping[excel_col] = db_field
        
        # 对于 asset_data 表，如果缺少必需字段，进行智能推断
        if table_name == 'asset_data':
            if 'item_code' not in field_mapping.values():
                # 尝试找项目编码
                for key in ['项目编码', '编码', 'code']:
                    if key not in field_mapping:
                        field_mapping[key] = 'item_code'
                        break
            
            if 'item_name' not in field_mapping.values():
                # 尝试找项目名称（支持多种表头名称）
                for key in ['项目名称', '项目', '名称', 'name']:
                    if key not in field_mapping:
                        field_mapping[key] = 'item_name'
                        break
            
            if 'item_type' not in field_mapping.values():
                # 尝试找项目类型
                for key in ['项目类型', '类型', 'type']:
                    if key not in field_mapping:
                        field_mapping[key] = 'item_type'
                        break
        
        LOGGER.info("使用 RAGFlow 识别的字段映射：%s", field_mapping)
        
        # 使用识别结果重新解析数据
        report = ParseReport()
        all_data = []
        
        for chunk in chunks:
            report.total_rows += 1
            content = chunk.get('content', '')
            
            try:
                # 使用识别的字段映射提取数据
                extracted_data = self._extract_table_with_mapping(content, field_mapping)
                
                if extracted_data:
                    all_data.extend(extracted_data)
                    report.successful += len(extracted_data)
                else:
                    report.skipped += 1
                    
            except Exception as e:
                LOGGER.warning("解析 chunk 失败：%s", e)
                report.failed += 1
                report.errors.append({
                    'chunk_id': chunk.get('chunk_id'),
                    'error': str(e)
                })
        
        return table_name, all_data, report
    
    def _extract_table_with_mapping(self, content: str, field_mapping: Dict[str, str]) -> List[Dict[str, Any]]:
        """使用字段映射提取表格数据
        
        Args:
            content: chunk 内容（可能是 HTML 或文本表格）
            field_mapping: Excel 列名到数据库字段的映射
            
        Returns:
            结构化数据列表
        """
        extracted_data = []
        
        # 尝试解析 HTML 表格
        if '<tr>' in content.lower() or '<th>' in content.lower():
            extracted_data = self._extract_html_table(content, field_mapping)
            if extracted_data:
                return extracted_data
        
        # 尝试解析文本表格（| 分隔）
        lines = content.strip().split('\n')
        if len(lines) < 2:
            return []
        
        # 第一行作为表头
        headers = []
        for cell in lines[0].split('|'):
            cell = cell.strip()
            if cell:
                # 使用识别的字段映射
                if cell in field_mapping:
                    headers.append(field_mapping[cell])
                else:
                    headers.append(self._normalize_field_name(cell))
        
        if not headers:
            return []
        
        # 解析数据行
        for line in lines[1:]:
            if not line.strip():
                continue
            
            cells = line.split('|')
            if len(cells) != len(headers):
                continue
            
            row_data = {}
            for idx, cell in enumerate(cells):
                field_name = headers[idx]
                cell_value = cell.strip()
                
                # 简单类型转换（数字、布尔值等）
                row_data[field_name] = self._convert_simple_type(cell_value)
            
            # 添加默认字段
            row_data.setdefault("create_time", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
            row_data.setdefault("del_flag", "0")
            row_data.setdefault("status", "0")
            row_data.setdefault("sort_order", 0)
            row_data.setdefault("company_id", 1)  # 默认企业 ID
            
            extracted_data.append(row_data)
        
        return extracted_data
    
    def _extract_html_table(self, content: str, field_mapping: Dict[str, str]) -> List[Dict[str, Any]]:
        """解析 HTML 表格
        
        Args:
            content: HTML 内容
            field_mapping: 表头到数据库字段的映射
            
        Returns:
            结构化数据列表
        """
        try:
            import re
            
            # 提取所有 <tr> 标签
            tr_pattern = re.compile(r'<tr[^>]*>(.*?)</tr>', re.DOTALL | re.IGNORECASE)
            rows = tr_pattern.findall(content)
            
            if not rows:
                return []
            
            # 解析表头
            headers = []
            data_rows = []
            
            for i, row in enumerate(rows):
                # 提取 <th> 或 <td>
                cell_pattern = re.compile(r'<t[hd][^>]*>(.*?)</t[hd]>', re.DOTALL | re.IGNORECASE)
                cells = cell_pattern.findall(row)
                
                # 清理单元格内容
                cells = [re.sub(r'<[^>]+>', '', cell).strip() for cell in cells]
                
                if i == 0:
                    # 第一行作为表头
                    for cell in cells:
                        if cell in field_mapping:
                            headers.append(field_mapping[cell])
                        else:
                            # 尝试智能匹配
                            matched_field = self._smart_match_field(cell, field_mapping)
                            if matched_field:
                                headers.append(matched_field)
                            else:
                                headers.append(self._normalize_field_name(cell))
                else:
                    # 数据行
                    data_rows.append(cells)
            
            if not headers or len(headers) == 0:
                return []
            
            # 转换为结构化数据
            extracted_data = []
            for row_cells in data_rows:
                if len(row_cells) != len(headers):
                    continue
                
                row_data = {}
                for idx, cell_value in enumerate(row_cells):
                    field_name = headers[idx]
                    row_data[field_name] = self._convert_simple_type(cell_value)
                
                # 添加默认字段
                row_data.setdefault("create_time", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
                row_data.setdefault("del_flag", "0")
                row_data.setdefault("status", "0")
                row_data.setdefault("sort_order", 0)
                row_data.setdefault("company_id", 1)  # 默认企业 ID
                
                extracted_data.append(row_data)
            
            return extracted_data
            
        except Exception as e:
            LOGGER.warning("解析 HTML 表格失败：%s", e)
            return []
    
    def _smart_match_field(self, cell_name: str, field_mapping: Dict[str, str]) -> Optional[str]:
        """智能匹配字段名
        
        Args:
            cell_name: 表格中的单元格名称
            field_mapping: 已知的字段映射
            
        Returns:
            匹配的数据库字段名，如果没有匹配则返回 None
        """
        cell_name = cell_name.strip()
        
        # 直接匹配
        if cell_name in field_mapping:
            return field_mapping[cell_name]
        
        # 尝试部分匹配
        for key, value in field_mapping.items():
            if cell_name in key or key in cell_name:
                return value
        
        # 对于 asset_data 表的特殊处理
        asset_field_keywords = {
            'item_code': ['项目编码', '编码', 'code', '编号'],
            'item_name': ['项目名称', '名称', 'name', '项目'],
            'item_type': ['项目类型', '类型', 'type', '类别'],
            'current_amount': ['本期金额', '本期数', 'current', '本期'],
            'previous_amount': ['上期金额', '上期数', 'previous', '上期'],
            'year_accumulated': ['本年累计', '累计', 'accumulated', 'year']
        }
        
        for field_name, keywords in asset_field_keywords.items():
            for keyword in keywords:
                if keyword in cell_name.lower() or keyword in cell_name:
                    return field_name
        
        return None
    
    def _convert_simple_type(self, value: str) -> Any:
        """简单类型转换（字符串 → 数字/布尔值）
        
        Args:
            value: 字符串值（可能包含千分位、货币符号等）
            
        Returns:
            转换后的值
        """
        import re
        
        if not value or value.strip() == "":
            return None
        
        # 清理字符串：移除货币符号、千分位分隔符、空格等
        cleaned = value.strip()
        cleaned = re.sub(r'[¥$€￥,\s]', '', cleaned)  # 移除货币符号和千分位
        
        # 如果是括号数字，表示负数，如 (100) = -100
        if cleaned.startswith('(') and cleaned.endswith(')'):
            cleaned = '-' + cleaned[1:-1]
        
        # 尝试转换为整数
        try:
            return int(cleaned)
        except (ValueError, TypeError):
            pass
        
        # 尝试转换为浮点数
        try:
            return float(cleaned)
        except (ValueError, TypeError):
            pass
        
        # 返回字符串
        return value.strip()
