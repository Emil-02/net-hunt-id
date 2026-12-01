"""Redaksi data pribadi dan kredensial sebelum laporan dibagikan.

Pola di sini juga dipakai `nh check` untuk mendeteksi secret sebelum commit.
Redaksi bersifat best-effort: laporan tetap wajib dibaca ulang manual.
"""

from __future__ import annotations

import re

REDACTED = "[REDACTED]"

_PRIVATE_KEY = re.compile(
    r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----.*?(?:-----END (?:[A-Z0-9]+ )*PRIVATE KEY-----|\Z)",
    re.DOTALL,
)
# RouterOS `/export` memecah baris panjang dengan "\\" lalu baris lanjutan berindentasi 4 spasi.
_ROUTEROS_CONTINUATION = re.compile(r"\\\r?\n {4}")
_PRIVATE_KEY_BLOCK = re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----\s*\n\s*[A-Za-z0-9+/=]{8,}")
_CODE_EXPR = re.compile(r"^[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*(?:[(\[].*|\.[A-Za-z_]\w*)$")
_JWT = re.compile(r"\beyJ[A-Za-z0-9_-]{5,}\.[A-Za-z0-9_-]{5,}\.[A-Za-z0-9_-]*")
_KNOWN_TOKENS = re.compile(
    r"\b(?:"
    r"gh[pousr]_[A-Za-z0-9]{30,}"
    r"|github_pat_[A-Za-z0-9_]{30,}"
    r"|(?:AKIA|ASIA)[0-9A-Z]{16}"
    r"|xox[abposr]-[A-Za-z0-9-]{10,}"
    r"|AIza[0-9A-Za-z_-]{35}"
    r"|(?:sk|rk)_live_[0-9A-Za-z]{16,}"
    r"|glpat-[0-9A-Za-z_-]{20,}"
    r")"
)
_AUTH_HEADER = re.compile(r"(?im)^(?P<prefix>[ \t>]*(?:proxy-)?authorization\s*:\s*)(?P<value>\S.*)$")
_AUTH_INLINE = re.compile(
    r"(?i)(?P<prefix>\b(?:proxy-)?authorization\s*:\s*(?:(?:basic|bearer|digest|token|ntlm|negotiate)\s+)?)"
    r"(?P<value>[^\s,;\"'`]+)"
)
_COOKIE = re.compile(r"(?im)^(?P<prefix>[ \t>]*(?:set-)?cookie\s*:\s*)(?P<value>\S.*)$")
_URL_CREDS = re.compile(r"(?P<scheme>\b[a-z][a-z0-9+.-]*://)(?P<creds>[^\s/@:]+:[^\s/@]+)@", re.I)
_KEY_VALUE = re.compile(
    r"(?i)(?P<key>(?<![\w-])[\w-]*?(?:"
    r"api[_-]?key|token|secret|passw(?:or)?d|pwd|psk|pre[_-]?shared[_-]?key|private[_-]?key"
    r"|auth[_-]?key|community|credential|session[_-]?id"
    r"))(?P<sep>[\"']?\s*[:=]\s*)(?P<value>\"[^\"\n]*\"|'[^'\n]*'|[^\s,;&\"'<>]+)"
)
_CISCO_SECRET = re.compile(r"(?im)(?P<prefix>\b(?:enable\s+)?(?:secret|password)\s+[0-9]\s+)(?P<value>\S+)")
_SNMP_COMMUNITY = re.compile(
    r"(?im)(?P<prefix>\bsnmp-server\s+community\s+)(?P<value>\S+)"
    r"|(?P<prefix2>/snmp\s+community\s+(?:add|set)\b[^\n]*?\bname=)(?P<value2>\"[^\"]*\"|\S+)"
    r"|(?P<prefix3>\bcommunity\b[^\n]*?\bname=)(?P<value3>\"[^\"]*\"|[^\s,;`]*[^\s,;`.])"
)
# Record community SNMP di luar /export: baris `print` RouterOS atau objek JSON REST
# yang memuat read-access/write-access. Nilai `name` di record itu adalah community-nya.
_COMMUNITY_RECORD = re.compile(
    r"\{[^{}]*\"(?:read|write)-access\"[^{}]*\}|^[^\n]*\b(?:read|write)-access=[^\n]*$", re.M
)
_RECORD_NAME = re.compile(r"(?P<prefix>\"name\"\s*:\s*\"|\bname=\"?)(?P<value>[^\"\s,}]+)")
_CLI_USER = re.compile(r"(?P<prefix>(?<!\S)(?:-u|--user)[ =]['\"]?[^\s:'\"]+:)(?P<value>[^\s'\"`]+)")
_EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b")
_PHONE = re.compile(r"(?<![\w.+])(?:\+62|\b62|\b0)[ .-]?8[0-9][0-9 .-]{6,15}[0-9](?!\d)")

_PLACEHOLDERS = {
    "",
    "changeme",
    "placeholder",
    "yourtokenhere",
    "your_token_here",
    "contoh",
    "example",
    "redacted",
    "none",
    "null",
    "true",
    "false",
    "xxxxxxxxxxxxxxxx",
    "pass",
    "password",
    "secret",
    "token",
    "user",
    "username",
    "community",
}


def _is_literal_placeholder(value: str) -> bool:
    """Placeholder dokumentasi saja (<...> atau kata umum); `$...` tetap dianggap nilai (hash Cisco)."""
    raw = value.strip("\"'")
    if len(raw) > 2 and raw[0] == "<" and raw[-1] == ">":
        return True
    return raw.lower() in _PLACEHOLDERS or raw.lower().endswith("-redacted") or raw == REDACTED


def is_placeholder(value: str) -> bool:
    """True for values that are obviously not real secrets."""
    raw = value.strip("\"'")
    if len(raw) > 2 and raw[0] == "<" and raw[-1] == ">":
        return True  # konvensi dokumentasi, mis. <password-kuat>
    v = value.strip("\"'[]<>{}()").lower()
    if v in _PLACEHOLDERS or v.endswith("-redacted"):
        return True
    if v.startswith(("$", "%(", "{{", "env(", "os.environ", "process.env")):
        return True
    return len(set(v)) == 1 and v[0] in "*x.-_"


def join_continuations(text: str) -> str:
    """Gabungkan baris lanjutan RouterOS agar nilai yang terpotong ikut terdeteksi."""
    return _ROUTEROS_CONTINUATION.sub("", text)


def logical_lines(text: str) -> list[tuple[int, str]]:
    """Pasangan (nomor baris fisik awal, baris logis) dengan baris lanjutan RouterOS digabung."""
    lines: list[tuple[int, str]] = []
    pending: tuple[int, str] | None = None
    for number, raw in enumerate(text.splitlines(), 1):
        if pending is not None:
            start, prefix = pending
            if raw.startswith("    "):
                raw = prefix + raw[4:]
                number = start
            else:
                lines.append(pending)
            pending = None
        if raw.endswith("\\"):
            pending = (number, raw[:-1])
            continue
        lines.append((number, raw))
    if pending is not None:
        lines.append(pending)
    return lines


def has_private_key(text: str) -> bool:
    return bool(_PRIVATE_KEY_BLOCK.search(text))


def _phone_ok(candidate: str) -> bool:
    digits = re.sub(r"\D", "", candidate)
    if digits.startswith("62"):
        digits = digits[2:]
    elif digits.startswith("0"):
        digits = digits[1:]
    return digits.startswith("8") and 9 <= len(digits) <= 13


def find_secrets(text: str, min_length: int = 8) -> list[str]:
    """Return short labels for secret-looking material in *text*.

    Used by `nh check`; stricter than :func:`redact` to keep false positives low.
    """
    found: list[str] = []
    if _PRIVATE_KEY_BLOCK.search(text):
        found.append("private key")
    if _KNOWN_TOKENS.search(text):
        found.append("token berformat dikenal")
    if _JWT.search(text):
        found.append("JWT")
    for match in (*_AUTH_HEADER.finditer(text), *_AUTH_INLINE.finditer(text)):
        if not is_placeholder(match.group("value").split()[-1]):
            found.append("header Authorization")
            break
    for match in _URL_CREDS.finditer(text):
        if not is_placeholder(match.group("creds").split(":", 1)[1]):
            found.append("kredensial di URL")
            break
    for match in _KEY_VALUE.finditer(text):
        raw = match.group("value")
        value = raw.strip("\"'")
        if raw == value and _CODE_EXPR.match(value):
            continue
        if len(value) >= min_length and not is_placeholder(value):
            found.append(f"assignment {match.group('key')}")
            break
    for match in _CLI_USER.finditer(text):
        if len(match.group("value")) >= 4 and not is_placeholder(match.group("value")):
            found.append("kredensial di argumen -u/--user")
            break
    device_secrets = (
        m.group("value") or m.group("value2") or m.group("value3") or "" for m in _SNMP_COMMUNITY.finditer(text)
    )
    if any(not _is_literal_placeholder(m.group("value")) for m in _CISCO_SECRET.finditer(text)) or any(
        not _is_literal_placeholder(v) for v in device_secrets
    ):
        found.append("secret konfigurasi perangkat")
    elif any(
        not is_placeholder(m.group("value"))
        for record in _COMMUNITY_RECORD.finditer(text)
        for m in _RECORD_NAME.finditer(record.group(0))
    ):
        found.append("community SNMP")
    return found


def redact(text: str) -> str:
    """Mask credentials and personal data. Best-effort, not a guarantee."""

    def key_value(match: re.Match[str]) -> str:
        if is_placeholder(match.group("value")):
            return match.group(0)
        return f"{match.group('key')}{match.group('sep')}{REDACTED}"

    def prefixed(match: re.Match[str]) -> str:
        return f"{match.group('prefix')}{REDACTED}"

    def snmp(match: re.Match[str]) -> str:
        prefix = match.group("prefix") or match.group("prefix2") or match.group("prefix3")
        value = match.group("value") or match.group("value2") or match.group("value3") or ""
        return match.group(0) if _is_literal_placeholder(value) else f"{prefix}{REDACTED}"

    def phone(match: re.Match[str]) -> str:
        return "[phone-redacted]" if _phone_ok(match.group(0)) else match.group(0)

    text = join_continuations(text)
    text = _PRIVATE_KEY.sub("[private-key-redacted]", text)
    text = _AUTH_HEADER.sub(prefixed, text)
    text = _AUTH_INLINE.sub(lambda m: m.group(0) if is_placeholder(m.group("value")) else prefixed(m), text)
    text = _COOKIE.sub(prefixed, text)
    text = _JWT.sub("[jwt-redacted]", text)
    text = _KNOWN_TOKENS.sub("[token-redacted]", text)
    text = _URL_CREDS.sub(lambda m: f"{m.group('scheme')}{REDACTED}@", text)
    text = _CLI_USER.sub(prefixed, text)
    text = _CISCO_SECRET.sub(lambda m: m.group(0) if _is_literal_placeholder(m.group("value")) else prefixed(m), text)
    text = _SNMP_COMMUNITY.sub(snmp, text)
    text = _COMMUNITY_RECORD.sub(
        lambda r: _RECORD_NAME.sub(lambda m: f"{m.group('prefix')}{REDACTED}", r.group(0)), text
    )
    text = _KEY_VALUE.sub(key_value, text)
    text = _EMAIL.sub("[email-redacted]", text)
    text = _PHONE.sub(phone, text)
    return text
