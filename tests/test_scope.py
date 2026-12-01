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


def test_out_of_scope_with_description_still_denies():
    for line in (
        "- admin.example.com (produksi)",
        "- `admin.example.com`",
        "- admin.example.com – produksi",
        "- admin.example.com, jangan disentuh",
    ):
        parsed = parse_scope(f"## In scope\n- *.example.com\n\n## Out of scope\n{line}\n")
        assert parsed.out_scope == ("admin.example.com",), line
        assert not parsed.verdict("admin.example.com")[0], line
        assert parsed.verdict("api.example.com")[0], line


def test_negative_headings_are_out_of_scope():
    for heading in ("Not in scope", "Di luar scope", "Out-of-scope", "Excluded", "Bukan scope"):
        parsed = parse_scope(f"## In scope\n- 10.0.0.0/8\n\n## {heading}\n- 10.1.1.1\n")
        assert parsed.out_scope == ("10.1.1.1",), heading
        assert not parsed.verdict("10.1.1.1")[0], heading


def test_unreadable_out_of_scope_rule_denies_everything():
    parsed = parse_scope("## In scope\n- *.example.com\n\n## Out of scope\n- ???\n")
    assert parsed.invalid == ("???",)
    allowed, reason = parsed.verdict("api.example.com")
    assert not allowed
    assert "tidak terbaca" in reason


def test_unreadable_in_scope_rule_is_only_a_warning():
    parsed = parse_scope("## In scope\n- ???\n- r1.lab.internal\n")
    assert parsed.warnings == ("???",)
    assert parsed.verdict("r1.lab.internal")[0]


def test_cidr_asset_must_be_subnet_of_in_scope():
    scope = Scope(in_scope=("192.168.88.0/24",))
    assert scope.verdict("192.168.88.0/24")[0]
    assert scope.verdict("192.168.88.128/25")[0]
    assert not scope.verdict("192.168.0.0/16")[0]
    assert not scope.verdict("2001:db8::/64")[0]


def test_cidr_asset_overlapping_out_of_scope_is_denied():
    scope = Scope(in_scope=("192.168.0.0/16",), out_scope=("192.168.1.0/24",))
    assert scope.verdict("192.168.2.0/24")[0]
    assert not scope.verdict("192.168.0.0/16")[0]
    assert not scope.verdict("192.168.1.10")[0]


def test_wildcard_asset_covering_out_of_scope_host_is_denied():
    scope = Scope(in_scope=("*.example.com",), out_scope=("admin.example.com",))
    assert not scope.verdict("*.example.com")[0]


def test_invalid_asset_is_denied():
    scope = Scope(in_scope=("*.example.com",))
    assert not scope.verdict("")[0]
    assert not scope.verdict("bad host!")[0]


def test_wildcard_pattern_does_not_cover_apex_or_deeper_wildcard():
    assert not matches("*.a.example.com", "*.example.com")
    assert matches("*.example.com", "*.example.com")
