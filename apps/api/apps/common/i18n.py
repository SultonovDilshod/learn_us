"""Helpers for `{uz, ru, en}` JSONB fields."""
from __future__ import annotations

from typing import Any

DEFAULT_LANG = "uz"
SUPPORTED = ("uz", "ru", "en")


def t(value: dict[str, Any] | None, lang: str | None = None) -> str:
    """Return the translation for ``lang`` with safe fallback."""
    if not value:
        return ""
    if lang and value.get(lang):
        return str(value[lang])
    if value.get(DEFAULT_LANG):
        return str(value[DEFAULT_LANG])
    for code in SUPPORTED:
        if value.get(code):
            return str(value[code])
    return ""


def normalize(value: Any) -> dict[str, str]:
    """Force a value into the `{uz, ru, en}` shape."""
    if isinstance(value, dict):
        return {code: str(value.get(code, "")) for code in SUPPORTED}
    text = str(value or "")
    return {code: text if code == DEFAULT_LANG else "" for code in SUPPORTED}
