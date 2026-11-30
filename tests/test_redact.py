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
