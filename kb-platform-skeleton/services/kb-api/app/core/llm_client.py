from __future__ import annotations

"""Shared LLM HTTP client for all modules (query rewrite, conversation, grounding).

Centralizes API key management, timeout, and error handling so each
module doesn't need to reimplement auth headers.

Each module can override the URL/model/key via its own env vars; this
module provides the common call function.
"""

import logging
import os
from typing import Any, Dict, List, Optional

LOGGER = logging.getLogger("kb.llm_client")


def _get_api_key(module_key_env: str = "") -> str:
    """Resolve API key: module-specific env > shared KB_LLM_API_KEY."""
    if module_key_env:
        key = (os.getenv(module_key_env, "") or "").strip()
        if key:
            return key
    return (os.getenv("KB_LLM_API_KEY", "") or "").strip()


def call_llm_chat(
    *,
    url: str,
    model: str = "default",
    messages: List[Dict[str, str]],
    max_tokens: int = 200,
    temperature: float = 0.3,
    timeout_sec: float = 8.0,
    api_key_env: str = "",
) -> Optional[str]:
    """Call an OpenAI-compatible chat completions endpoint.

    Returns the assistant's text response, or None on failure.
    Handles auth header injection for cloud APIs (Qwen/DeepSeek/OpenAI).
    """
    import requests

    if not url:
        return None

    api_key = _get_api_key(api_key_env)

    headers: Dict[str, str] = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    payload: Dict[str, Any] = {
        "model": model or "default",
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": temperature,
    }

    try:
        resp = requests.post(url, json=payload, headers=headers, timeout=timeout_sec)
        resp.raise_for_status()
        data = resp.json()
        choices = data.get("choices", [])
        if choices:
            return (choices[0].get("message", {}).get("content", "") or "").strip()
        return None
    except Exception as exc:
        LOGGER.warning("LLM call failed (%s): %s", url[:60], exc)
        return None
