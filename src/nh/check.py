"""Pemeriksaan ringan sebelum commit/push: secret dan file sensitif."""

from __future__ import annotations

import re
from pathlib import Path

_SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", ".pytest_cache", "evidence", "reports"}
_KEY_NAMES = {"id_rsa", "id_ed25519", "id_dsa", "credentials", "private.key"}
_TEXT_SUFFIXES = {".md", ".py", ".txt", ".json", ".toml", ".yml", ".yaml", ".cfg", ".conf", ".sh", ".env"}
_SECRET = re.compile(
    r"(?i)\b(?:api[_-]?key|token|password|secret|authorization)\b\s*[:=]\s*[\"']?([A-Za-z0-9_\-]{16,})"
)
_PLACEHOLDERS = {"changeme", "placeholder", "yourtokenhere", "contoh", "example", "redacted", "xxxxxxxxxxxxxxxx"}


def scan(root: Path) -> list[str]:
    issues: list[str] = []
    if not root.is_dir():
        return issues
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        if any(part in _SKIP_DIRS for part in path.parts):
            continue
        name = path.name.lower()
        if name == ".env" or (name.startswith(".env.") and not name.endswith(".example")):
            issues.append(f"{path.relative_to(root)}: file .env tidak boleh di-commit")
            continue
        if name in _KEY_NAMES or name.endswith((".pem", ".key", ".pfx", ".pcap", ".pcapng", ".har")):
            issues.append(f"{path.relative_to(root)}: berkas sensitif")
            continue
        if path.suffix.lower() not in _TEXT_SUFFIXES or path.stat().st_size > 1_000_000:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for number, line in enumerate(text.splitlines(), 1):
            if "nh-allow-fake" in line:
                continue
            for match in _SECRET.finditer(line):
                if match.group(1).lower() in _PLACEHOLDERS:
                    continue
                issues.append(f"{path.relative_to(root)}:{number}: kemungkinan secret dalam teks")
                break
    return issues
