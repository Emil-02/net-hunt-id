"""Pembuatan struktur engagement dan rendering laporan."""

from __future__ import annotations

import re
from datetime import date
from pathlib import Path

from .redact import redact

_TARGET = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
_TEMPLATES = Path(__file__).parent / "templates"


def template_dir() -> Path:
    return _TEMPLATES


def init_engagement(base: Path, target: str) -> Path:
    """Buat folder engagement baru. Nama target divalidasi ketat."""
    if not _TARGET.match(target) or target in {".", ".."}:
        raise ValueError("nama target hanya boleh huruf/angka, titik, dash, underscore; awal alfanumerik")
    root = base / target
    if root.exists():
        return root
    for folder in ("findings", "evidence"):
        (root / folder).mkdir(parents=True, exist_ok=True)
    for name in ("CLAUDE.md", "scope.md", "notes.md", "finding.md", "report-id.md", "report-en.md"):
        source = _TEMPLATES / name
        (root / name).write_text(source.read_text(encoding="utf-8").replace("{{TARGET}}", target), encoding="utf-8")
    # Codex CLI dan OpenCode membaca AGENTS.md; isinya sama dengan CLAUDE.md.
    (root / "AGENTS.md").write_text((root / "CLAUDE.md").read_text(encoding="utf-8"), encoding="utf-8")
    (root / "submissions.txt").write_text("# ID submission (satu per baris)\n", encoding="utf-8")
    (root / "findings" / "README.md").write_text(
        "# Findings\n\nSatu berkas per temuan: `finding-01-nama.md`. Gunakan `finding.md` sebagai templat.\n",
        encoding="utf-8",
    )
    (root / "evidence" / ".gitignore").write_text("*\n!.gitignore\n", encoding="utf-8")
    return root


def render_report(content: str, lang: str = "id", target: str = "target") -> str:
    name = "report-en.md" if lang == "en" else "report-id.md"
    template = (_TEMPLATES / name).read_text(encoding="utf-8")
    return (
        template.replace("{{TARGET}}", target)
        .replace("{{CONTENT}}", redact(content))
        .replace("{{DATE}}", date.today().isoformat())
    )
