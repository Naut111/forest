from __future__ import annotations

"""结构化错误码体系，对齐 grid-platform-mcp 的 ToolAPIError 协议。

MCP 侧依赖 HTTP status + retriable + kind 来做降级/重试决策，
KB 必须返回结构化错误而非纯文本，才能让 MCP 正确映射 DegradeReason。
"""

from typing import Any, Dict


class KBErrorBase(Exception):
    """所有 KB 结构化错误的基类。"""

    code: int = 0
    kind: str = ""
    retriable: bool = False
    retry_after_ms: int = 0

    def __init__(self, message: str = "") -> None:
        super().__init__(message)
        self.message = message

    def to_response(self) -> Dict[str, Any]:
        return {
            "code": self.code,
            "message": self.message,
            "retriable": self.retriable,
            "retry_after_ms": self.retry_after_ms,
            "kind": self.kind,
        }


class KBValidationError(KBErrorBase):
    """请求参数校验失败 → 400"""
    code = 1001
    kind = "invalid_params"
    retriable = False


class KBMissingParamsError(KBErrorBase):
    """缺少必需参数 → 400"""
    code = 1002
    kind = "missing_params"
    retriable = False


class KBACLError(KBErrorBase):
    """ACL / 租户权限拒绝 → 403"""
    code = 2001
    kind = "acl_denied"
    retriable = False


class KBDatasetNotFoundError(KBErrorBase):
    """Dataset 不存在或未注册 → 404"""
    code = 2002
    kind = "dataset_not_found"
    retriable = False


class KBAuthError(KBErrorBase):
    """内部服务认证失败 → 401"""
    code = 2003
    kind = "auth"
    retriable = False


class KBUpstreamError(KBErrorBase):
    """上游服务（Ragflow/UltraRAG）调用失败 → 502"""
    code = 3001
    kind = "upstream"
    retriable = True


class KBUpstreamTimeout(KBErrorBase):
    """上游服务超时 → 504"""
    code = 3002
    kind = "upstream_timeout"
    retriable = True
    retry_after_ms = 2000


class KBBackpressureError(KBErrorBase):
    """并发背压拒绝 → 503"""
    code = 4001
    kind = "backpressure"
    retriable = True
    retry_after_ms = 500


# Convenience alias used by error_codes import
KBError = KBErrorBase
