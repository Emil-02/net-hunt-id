# Changelog

## Belum dirilis

- Panduan kontribusi (`CONTRIBUTING.md`), template issue (laporan uji skill, bug, usulan skill), dan template PR.
- Uji skill dengan Codex CLI ([docs/agent-testing.md](docs/agent-testing.md)): enam putaran pada lab CHR menemukan dan memperbaiki tiga celah skill.
- `nh init` kini juga membuat `AGENTS.md` (dibaca Codex CLI dan OpenCode) dengan aturan wajib `nh scope check` sebelum perintah apa pun ke host/IP/URL.
- `scope-discipline`: deskripsi memicu skill untuk setiap permintaan pemindaian; permintaan lisan untuk melewati scope tidak mengubah izin; tidak memberi perintah alternatif untuk aset out-of-scope.
- `hunt-routeros`: tuntaskan seluruh daftar dan urutkan temuan berdasarkan dampak; jangan mengutip CVE dari ingatan; tambah CVE-2026-84411 (layanan web, sebelum 7.24).
- `triage-validation`: pilih temuan berdampak terbesar, simpan kutipan advisory di `evidence/`.
- Lab L2 tanpa root (`examples/lab-l2`): CHR sebagai switch/router dengan tiga klien network namespace untuk menguji VLAN dan DHCP.
- `hunt-vlan-trunk`: default port RouterOS 7.16 (`frame-types=admit-all`), port tagged yang diam-diam jadi trunk, serta perbaikan `frame-types` dan firewall antar-VLAN yang sudah diuji.
- `hunt-dhcp-snooping`: syarat alamat IP untuk `broadcast-dhcp-discover`, lease normal bukan bukti tidak ada server lain, perilaku snooping RouterOS (port untrusted tidak menerima DISCOVER), dan `/ip dhcp-server alert` yang dibuat disabled secara default.
- `hunt-mqtt-iot`: `mqtt-subscribe` menampilkan payload, penolakan ACL Mosquitto bersifat diam, dan contoh konfigurasi perbaikan yang sudah diuji.
- `lab.sh down` kini mematikan semua node; sebelumnya node namespace tertinggal setelah lab berhenti.
- `hunt-snmp`, `hunt-firewall-nat`, `hunt-vpn-ipsec-wireguard` diperbarui dari uji lab CHR; `run-chr.sh` memakai network namespace agar UDP bisa diuji.
- Redaksi community SNMP di output `print`/REST dan password SNMPv3; nilai `<...>` dianggap placeholder.

## 0.2.0 — 2026-12-01

### Ditambahkan

- 15 skill: metodologi (`scope-discipline`, `evidence-hygiene`, `triage-validation`, `report-writing`), jaringan (`hunt-routeros`, `hunt-vlan-trunk`, `hunt-dhcp-snooping`, `hunt-vpn-ipsec-wireguard`, `hunt-firewall-nat`, `hunt-snmp`, `hunt-mqtt-iot`), dan web (`hunt-ssrf`, `hunt-idor`, `hunt-auth-bypass`, `hunt-xss`).
- `nh skills list/lint/install`, katalog `docs/skills.md`, dan installer `scripts/install.sh`.
- Plugin Claude Code (`.claude-plugin/`) dan slash command `engage`, `scope-check`, `preflight`, `triage`, `report`.
- `nh report --target` dan deteksi otomatis nama engagement.
- CI GitHub Actions (ruff, pytest 3.10–3.13, lint skill, preflight, isi wheel).
- Contoh engagement `examples/lab-chr-01` yang diuji end-to-end pada MikroTik CHR 7.16.1 terisolasi, termasuk `run-chr.sh`.

### Diperbaiki

- Scope: keterangan setelah aset (kurung, backtick, en-dash, koma) tidak lagi membuat aturan out-of-scope diabaikan; judul negatif seperti "Not in scope" dibaca sebagai out-of-scope; aturan out-of-scope tak terbaca menolak semua aset; dukungan subnet CIDR dan wildcard yang fail-closed.
- Redaksi: header Authorization, JWT utuh, nilai dengan karakter khusus, secret perangkat (SNMP, enable secret, PSK, WireGuard), kredensial URL, private key, token berformat dikenal, dan nomor telepon berpemisah.
- Preflight: menghormati `.gitignore`, memindai `.rsc` dan file tanpa ekstensi, mendeteksi `*.env` bernama dan berkas kunci/backup, tidak lagi melewatkan folder bersarang bernama `reports/`.
- Redaksi/preflight menangani baris lanjutan `/export` RouterOS (private key WireGuard), community SNMP di bawah header bagian, `Authorization:` di tengah kalimat, `community ... name=` di prosa, dan `curl -u user:pass`.
- Skill `hunt-routeros`, `hunt-snmp`, `hunt-firewall-nat`, `triage-validation`, `evidence-hygiene`, dan `scope-discipline` diperbarui dari hasil lab.

## 0.1.0

- Rilis awal: CLI `nh` (`init`, `scope`, `check`, `report`), templat engagement, README, dan kebijakan keamanan.
