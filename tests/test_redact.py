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
