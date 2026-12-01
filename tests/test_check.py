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


def test_detects_routeros_export_and_extensionless_files(tmp_path: Path):
    export = "/user add name=ops password=Sup3rS3cr3t!\n"  # nh-allow-fake
    (tmp_path / "router-export.rsc").write_text(export, encoding="utf-8")
    (tmp_path / "config").write_text("snmp-server community Rahasia123 RO\n", encoding="utf-8")  # nh-allow-fake
    issues = scan(tmp_path)
    assert any(item.startswith("router-export.rsc:1") for item in issues)
    assert any(item.startswith("config:1") for item in issues)


def test_detects_named_env_files_and_key_material(tmp_path: Path):
    (tmp_path / "prod.env").write_text("X=1", encoding="utf-8")
    (tmp_path / ".env.local").write_text("X=1", encoding="utf-8")
    (tmp_path / "router.backup").write_bytes(b"\x00\x01")
    key = "-----BEGIN RSA PRIVATE KEY-----\nMIIEowIBAAKCAQEAx\n"  # nh-allow-fake
    (tmp_path / "notes.txt").write_text(key, encoding="utf-8")
    issues = " ".join(scan(tmp_path))
    for name in ("prod.env", ".env.local", "router.backup", "notes.txt"):
        assert name in issues, name


def test_nested_reports_folder_is_still_scanned(tmp_path: Path):
    nested = tmp_path / "src" / "reports"
    nested.mkdir(parents=True)
    (nested / "x.py").write_text('TOKEN = "abcdefghijklmnopqrstu"\n', encoding="utf-8")  # nh-allow-fake
    assert any("x.py" in item for item in scan(tmp_path))


def test_respects_gitignore_in_git_repo(tmp_path: Path):
    import subprocess

    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    (tmp_path / ".gitignore").write_text("secret-notes.md\n", encoding="utf-8")
    (tmp_path / "secret-notes.md").write_text("password=abcdefghijklmnop\n", encoding="utf-8")  # nh-allow-fake
    (tmp_path / "public.md").write_text("password=abcdefghijklmnop\n", encoding="utf-8")  # nh-allow-fake
    issues = scan(tmp_path)
    assert any("public.md" in item for item in issues)
    assert not any("secret-notes.md" in item for item in issues)


def test_ignores_env_references_and_short_values(tmp_path: Path):
    (tmp_path / "app.py").write_text(
        'password = os.environ["DB_PASSWORD"]\ntoken: ${GITHUB_TOKEN}\npwd=1234\n', encoding="utf-8"
    )
    assert scan(tmp_path) == []


def test_detects_secrets_in_routeros_export_sections(tmp_path: Path):
    from test_redact import ROUTEROS_EXPORT

    (tmp_path / "router.rsc").write_text(ROUTEROS_EXPORT, encoding="utf-8")
    issues = scan(tmp_path)
    assert any(item.startswith("router.rsc:3:") for item in issues), issues
    assert any(item.startswith("router.rsc:6:") for item in issues), issues
    assert any(item.startswith("router.rsc:8:") for item in issues), issues
