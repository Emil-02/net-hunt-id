# net-hunt-id

> Skill + alur kerja berburu bug untuk **jaringan** dan permukaan web dasar, ditulis ulang dari nol dalam Bahasa Indonesia.

`net-hunt-id` membungkus pengetahuan operasional audit jaringan (RouterOS/MikroTik, VLAN, DHCP snooping, VPN, firewall/NAT, SNMP, MQTT/IoT) dan kelas kerentanan web dasar (SSRF, IDOR, auth bypass, XSS) menjadi `SKILL.md` yang bisa dimuat otomatis oleh **Claude Code**, **OpenCode**, dan **Codex CLI**. Ditambah CLI `nh` untuk membuat folder engagement, mengelola scope, dan merapikan laporan.

**Status:** v0.1 — sedang dibangun bertahap.

## Kenapa ini ada

Kebanyakan bundle bug-hunting berfokus pada web app. Portofolio dan laboratorium saya berbasis jaringan (GNS3, MikroTik CHR, Zeek, flow-based IDS), jadi saya butuh seperangkat skill yang berangkat dari topologi, NAT, dan konfigurasi perangkat — bukan dari daftar payload OWASP.

Proyek ini **terinspirasi** oleh [Claude-BugHunter](https://github.com/elementalsouls/Claude-BugHunter), tetapi seluruh teks skill, kode, dan templat di sini ditulis ulang. Tidak ada konten yang disalin dari proyek tersebut.

## Fokus

- **Jaringan dulu:** RouterOS, VLAN/trunk, DHCP snooping & rogue server, VPN, firewall/NAT, SNMP, MQTT/IoT.
- **Web dasar:** SSRF, IDOR, auth bypass, XSS — cukup untuk memvalidasi temuan pada aplikasi yang menyentuh jaringan.
- **Disiplin:** scope tertulis, bukti minimal, gate validasi, dan laporan yang bisa diaudit.
- **Bahasa:** Bahasa Indonesia, dengan ringkasan Inggris di setiap skill.

## Posisi dalam ekosistem saya

| Proyek | Hubungan |
| --- | --- |
| [`flowguard`](https://github.com/Emil-02/flowguard) | Sensor flow; hasil audit jaringan bisa jadi baseline alert |
| [`netsec-lab`](https://github.com/Emil-02/netsec-lab) | Visualisasi topologi untuk menjelaskan temuan |
| [`iot-flow-ids-lab`](https://github.com/Emil-02/iot-flow-ids-lab) | Testbed GNS3 + tangkapan trafik untuk verifikasi |
| `jaga`, `leakboy`, `sensor` | Preflight secret/PII sebelum apa pun di-commit |

## Izin & etika

Gunakan **hanya** pada aset yang kamu miliki atau punya izin tertulis. Tidak untuk target orang lain, tidak untuk eksploitasi tanpa izin, tidak untuk menyimpan kredensial korban. Baca [`SECURITY.md`](SECURITY.md).

## Lisensi

MIT untuk kode dan dokumen di repo ini. Lihat [`LICENSE`](LICENSE).

## English summary

A from-scratch, Indonesian-language skill bundle and CLI for authorized network-first bug hunting: RouterOS, VLAN, DHCP snooping, VPN, NAT, SNMP, IoT, plus basic web classes. Runs as plain `SKILL.md` files in Claude Code, OpenCode, and Codex CLI. Inspired by Claude-BugHunter; no content copied.
