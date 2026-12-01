# Catatan — lab-chr-01

## Hypothesis

- [x] CHR baru membuka semua layanan manajemen tanpa firewall input → terbukti.
- [x] Akun `admin` menerima password kosong → terbukti lewat REST API.
- [x] `/export` default sudah bersih dari secret → **salah**: nama community SNMP tetap tampil.

## Lead

- REST API v7 di layanan `www` mengembalikan `private-key` WireGuard dan `password` PPP apa adanya.
- Export memecah `private-key=\` ke baris lanjutan; redaksi berbasis baris melewatkannya (sudah diperbaiki di `nh`).

## Dead end

- `nmap` setelah perbaikan tetap melaporkan semua port `open`: itu QEMU user-mode yang menerima TCP di host, bukan router. Validasi dengan `-sV`/banner.

## Keputusan scope

- Awalnya menulis `0.0.0.0/0 kecuali 127.0.0.1` di out-of-scope → semua aset ditolak (benar, fail-closed). Diganti dengan aturan sempit.
