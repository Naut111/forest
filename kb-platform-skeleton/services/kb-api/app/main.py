from __future__ import annotations

"""KB API 应用入口（HTTP + MCP）。"""

from .api.http import app

__all__ = ["app"]


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=18080)
