"""Penemuan, validasi, dan instalasi SKILL.md."""

from __future__ import annotations

import re
import shutil
from dataclasses import dataclass, field
from pathlib import Path

_NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
_REQUIRED_SECTIONS = ("## Pemeriksaan", "## Bukti minimal", "## Gate validasi", "## English summary")
_ALLOWED_KEYS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}

TARGETS = {
    "claude": Path("~/.claude/skills"),
    "agents": Path("~/.agents/skills"),
}
CLAUDE_COMMANDS = Path("~/.claude/commands")
COMMAND_PREFIX = "nh-"


@dataclass(frozen=True)
class Skill:
    name: str
    description: str
    category: str
    path: Path
    frontmatter: dict[str, str] = field(default_factory=dict, compare=False)
    metadata: dict[str, str] = field(default_factory=dict, compare=False)


def skills_root() -> Path:
    """Folder skill: hasil paket (`nh/_skills`) atau `skills/` di repo saat pengembangan."""
    packaged = Path(__file__).parent / "_skills"
    if packaged.is_dir():
        return packaged
    return Path(__file__).resolve().parents[2] / "skills"


def commands_root() -> Path:
    """Folder slash command Claude Code: hasil paket (`nh/_commands`) atau `commands/` di repo."""
    packaged = Path(__file__).parent / "_commands"
    if packaged.is_dir():
        return packaged
    return Path(__file__).resolve().parents[2] / "commands"


def install_commands(dest: Path, root: Path | None = None, force: bool = False) -> tuple[list[str], list[str]]:
    """Salin `commands/*.md` ke ``dest`` dengan awalan ``nh-`` (mis. `/nh-engage`)."""
    root = root or commands_root()
    installed: list[str] = []
    skipped: list[str] = []
    if not root.is_dir():
        return installed, skipped
    dest.mkdir(parents=True, exist_ok=True)
    for source in sorted(root.glob("*.md")):
        target = dest / f"{COMMAND_PREFIX}{source.name}"
        name = target.stem
        if target.exists() and not force:
            skipped.append(name)
            continue
        shutil.copyfile(source, target)
        installed.append(name)
    return installed, skipped


def _unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def parse_frontmatter(text: str) -> tuple[dict[str, str], dict[str, str]] | None:
    """Parser YAML minimal untuk frontmatter skill (kunci datar + blok `metadata`)."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    try:
        end = next(i for i, line in enumerate(lines[1:], 1) if line.strip() == "---")
    except StopIteration:
        return None
    top: dict[str, str] = {}
    meta: dict[str, str] = {}
    current = ""
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line.startswith((" ", "\t")):
            if current == "metadata" and ":" in line:
                key, _, value = line.strip().partition(":")
                meta[key.strip()] = _unquote(value)
            continue
        key, sep, value = line.partition(":")
        if not sep:
            continue
        current = key.strip()
        top[current] = _unquote(value)
    return top, meta


def load_skill(path: Path) -> Skill | None:
    parsed = parse_frontmatter(path.read_text(encoding="utf-8"))
    if parsed is None:
        return None
    top, meta = parsed
    category = meta.get("category") or path.parent.parent.name
    return Skill(top.get("name", ""), top.get("description", ""), category, path, top, meta)


def discover(root: Path | None = None) -> list[Path]:
    root = root or skills_root()
    if not root.is_dir():
        return []
    return sorted(root.rglob("SKILL.md"))


def load_all(root: Path | None = None) -> list[Skill]:
    skills = []
    for path in discover(root):
        skill = load_skill(path)
        if skill is not None:
            skills.append(skill)
    return sorted(skills, key=lambda s: (s.category, s.name))


def catalog_markdown(root: Path | None = None) -> str:
    """Katalog skill dalam Markdown; dipakai untuk `docs/skills.md`."""
    root = root or skills_root()
    skills = load_all(root)
    lines = [
        "# Katalog Skill",
        "",
        "<!-- Dibuat oleh `nh skills list --markdown`; jangan diedit manual. -->",
        "",
        f"Total: **{len(skills)} skill**.",
    ]
    category = None
    for skill in skills:
        if skill.category != category:
            category = skill.category
            lines += ["", f"## {category}", "", "| Skill | Kapan dipakai |", "| --- | --- |"]
        rel = skill.path.relative_to(root).as_posix()
        description = skill.description.replace("|", "\\|")
        lines.append(f"| [`{skill.name}`](../skills/{rel}) | {description} |")
    return "\n".join(lines) + "\n"


def lint(root: Path | None = None) -> list[str]:
    """Kembalikan daftar masalah; kosong berarti semua skill valid."""
    root = root or skills_root()
    problems: list[str] = []
    seen: dict[str, Path] = {}
    paths = discover(root)
    if not paths:
        return [f"{root}: tidak ada SKILL.md"]
    for path in paths:
        rel = path.relative_to(root)
        text = path.read_text(encoding="utf-8")
        parsed = parse_frontmatter(text)
        if parsed is None:
            problems.append(f"{rel}: frontmatter YAML (---) tidak ditemukan")
            continue
        top, meta = parsed
        name = top.get("name", "")
        description = top.get("description", "")
        if not _NAME.match(name) or len(name) > 64:
            problems.append(f"{rel}: name '{name}' harus huruf kecil/angka/dash, maks 64")
        if name != path.parent.name:
            problems.append(f"{rel}: name '{name}' harus sama dengan nama folder '{path.parent.name}'")
        if not description:
            problems.append(f"{rel}: description kosong")
        elif len(description) > 1024:
            problems.append(f"{rel}: description lebih dari 1024 karakter")
        for key in sorted(set(top) - _ALLOWED_KEYS):
            problems.append(f"{rel}: kunci frontmatter '{key}' tidak dikenal; pindahkan ke metadata")
        if meta.get("category") and meta["category"] != path.parent.parent.name:
            problems.append(f"{rel}: metadata.category '{meta['category']}' tidak cocok dengan folder")
        for section in _REQUIRED_SECTIONS:
            if not re.search(rf"^{re.escape(section)}\s*$", text, re.MULTILINE):
                problems.append(f"{rel}: bagian '{section}' wajib ada")
        if name in seen:
            problems.append(f"{rel}: name '{name}' duplikat dengan {seen[name].relative_to(root)}")
        seen[name] = path
    return problems


def install(dest: Path, root: Path | None = None, force: bool = False) -> tuple[list[str], list[str]]:
    """Salin setiap folder skill ke ``dest/<name>/``. Kembalikan (terpasang, dilewati)."""
    installed: list[str] = []
    skipped: list[str] = []
    dest.mkdir(parents=True, exist_ok=True)
    for skill in load_all(root):
        target = dest / skill.name
        if target.exists() or target.is_symlink():
            if not force:
                skipped.append(skill.name)
                continue
            if target.is_symlink() or target.is_file():
                target.unlink()
            else:
                shutil.rmtree(target)
        shutil.copytree(skill.path.parent, target)
        installed.append(skill.name)
    return installed, skipped
