from nh.scope import Scope, matches, normalize, parse_scope


def test_normalize_host_ip_cidr_wildcard_and_idn():
    assert normalize("https://[2001:db8::1]:8080/x") == "2001:db8::1"
    assert normalize("192.168.1.7/24") == "192.168.1.0/24"
    assert normalize("*.Example.com") == "*.example.com"
    assert normalize("tést.example") == "xn--tst-bma.example"
    assert normalize("") == ""


def test_matches_wildcard_cidr_and_exact():
    assert matches("a.example.com", "*.example.com")
    assert not matches("example.com", "*.example.com")
    assert not matches("a.b.example.com", "*.example.com")
    assert matches("192.168.1.5", "192.168.1.0/24")
    assert matches("R1.LAB.INTERNAL", "r1.lab.internal")
    assert not matches("evil.com", "*.example.com")


def test_scope_is_fail_closed():
    scope = Scope(in_scope=("*.example.com",), out_scope=("admin.example.com",))
    assert scope.verdict("api.example.com")[0]
    assert not scope.verdict("admin.example.com")[0]
    assert not Scope().verdict("example.com")[0]
    assert not scope.verdict("unknown.net")[0]


def test_parse_scope_reads_sections():
    text = """# Scope

## In scope
- router.lab.internal — lab milik sendiri
- 192.168.88.0/24

## Out of scope
- admin.example.com

## Catatan / fokus
- hanya konfigurasi
"""
    parsed = parse_scope(text)
    assert parsed.in_scope == ("router.lab.internal", "192.168.88.0/24")
    assert parsed.out_scope == ("admin.example.com",)
    assert parsed.notes == ("hanya konfigurasi",)
