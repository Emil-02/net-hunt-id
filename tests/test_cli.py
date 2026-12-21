from pathlib import Path

from nh.cli import main


def test_init_creates_engagement(tmp_path: Path):
    assert main(["init", "lab-router-01", "--base", str(tmp_path / "eng")]) == 0
    root = tmp_path / "eng" / "lab-router-01"
    assert (root / "scope.md").is_file()
    assert (root / "CLAUDE.md").is_file()
    assert (root / "evidence" / ".gitignore").is_file()
    assert "lab-router-01" in (root / "CLAUDE.md").read_text(encoding="utf-8")
    assert (root / "AGENTS.md").read_text(encoding="utf-8") == (root / "CLAUDE.md").read_text(encoding="utf-8")
    assert "nh scope check" in (root / "AGENTS.md").read_text(encoding="utf-8")


def test_init_rejects_path_traversal(tmp_path: Path):
    assert main(["init", "../escaped", "--base", str(tmp_path / "eng")]) == 2
    assert not (tmp_path / "escaped").exists()


def test_scope_check_verdict(tmp_path: Path, capsys):
    scope = tmp_path / "scope.md"
    scope.write_text("## In scope\n- *.example.com\n\n## Out of scope\n- admin.example.com\n", encoding="utf-8")
    assert main(["scope", "check", "api.example.com", str(scope)]) == 0
    assert "IN-SCOPE" in capsys.readouterr().out
    assert main(["scope", "check", "admin.example.com", str(scope)]) == 1
    assert "OUT-OF-SCOPE" in capsys.readouterr().out


def test_report_sanitizes_output(tmp_path: Path):
    finding = tmp_path / "finding.md"
    finding.write_text("Kontak admin@lab.internal, api_key=abcdefghijklmnopqrstu", encoding="utf-8")  # nh-allow-fake
    out = tmp_path / "report.md"
    assert main(["report", str(finding), "--output", str(out)]) == 0
    content = out.read_text(encoding="utf-8")
    assert "[email-redacted]" in content
    assert "[REDACTED]" in content


def test_scope_show_flags_unreadable_out_of_scope(tmp_path: Path, capsys):
    scope = tmp_path / "scope.md"
    scope.write_text("## In scope\n- *.example.com\n\n## Out of scope\n- ???\n", encoding="utf-8")
    assert main(["scope", "show", str(scope)]) == 1
    assert "tidak terbaca" in capsys.readouterr().err
    assert main(["scope", "check", "api.example.com", str(scope)]) == 1


def test_template_scope_parses_cleanly():
    from nh.engagement import template_dir
    from nh.scope import parse_scope

    parsed = parse_scope((template_dir() / "scope.md").read_text(encoding="utf-8"))
    assert parsed.invalid == () and parsed.warnings == ()
    assert parsed.verdict("192.168.88.10")[0]
    assert not parsed.verdict("10.1.2.3")[0]


def test_report_uses_engagement_folder_name(tmp_path: Path):
    assert main(["init", "lab-router-02", "--base", str(tmp_path)]) == 0
    finding = tmp_path / "lab-router-02" / "findings" / "finding-01.md"
    finding.write_text("Isi temuan", encoding="utf-8")
    out = tmp_path / "out.md"
    assert main(["report", str(finding), "--output", str(out)]) == 0
    assert "lab-router-02" in out.read_text(encoding="utf-8")
    assert main(["report", str(finding), "--output", str(out), "--target", "custom"]) == 0
    assert "— custom" in out.read_text(encoding="utf-8")


def test_check_never_prints_secret_values(tmp_path: Path, capsys):
    cases = {
        "notes.md": ("DB_PASSWORD=Kuda-Lumping-2026\n", "Kuda-Lumping-2026"),  # nh-allow-fake
        "deploy.sh": ("curl -u admin:Ombak-Biru-77 https://10.0.0.1/api\n", "Ombak-Biru-77"),  # nh-allow-fake
        "router.cfg": ("snmp-server community Rahasia123 RO\n", "Rahasia123"),  # nh-allow-fake
        "app.yml": ("url: https://ops:Pinisi-Ara-9@api.example.com\n", "Pinisi-Ara-9"),  # nh-allow-fake
    }
    for name, (content, _) in cases.items():
        (tmp_path / name).write_text(content, encoding="utf-8")
    assert main(["check", str(tmp_path)]) == 1
    captured = capsys.readouterr()
    printed = captured.out + captured.err
    for name, (_, secret) in cases.items():
        assert name in printed
        assert secret not in printed
