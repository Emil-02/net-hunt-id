"""Pemeriksaan ringan sebelum commit/push: secret dan file sensitif."""

from __future__ import annotations

import subprocess
from pathlib import Path

from .redact import find_secrets, has_private_key, logical_lines

_SKIP_DIRS = {
    ".git",
    "node_modules",
    ".venv",
    "venv",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "evidence",
}
_KEY_NAMES = {
    "id_rsa",
    "id_ed25519",
    "id_ecdsa",
    "id_dsa",
    "credentials",
    "private.key",
    ".netrc",
    ".pgpass",
    ".htpasswd",
}
_SENSITIVE_SUFFIXES = (
    ".pem",
    ".key",
    ".pfx",
    ".p12",
    ".jks",
    ".kdbx",
    ".ovpn",
    ".pcap",
    ".pcapng",
    ".cap",
    ".har",
    ".backup",
)
_BINARY_SUFFIXES = {
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".webp",
    ".ico",
    ".pdf",
    ".zip",
    ".gz",
    ".tgz",
    ".xz",
    ".7z",
    ".whl",
    ".so",
    ".dll",
    ".exe",
    ".img",
    ".iso",
    ".npk",
    ".woff",
    ".woff2",
    ".ttf",
}
_TEMPLATE_HINTS = ("example", "sample", "template", "dist")
_MAX_SIZE = 1_000_000


def _git_files(root: Path) -> list[Path] | None:
    """Files git would commit (tracked + untracked, minus .gitignore); None if not a repo."""
    try:
        result = subprocess.run(
            ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
            cwd=root,
            capture_output=True,
            check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return None
    names = [n for n in result.stdout.decode("utf-8", "replace").split("\0") if n]
    return sorted(root / n for n in names)


def _walk(root: Path) -> list[Path]:
    files = []
    for path in sorted(root.rglob("*")):
        if path.is_file() and not any(part in _SKIP_DIRS for part in path.relative_to(root).parts[:-1]):
            files.append(path)
    return files


def _is_env_file(name: str) -> bool:
    if name == ".env":
        return True
    if name.startswith(".env.") or name.endswith(".env"):
        return not any(hint in name for hint in _TEMPLATE_HINTS)
    return False


def _read_text(path: Path) -> str | None:
    if path.suffix.lower() in _BINARY_SUFFIXES:
        return None
    try:
        if path.stat().st_size > _MAX_SIZE:
            return None
        data = path.read_bytes()
    except OSError:
        return None
    if b"\0" in data[:8192]:
        return None
    return data.decode("utf-8", errors="ignore")


def scan(root: Path) -> list[str]:
    """Cari file sensitif dan secret di semua file yang akan ikut ter-commit."""
    issues: list[str] = []
    if not root.is_dir():
        return issues
    files = _git_files(root)
    if files is None:
        files = _walk(root)
    for path in files:
        if not path.is_file():
            continue
        rel = path.relative_to(root)
        name = path.name.lower()
        if _is_env_file(name):
            issues.append(f"{rel}: file .env tidak boleh di-commit")
            continue
        if name in _KEY_NAMES or name.startswith("id_rsa") or name.endswith(_SENSITIVE_SUFFIXES):
            issues.append(f"{rel}: berkas sensitif")
            continue
        text = _read_text(path)
        if text is None:
            continue
        if has_private_key(text) and "nh-allow-fake" not in text:
            issues.append(f"{rel}: berisi private key")
            continue
        section = ""
        for number, line in logical_lines(text):
            if "nh-allow-fake" in line:
                continue
            stripped = line.strip()
            if stripped.startswith("/") and "=" not in stripped:
                section = stripped  # header bagian export RouterOS, mis. "/snmp community"
            context = f"{section} {stripped}" if section and stripped.startswith(("add ", "set ")) else line
            labels = find_secrets(context)
            if labels:
                issues.append(f"{rel}:{number}: kemungkinan secret ({labels[0]})")
    return issues
