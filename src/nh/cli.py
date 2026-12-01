"""Antarmuka baris perintah `nh`."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .check import scan
from .engagement import init_engagement, render_report
from .scope import parse_scope


def _scope_file(path: str | None) -> Path:
    return Path(path) if path else Path("scope.md")


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="nh", description="Audit jaringan berizin: scope, engagement, bukti, laporan.")
    parser.add_argument("--version", action="version", version=f"nh {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    init = sub.add_parser("init", help="buat folder engagement baru")
    init.add_argument("target", help="nama target, mis. lab-router-01")
    init.add_argument("--base", default="engagements", help="folder induk (default: engagements)")

    scope = sub.add_parser("scope", help="kelola scope")
    scope_sub = scope.add_subparsers(dest="scope_command", required=True)
    check = scope_sub.add_parser("check", help="cek apakah aset in-scope")
    check.add_argument("asset")
    check.add_argument("file", nargs="?", default=None)
    show = scope_sub.add_parser("show", help="tampilkan aturan scope yang terbaca")
    show.add_argument("file", nargs="?", default=None)

    check_cmd = sub.add_parser("check", help="pindai secret/file sensitif sebelum push")
    check_cmd.add_argument("path", nargs="?", default=".")

    report = sub.add_parser("report", help="buat draf laporan yang sudah diredaksi")
    report.add_argument("file", help="berkas temuan markdown")
    report.add_argument("--lang", choices=("id", "en"), default="id")
    report.add_argument("--output", default=None, help="tulis ke berkas, default stdout")

    return parser


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)

    if args.command == "init":
        try:
            root = init_engagement(Path(args.base), args.target)
        except ValueError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        print(f"Engagement siap: {root}")
        print("Isi scope.md lebih dulu, lalu jalankan `nh scope check <aset>`.")
        return 0

    if args.command == "scope":
        path = _scope_file(args.file)
        if not path.is_file():
            print(f"error: {path} tidak ditemukan", file=sys.stderr)
            return 2
        parsed = parse_scope(path.read_text(encoding="utf-8"))
        if args.scope_command == "show":
            print(f"In scope  : {len(parsed.in_scope)} aturan")
            for item in parsed.in_scope:
                print(f"  + {item}")
            print(f"Out scope : {len(parsed.out_scope)} aturan")
            for item in parsed.out_scope:
                print(f"  - {item}")
            for item in parsed.invalid:
                print(f"  ! out-of-scope tidak terbaca (semua aset ditolak): {item}", file=sys.stderr)
            for item in parsed.warnings:
                print(f"  ? in-scope tidak terbaca (diabaikan): {item}", file=sys.stderr)
            return 1 if parsed.invalid else 0
        allowed, reason = parsed.verdict(args.asset)
        print(f"{'IN-SCOPE' if allowed else 'OUT-OF-SCOPE'}: {args.asset} — {reason}")
        return 0 if allowed else 1

    if args.command == "check":
        issues = scan(Path(args.path))
        if not issues:
            print("Bersih: tidak ada secret/file sensitif yang terdeteksi.")
            return 0
        print(f"Ditemukan {len(issues)} hal yang perlu diperiksa:", file=sys.stderr)
        for issue in issues:
            print(f"  ! {issue}", file=sys.stderr)
        return 1

    if args.command == "report":
        source = Path(args.file)
        if not source.is_file():
            print(f"error: {source} tidak ditemukan", file=sys.stderr)
            return 2
        target = Path.cwd().name
        rendered = render_report(source.read_text(encoding="utf-8"), lang=args.lang, target=target)
        if args.output:
            Path(args.output).write_text(rendered, encoding="utf-8")
            print(f"Draf laporan: {args.output}")
        else:
            print(rendered)
        return 0

    return 2
