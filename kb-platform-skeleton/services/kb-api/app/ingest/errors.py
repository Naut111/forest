from __future__ import annotations

"""入库错误类型定义。"""


class RetryableIngestError(RuntimeError):
    """可重试错误：短期故障或异步未完成。"""


class FatalIngestError(RuntimeError):
    """不可重试错误：配置缺失、数据不一致等。"""
