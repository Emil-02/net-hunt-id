# Engagement: {{TARGET}}

**Target:** {{TARGET}}
**Platform:** [TBD — milik sendiri / lab / program VDP]
**URL program:** [TBD]
**Mulai:** [TBD]

## Aturan main

- Hanya aset yang tercantum di `scope.md` yang boleh diuji.
- Out-of-scope menang atas in-scope. Ragu = berhenti dan tanya.
- Semua pengujian destruktif hanya di lab terisolasi.
- `evidence/` tidak pernah di-commit. Redaksi cookie/token/PII sebelum berbagi.

## Alur kerja

1. Isi `scope.md`, lalu `nh scope check <aset>` untuk setiap aset.
2. `nh check` sebelum commit/push.
3. Tulis satu berkas per temuan di `findings/` dengan templat `finding.md`.
4. Validasi manual: bukti harus bisa direproduksi, bukan sekadar error.
5. `nh report findings/finding-01-xxx.md --lang id` untuk draf laporan.
6. Simpan ID submission di `submissions.txt` setelah dikirim.

## Skill yang relevan

- `scope-discipline`, `evidence-hygiene`, `triage-validation`, `report-writing`
- `hunt-routeros`, `hunt-vlan-trunk`, `hunt-dhcp-snooping`, `hunt-vpn-ipsec-wireguard`,
  `hunt-firewall-nat`, `hunt-snmp`, `hunt-mqtt-iot`
- `hunt-ssrf`, `hunt-idor`, `hunt-auth-bypass`, `hunt-xss`
