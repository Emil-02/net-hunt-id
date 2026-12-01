from nh.redact import redact


def test_redact_secret_cookie_email_and_phone():
    text = (
        "api_key=abcdefghijklmnopqrstu\n"  # nh-allow-fake
        "Cookie: session=supersecretvalue\n"
        "Kontak: admin@lab.internal atau 081234567890\n"
    )
    result = redact(text)
    assert "api_key=[REDACTED]" in result
    assert "abcdefghijklmnopqrstu" not in result
    assert "Cookie: [REDACTED]" in result
    assert "admin@lab.internal" not in result
    assert "081234567890" not in result


def test_redact_keeps_normal_text():
    assert redact("Router R1 memiliki VLAN 10 dan NAT.") == "Router R1 memiliki VLAN 10 dan NAT."


def test_redact_authorization_header_and_jwt():
    text = (
        "Authorization: Bearer abcdefghijklmnopqrstuvwxyz\n"  # nh-allow-fake
        "token=eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxIn0.c2lnbmF0dXJl\n"  # nh-allow-fake
    )
    result = redact(text)
    assert "Authorization: [REDACTED]" in result
    assert "abcdefghijklmnopqrstuvwxyz" not in result
    assert "eyJzdWIiOiIxIn0" not in result


def test_redact_values_with_special_characters():
    result = redact("/user add name=admin password=S3cr3t!Pass#2024")  # nh-allow-fake
    assert "S3cr3t" not in result
    assert "password=[REDACTED]" in result
    assert 'secret="quoted value 123"' not in redact('ipsec-secret="quoted value 123"')  # nh-allow-fake


def test_redact_network_device_secrets():
    text = (
        "/snmp community set [ find default=yes ] name=K0mun1tasRahasia\n"  # nh-allow-fake
        "snmp-server community Rahasia123 RO\n"  # nh-allow-fake
        "enable secret 5 $1$abcd$EfGhIjKlMnOpQrStUv\n"  # nh-allow-fake
        "/interface wireless security-profiles set wpa2-pre-shared-key=WifiLab2024\n"  # nh-allow-fake
        "PrivateKey = yAnz5TF+lXXJte14tji3zlMNq+hd2rYUIgJBgB3fBmk=\n"  # nh-allow-fake
    )
    result = redact(text)
    for secret in ("K0mun1tasRahasia", "Rahasia123", "EfGhIjKlMnOpQrStUv", "WifiLab2024", "yAnz5TF"):
        assert secret not in result, secret


def test_redact_known_tokens_url_credentials_and_private_key():
    text = (
        "ghp_abcdefghijklmnopqrstuvwxyz0123456789\n"  # nh-allow-fake
        "AKIAABCDEFGHIJKLMNOP\n"  # nh-allow-fake
        "mqtt://iot:supersecret@broker.lab.internal:1883\n"  # nh-allow-fake
        "-----BEGIN OPENSSH PRIVATE KEY-----\nAAAAB3Nza\n-----END OPENSSH PRIVATE KEY-----\n"  # nh-allow-fake
    )
    result = redact(text)
    assert "ghp_" not in result
    assert "AKIAABCDEFGHIJKLMNOP" not in result  # nh-allow-fake
    assert "supersecret" not in result
    assert "mqtt://[REDACTED]@broker.lab.internal" in result
    assert "AAAAB3Nza" not in result


def test_redact_indonesian_phone_formats():
    for phone in ("+62 812-3456-7890", "0812 3456 7890", "62812345678", "0812-3456-789."):
        assert "[phone-redacted]" in redact(f"Hubungi {phone}"), phone


def test_redact_keeps_ips_versions_and_placeholders():
    text = "Gateway 10.8.1.1, RouterOS 7.16.1, VLAN 0812, password=changeme, token=[REDACTED]"
    assert redact(text) == text


def test_redact_is_idempotent():
    once = redact("api_key=abcdefghijklmnopqrstu admin@lab.internal")  # nh-allow-fake
    assert redact(once) == once


ROUTEROS_EXPORT = (
    "# 2026-12-01 05:50:31 by RouterOS 7.16.1\n"
    "/interface wireguard\n"
    "add listen-port=13231 mtu=1420 name=wg-lab private-key=\\\n"
    '    "MO5koYbxHrA64gqHJwdP3u0fA9pZwBStaLxxYhGu+0o="\n'  # nh-allow-fake
    "/ppp secret\n"
    "add name=vpnuser password=PppS3cret!2026 service=l2tp\n"  # nh-allow-fake
    "/snmp community\n"
    "add addresses=::/0 name=K0munitasLab write-access=yes\n"  # nh-allow-fake
)


def test_redact_real_routeros_export_with_continuations():
    result = redact(ROUTEROS_EXPORT)
    for secret in ("MO5koYbx", "PppS3cret", "K0munitasLab"):  # nh-allow-fake
        assert secret not in result, secret
    assert "name=wg-lab private-key=[REDACTED]" in result
    assert "write-access=yes" in result


def test_logical_lines_joins_routeros_continuations():
    from nh.redact import logical_lines

    lines = logical_lines("a=\\\n    b\nc\nd=\\\n")
    assert lines == [(1, "a=b"), (3, "c"), (4, "d=")]


def test_redact_inline_authorization_and_prose_community():
    text = (
        "Header uji: Authorization: Basic YWRtaW46 lalu community SNMP name=K0munitasLab tetap tampil."  # nh-allow-fake
    )
    result = redact(text)
    assert "YWRtaW46" not in result
    assert "K0munitasLab" not in result  # nh-allow-fake
    assert "Authorization: Basic [REDACTED]" in result
    assert redact("Authorization: Bearer [REDACTED]") == "Authorization: [REDACTED]"


def test_redact_cli_user_credentials_and_trailing_period():
    result = redact("curl -u admin:S3cretLab http://127.0.0.1 dan community name=K0munitasLab.")  # nh-allow-fake
    assert "S3cretLab" not in result and "-u admin:[REDACTED]" in result
    assert result.endswith("name=[REDACTED].")
    assert redact("curl -u admin: http://x") == "curl -u admin: http://x"


def test_redact_community_records_from_print_and_rest():
    printed = (
        ' 0 *  name="public" addresses=::/0 security=none read-access=yes\n'  # nh-allow-fake
        "      write-access=no\n"
        ' 1    name="RwLab2026" addresses=::/0 security=none read-access=yes write-access=yes\n'  # nh-allow-fake
    )
    rest = '[{"addresses":"::/0","name":"RwLab2026","read-access":"true","write-access":"true"}]'  # nh-allow-fake
    for text in (printed, rest):
        result = redact(text)
        assert "RwLab2026" not in result  # nh-allow-fake
        assert "public" not in result
    assert redact('[{"name":"ether1","running":"true"}]') == '[{"name":"ether1","running":"true"}]'


def test_redact_snmpv3_passwords_from_print_detail():
    text = (
        ' 0    name="v3user" addresses=::/0 security=private read-access=yes\n'  # nh-allow-fake
        '      authentication-password="AuthLab2026" encryption-password="PrivLab2026"\n'  # nh-allow-fake
    )
    result = redact(text)
    assert "AuthLab2026" not in result and "PrivLab2026" not in result  # nh-allow-fake


def test_angle_bracket_values_are_placeholders():
    from nh.redact import find_secrets

    doc = "/snmp community add name=<user-v3> authentication-password=<auth> encryption-password=<priv>"
    assert find_secrets(doc) == []
    assert redact(doc) == doc
    assert find_secrets("/snmp community add name=RealComm2026")  # nh-allow-fake
