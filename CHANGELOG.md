# Changelog

## Belum dirilis

### Ditambahkan

- Contoh engagement `examples/lab-chr-01` yang diuji end-to-end pada MikroTik CHR 7.16.1 terisolasi, termasuk `run-chr.sh`.

### Diperbaiki

- Redaksi/preflight menangani baris lanjutan `/export` RouterOS (private key WireGuard), community SNMP di bawah header bagian, `Authorization:` di tengah kalimat, `community ... name=` di prosa, dan `curl -u user:pass`.
- Skill `hunt-routeros`, `hunt-snmp`, `hunt-firewall-nat`, `triage-validation`, `evidence-hygiene`, dan `scope-discipline` diperbarui dari hasil lab.

## 0.2.0

### Ditambahkan

- 15 skill: metodologi (`scope-discipline`, `evidence-hygiene`, `triage-validation`, `report-writing`), jaringan (`hunt-routeros`, `hunt-vlan-trunk`, `hunt-dhcp-snooping`, `hunt-vpn-ipsec-wireguard`, `hunt-firewall-nat`, `hunt-snmp`, `hunt-mqtt-iot`), dan web (`hunt-ssrf`, `hunt-idor`, `hunt-auth-bypass`, `hunt-xss`).
- `nh skills list/lint/install`, katalog `docs/skills.md`, dan installer `scripts/install.sh`.
- Plugin Claude Code (`.claude-plugin/`) dan slash command `engage`, `scope-check`, `preflight`, `triage`, `report`.
- `nh report --target` dan deteksi otomatis nama engagement.
- CI GitHub Actions (ruff, pytest 3.10–3.13, lint skill, preflight, isi wheel).

### Diperbaiki

- Scope: keterangan setelah aset (kurung, backtick, en-dash, koma) tidak lagi membuat aturan out-of-scope diabaikan; judul negatif seperti "Not in scope" dibaca sebagai out-of-scope; aturan out-of-scope tak terbaca menolak semua aset; dukungan subnet CIDR dan wildcard yang fail-closed.
- Redaksi: header Authorization, JWT utuh, nilai dengan karakter khusus, secret perangkat (SNMP, enable secret, PSK, WireGuard), kredensial URL, private key, token berformat dikenal, dan nomor telepon berpemisah.
- Preflight: menghormati `.gitignore`, memindai `.rsc` dan file tanpa ekstensi, mendeteksi `*.env` bernama dan berkas kunci/backup, tidak lagi melewatkan folder bersarang bernama `reports/`.

## 0.1.0

- Rilis awal: CLI `nh` (`init`, `scope`, `check`, `report`), templat engagement, README, dan kebijakan keamanan.
