# Laporan Temuan — lab-chr-01

**Tanggal:** 2026-12-01
**Target:** lab-chr-01

## Ringkasan Eksekutif

Draf ini diredaksi otomatis oleh `nh report` secara *best-effort*. Baca ulang secara manual sebelum dikirim — redaksi otomatis bukan jaminan.

## Detail Temuan

# Finding: [RouterOS] Layanan manajemen terbuka tanpa firewall dan akun admin tanpa password

**Aset:** 127.0.0.1 (port forward ke CHR lab 7.16.1)
**Kelas:** RouterOS
**Status:** tervalidasi di lab

## Ringkasan

CHR 7.16.1 hasil instalasi baru menjalankan telnet, ftp, www (WebFig + REST API), ssh, api, api-ssl, winbox, dan bandwidth-test tanpa pembatasan alamat dan tanpa satu pun aturan firewall input. Akun `admin` menerima password kosong, sehingga REST API memberi akses penuh ke konfigurasi, termasuk kunci VPN.

## Langkah reproduksi

1. `nmap -Pn -sV -p 12222,18291,18728,18080,18021,18023,18729,18000 127.0.0.1`
2. `curl -u admin: http://127.0.0.1:18080/rest/system/resource` → `"version":"7.16.1 (stable)"`.
3. `curl -u admin: http://127.0.0.1:18080/rest/interface/wireguard` → field `private-key` berisi kunci privat apa adanya.
4. `/export` (tanpa `show-sensitive`) tetap memuat baris `add addresses=::/0 name=<community> write-access=yes` di bawah `/snmp community`.

## Bukti

Sebelum perbaikan (`nmap -sV`):

| Port host | Layanan RouterOS | Identifikasi |
| --- | --- | --- |
| 12222 | ssh | MikroTik RouterOS sshd |
| 18000 | bandwidth-test | MikroTik bandwidth-test server |
| 18021 | ftp | MikroTik router ftpd 7.16.1 |
| 18023 | telnet | telnetd |
| 18080 | www + REST API | (HTTP, REST menjawab tanpa password) |
| 18291 | winbox | — |
| 18728 / 18729 | api / api-ssl | MikroTik RouterOS API |

Sesudah perbaikan (`nmap -sV --version-light`): hanya `12222/tcp ssh MikroTik RouterOS sshd`; port lain `unknown` karena QEMU menerima TCP tetapi router tidak lagi menjawab. `curl` ke REST API timeout.

- [x] Output lengkap ada di `evidence/` (tidak di-commit)
- [x] Cookie/token/PII sudah diredaksi

## Dampak

Siapa pun yang menjangkau port manajemen bisa login sebagai admin tanpa password dan membaca/mengubah seluruh konfigurasi, termasuk kunci WireGuard dan secret PPP.

## Perbaikan

Blok perbaikan di skill `hunt-routeros` diterapkan dan diverifikasi ulang: password admin, interface list LAN/WAN, `/ip service` dibatasi ke subnet manajemen dan layanan tak terpakai dimatikan, MAC server dan neighbor discovery ke LAN, bandwidth-server mati, firewall input default drop.

## Validasi

- [x] Aset memang in-scope (`nh scope check 127.0.0.1`)
- [x] Bukan false positive: layanan teridentifikasi di lapisan aplikasi, bukan sekadar port `open`
- [x] Diuji ulang setelah perbaikan
- [x] Tidak ada data pribadi dalam draf


## Lampiran

Bukti mentah tidak disertakan. Sediakan melalui kanal resmi program.

---

Terinspirasi oleh alur kerja `net-hunt-id` (https://github.com/Emil-02/net-hunt-id).
