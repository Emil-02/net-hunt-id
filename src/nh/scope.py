"""Scope parsing and fail-closed asset matching."""

from __future__ import annotations

import ipaddress
import re
from dataclasses import dataclass
from urllib.parse import urlsplit

_HOST_CLEAN = re.compile(r"^[A-Za-z0-9._:-]+$")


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
        if not base or any(c in base for c in "/: "):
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


def matches(asset: str, pattern: str) -> bool:
    """Return True when *asset* is covered by *pattern* (CIDR and *. wildcard)."""
    a, p = normalize(asset), normalize(pattern)
    if not a or not p:
        return False
    if "/" in p:
        try:
            return ipaddress.ip_address(a) in ipaddress.ip_network(p)
        except ValueError:
            return False
    if p.startswith("*."):
        suffix = p[1:]
        return a.endswith(suffix) and a.count(".") == suffix.count(".")
    try:
        return ipaddress.ip_address(a) == ipaddress.ip_address(p)
    except ValueError:
        return a == p


@dataclass(frozen=True)
class Scope:
    in_scope: tuple[str, ...] = ()
    out_scope: tuple[str, ...] = ()
    notes: tuple[str, ...] = ()

    def verdict(self, asset: str) -> tuple[bool, str]:
        """Fail closed: out-of-scope and empty scopes always deny."""
        for pattern in self.out_scope:
            if matches(asset, pattern):
                return False, f"ditolak oleh aturan out-of-scope: {pattern}"
        if not self.in_scope:
            return False, "scope kosong; anggap di luar scope"
        for pattern in self.in_scope:
            if matches(asset, pattern):
                return True, f"cocok dengan: {pattern}"
        return False, "tidak cocok dengan aturan in-scope mana pun"


def parse_scope(text: str) -> Scope:
    """Parse a scope.md with `## In scope`, `## Out of scope`, and `## Catatan`."""
    section = ""
    included: list[str] = []
    excluded: list[str] = []
    notes: list[str] = []
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("##"):
            section = re.sub(r"^#+\s*", "", line).strip().lower()
            continue
        if not line.startswith(("- ", "* ")):
            continue
        item = line[2:].strip()
        if not item or item.startswith("["):
            continue
        if "in scope" in section or "dalam scope" in section:
            included.append(item.split(" —")[0].split(" - ")[0].strip())
        elif "out" in section or "luar scope" in section:
            excluded.append(item.split(" —")[0].split(" - ")[0].strip())
        elif "catatan" in section or "focus" in section or "fokus" in section:
            notes.append(item)
    return Scope(tuple(included), tuple(excluded), tuple(notes))
