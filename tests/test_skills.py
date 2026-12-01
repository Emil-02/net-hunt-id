from pathlib import Path

from nh.cli import main
from nh.skills import install, lint, load_all, parse_frontmatter, skills_root

GOOD = """---
name: demo-skill
description: Contoh skill untuk test.
license: MIT
metadata:
  author: Tester
  category: network
  version: "0.1"
---

# Demo

## Pemeriksaan

1. Cek.

## Bukti minimal

- Output.

## Gate validasi

- [ ] Valid.

## English summary

Demo.
"""


def _write(root: Path, category: str, name: str, text: str) -> Path:
    folder = root / category / name
    folder.mkdir(parents=True)
    (folder / "SKILL.md").write_text(text, encoding="utf-8")
    return folder


def test_repository_skills_are_valid():
    assert lint() == []
    names = {skill.name for skill in load_all()}
    assert {"scope-discipline", "hunt-routeros", "hunt-ssrf"} <= names
    assert {skill.category for skill in load_all()} == {"methodology", "network", "web"}


def test_parse_frontmatter_reads_metadata():
    top, meta = parse_frontmatter(GOOD)
    assert top["name"] == "demo-skill"
    assert meta == {"author": "Tester", "category": "network", "version": "0.1"}
    assert parse_frontmatter("# tanpa frontmatter") is None


def test_lint_reports_common_mistakes(tmp_path: Path):
    _write(tmp_path, "network", "demo-skill", GOOD)
    _write(tmp_path, "network", "wrong-folder", GOOD)
    _write(tmp_path, "web", "Bad_Name", GOOD.replace("demo-skill", "Bad_Name").replace("## Gate validasi", "## Gate"))
    _write(tmp_path, "web", "extra-key", GOOD.replace("demo-skill", "extra-key").replace("license: MIT", "level: web"))
    problems = "\n".join(lint(tmp_path))
    assert "harus sama dengan nama folder 'wrong-folder'" in problems
    assert "duplikat" in problems
    assert "Bad_Name" in problems and "Gate validasi" in problems
    assert "kunci frontmatter 'level'" in problems
    assert "metadata.category 'network'" in problems


def test_install_copies_flat_and_respects_force(tmp_path: Path):
    src = tmp_path / "skills"
    _write(src, "network", "demo-skill", GOOD)
    dest = tmp_path / "dest"
    assert install(dest, root=src) == (["demo-skill"], [])
    assert (dest / "demo-skill" / "SKILL.md").is_file()
    assert install(dest, root=src) == ([], ["demo-skill"])
    assert install(dest, root=src, force=True) == (["demo-skill"], [])


def test_cli_skills_list_lint_and_install(tmp_path: Path, capsys):
    assert main(["skills", "lint"]) == 0
    assert main(["skills", "list", "--category", "web"]) == 0
    out = capsys.readouterr().out
    assert "hunt-xss" in out and "hunt-routeros" not in out
    assert main(["skills", "install", "--dest", str(tmp_path / "agent")]) == 0
    assert (tmp_path / "agent" / "hunt-routeros" / "SKILL.md").is_file()
    assert len(list((tmp_path / "agent").iterdir())) == len(load_all())


def test_skills_root_points_to_repository_during_development():
    assert (skills_root() / "methodology" / "scope-discipline" / "SKILL.md").is_file()
