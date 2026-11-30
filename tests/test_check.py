from pathlib import Path

from nh.check import scan


def test_clean_directory(tmp_path: Path):
    (tmp_path / "README.md").write_text("Proyek bersih.", encoding="utf-8")
    assert scan(tmp_path) == []


def test_detects_env_file_and_secret_text(tmp_path: Path):
    (tmp_path / ".env").write_text("KEY=abc", encoding="utf-8")
    (tmp_path / "notes.md").write_text("token=abcdefghijklmnopqrstu\n", encoding="utf-8")  # nh-allow-fake
    issues = scan(tmp_path)
    assert any(".env" in item for item in issues)
    assert any("notes.md" in item for item in issues)


def test_ignores_evidence_and_placeholders(tmp_path: Path):
    evidence = tmp_path / "evidence"
    evidence.mkdir()
    (evidence / "cookie.txt").write_text("token=abcdefghijklmnopqrstu", encoding="utf-8")  # nh-allow-fake
    (tmp_path / "example.env").write_text("TOKEN=changeme", encoding="utf-8")
    assert scan(tmp_path) == []
