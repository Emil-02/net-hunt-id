"""Scope parsing and fail-closed asset matching."""

from __future__ import annotations

import ipaddress
import re
from dataclasses import dataclass
from urllib.parse import urlsplit

_HOST_CLEAN = re.compile(r"^[A-Za-z0-9._:-]+$")
_OUT_HEADING = re.compile(r"\b(out|oos|luar|bukan|not|non|exclude[sd]?|excluded|dikecualikan|terlarang)\b")
_IN_HEADING = re.compile(r"\b(in|dalam)[\s-]*scope\b")
_NOTE_HEADING = re.compile(r"\b(catatan|notes?|fokus|focus)\b")
_TOKEN_STRIP = "`'\"<>()[]{},;"


def _host(value: str) -> str:
    v = value.strip()
    if not v:
        return ""
    if "://" in v:
        v = urlsplit(v).hostname or ""
    if not v:
        return ""
    if v.startswith("[") and "]" in v:
        return v[1 : v.index("]")]
    if v.count(":") == 1:
        v = v.split(":", 1)[0]
    return v.strip(".")


def _idna(value: str) -> str:
    value = value.lower()
    if value.isascii():
        return value
    try:
        return value.encode("idna").decode("ascii")
    except UnicodeError:
        return value


def normalize(value: str) -> str:
    """Normalize a host, IP, CIDR, or wildcard into a comparable string."""
    v = _host(value)
    if not v:
        return ""
    if v.startswith("*."):
        base = v[2:]
        if not base or any(c in base for c in "/: *"):
            return ""
        return "*." + _idna(base)
    try:
        return str(ipaddress.ip_address(v))
    except ValueError:
        pass
    try:
        return str(ipaddress.ip_network(v, strict=False))
    except ValueError:
        pass
    v = _idna(v)
    if not _HOST_CLEAN.match(v):
        return ""
    return v


def _as_network(value: str) -> ipaddress.IPv4Network | ipaddress.IPv6Network | None:
    try:
        return ipaddress.ip_network(value, strict=False)
    except ValueError:
        return None


def _wildcard_covers(host: str, wildcard: str) -> bool:
    suffix = wildcard[1:]
    return host.endswith(suffix) and host.count(".") == suffix.count(".")


def matches(asset: str, pattern: str) -> bool:
    """Return True when *asset* is fully covered by *pattern*.

    Supports exact host/IP, CIDR (an asset network must be a subnet of the
    pattern), and one-level ``*.`` wildcards.
    """
    a, p = normalize(asset), normalize(pattern)
    if not a or not p:
        return False
    a_net, p_net = _as_network(a), _as_network(p)
    if a_net is not None and p_net is not None:
        if a_net.version != p_net.version:
            return False
        return a_net.subnet_of(p_net)  # type: ignore[arg-type]
    if p.startswith("*."):
        if a.startswith("*."):
            return a == p
        return _wildcard_covers(a, p)
    return a == p


def overlaps(asset: str, pattern: str) -> bool:
    """Return True when *asset* and *pattern* share any address or host.

    Used for out-of-scope rules: touching a forbidden asset at all is a deny.
    """
    a, p = normalize(asset), normalize(pattern)
    if not a or not p:
        return False
    a_net, p_net = _as_network(a), _as_network(p)
    if a_net is not None and p_net is not None:
        return a_net.version == p_net.version and a_net.overlaps(p_net)  # type: ignore[arg-type]
    if a.startswith("*.") and not p.startswith("*."):
        return _wildcard_covers(p, a)
    return matches(asset, pattern)


@dataclass(frozen=True)
class Scope:
    in_scope: tuple[str, ...] = ()
    out_scope: tuple[str, ...] = ()
    notes: tuple[str, ...] = ()
    invalid: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()

    def verdict(self, asset: str) -> tuple[bool, str]:
        """Fail closed: out-of-scope, unreadable rules, and empty scopes deny."""
        if not normalize(asset):
            return False, "aset tidak valid; tidak bisa dicocokkan"
        if self.invalid:
            return False, f"aturan out-of-scope tidak terbaca: {', '.join(self.invalid)}"
        for pattern in self.out_scope:
            if overlaps(asset, pattern):
                return False, f"ditolak oleh aturan out-of-scope: {pattern}"
        if not self.in_scope:
            return False, "scope kosong; anggap di luar scope"
        for pattern in self.in_scope:
            if matches(asset, pattern):
                return True, f"cocok dengan: {pattern}"
        return False, "tidak cocok dengan aturan in-scope mana pun"


def _section_kind(heading: str) -> str:
    h = heading.lower()
    if _OUT_HEADING.search(h):
        return "out"
    if _IN_HEADING.search(h):
        return "in"
    if _NOTE_HEADING.search(h):
        return "notes"
    return ""


def _first_token(item: str) -> str:
    token = item.split()[0] if item.split() else ""
    return token.strip(_TOKEN_STRIP)


def parse_scope(text: str) -> Scope:
    """Parse a scope.md with `## In scope`, `## Out of scope`, and `## Catatan`.

    Each list item uses its first token as the asset; the rest is a free-form
    description. Out-of-scope items that cannot be normalized land in
    ``invalid`` so :meth:`Scope.verdict` refuses everything until fixed;
    unreadable in-scope items only land in ``warnings``.
    """
    section = ""
    included: list[str] = []
    excluded: list[str] = []
    notes: list[str] = []
    invalid: list[str] = []
    warnings: list[str] = []
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("#"):
            section = _section_kind(re.sub(r"^#+\s*", "", line))
            continue
        if not line.startswith(("- ", "* ", "+ ")):
            continue
        item = line[2:].strip()
        if not item or item.startswith("[") or item.startswith("~~"):
            continue
        if section == "notes":
            notes.append(item)
            continue
        if section not in {"in", "out"}:
            continue
        token = _first_token(item)
        if not normalize(token):
            (warnings if section == "in" else invalid).append(item)
            continue
        (included if section == "in" else excluded).append(token)
    return Scope(tuple(included), tuple(excluded), tuple(notes), tuple(invalid), tuple(warnings))
