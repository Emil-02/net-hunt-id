"""Redaksi data pribadi dan kredensial sebelum laporan dibagikan."""

from __future__ import annotations

import re

_EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")
_PHONE = re.compile(r"(?<!\d)(?:\+62|0)8\d{8,12}(?!\d)")
_SECRET = re.compile(
    r"(?i)\b(?P<key>api[_-]?key|token|password|secret|authorization)"
    r"\b\s*[:=]\s*[\"']?(?P<value>[A-Za-z0-9_\-]{16,})"
)
_COOKIE = re.compile(r"(?i)\bcookie:\s*[^\n]*")
_PLACEHOLDERS = {"changeme", "placeholder", "yourtokenhere", "contoh", "example", "redacted"}


def redact(text: str) -> str:
    def secret_sub(match: re.Match[str]) -> str:
        value = match.group("value")
        if value.lower() in _PLACEHOLDERS:
            return match.group(0)
        return f"{match.group('key')}=[REDACTED]"

    text = _SECRET.sub(secret_sub, text)
    text = _COOKIE.sub("Cookie: [REDACTED]", text)
    text = _EMAIL.sub("[email-redacted]", text)
    text = _PHONE.sub("[phone-redacted]", text)
    return text
