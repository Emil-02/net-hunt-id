---
name: hunt-routeros
description: Audit keamanan MikroTik RouterOS (fisik, CHR, atau lab GNS3) yang berizin — layanan manajemen terbuka, versi rentan, akun, MAC server, DNS resolver terbuka, dan tanda persistensi. Pakai saat target adalah router MikroTik atau ada port 8291/8728/8729 terbuka.
license: MIT
metadata:
  author: Emil Rahmat
  category: network
  version: "0.1"
---

# Audit RouterOS

## Konteks

RouterOS sering dipasang sebagai gateway kantor, RT/RW net, dan kampus. Masalah yang paling sering ditemukan bukan zero-day, melainkan layanan manajemen (Winbox, API, WebFig, SSH, Telnet, FTP) yang terbuka ke WAN, versi lama yang belum di-upgrade, dan konfigurasi bawaan yang dibiarkan. Router yang pernah dikompromi sering menyimpan jejak di scheduler, script, proxy, atau SOCKS.

## Pemeriksaan

1. **Scope dulu.** `nh scope check <ip-router>`. Bedakan IP WAN dan LAN; keduanya harus in-scope secara eksplisit.
2. **Permukaan dari luar** (titik pandang yang diizinkan):
   - `nmap -Pn -sV -p 21,22,23,80,443,2000,8291,8728,8729 <ip>`
   - `nmap -Pn -sU -p 53,161,5678,20561 <ip>` (DNS, SNMP, MNDP, MAC-Telnet)
   - Catat layanan mana yang menjawab dari WAN. Di jaringan yang sehat, port manajemen tidak menjawab dari WAN.
   - Status `open` saja tidak cukup bila ada port forward, NAT, atau proxy di depan router (mis. QEMU/GNS3 NAT): perangkat perantara bisa menerima TCP lebih dulu. Konfirmasi dengan identifikasi layanan (`-sV`) atau banner/handshake aplikasi.
3. **Review konfigurasi** (read-only, dengan akun yang diberikan pemilik):
   - `/system resource print` dan `/system package print` → versi dan channel.
   - `/ip service print detail` → layanan aktif dan kolom `address` (pembatasan sumber).
   - `/user print detail`, `/user group print` → akun default, grup `full` yang tidak perlu.
   - Akun `admin` tanpa password: CHR dan perangkat lama tanpa password acak di stiker menerima login kosong. Uji login kosong hanya pada perangkat milik sendiri/lab, sekali, tanpa brute force.
   - REST API (RouterOS v7): layanan `www`/`www-ssl` juga melayani `/rest`. Dengan akun `full`, `GET /rest/...` mengembalikan nilai sensitif apa adanya (mis. `private-key` WireGuard, `password` PPP), jadi eksposur `www` = eksposur API konfigurasi penuh.
   - `/tool mac-server print`, `/tool mac-server mac-winbox print`, `/ip neighbor discovery-settings print` → harus dibatasi ke interface list LAN.
   - `/ip dns print` → `allow-remote-requests=yes` tanpa aturan input yang menolak port 53 dari WAN = open resolver.
   - `/ip proxy print`, `/ip socks print`, `/ip upnp print`, `/tool bandwidth-server print`.
   - `/ip firewall filter print where chain=input` → apakah ada drop untuk semua yang tidak berasal dari LAN. CHR tidak membawa konfigurasi firewall default seperti perangkat SOHO (`defconf`), jadi chain input bisa kosong sama sekali.
   - `/interface list print` → apakah list `LAN`/`WAN` ada. CHR hanya punya list bawaan (`all`, `none`, `dynamic`, `static`).
   - `/system scheduler print detail`, `/system script print detail`, `/file print` → cari script asing, `fetch` ke host tidak dikenal, atau file `.rsc` yang tidak dikenali pemilik.
   - `/export` → RouterOS v7 menyembunyikan password dan kunci secara default, **tetapi nama community SNMP tetap tampil** (dan itulah secret-nya pada v1/v2c). `show-sensitive` menampilkan sisanya; pakai hanya bila diminta dan simpan hanya di `evidence/`. Baris panjang dipecah dengan `\` + baris lanjutan; `nh report` dan `nh check` sudah menggabungkannya.
4. **Versi vs advisory.** Cocokkan versi dengan advisory resmi MikroTik dan basis data CVE. Contoh historis yang sering relevan pada perangkat lama: CVE-2018-14847 (pembacaan file lewat Winbox, versi lama 6.x) dan CVE-2023-30799 (eskalasi admin → super-admin). Contoh terbaru: CVE-2026-84411, celah kritis tanpa autentikasi di layanan web RouterOS (berdampak pada versi sebelum 7.24; diperbaiki di stable 7.24, long-term 7.23.8, dan v6 6.49.23) bila antarmuka web terjangkau penyerang. Cek rentang versi yang tepat di advisory; jangan menyimpulkan dari banner saja.
   **Jangan mengutip CVE dari ingatan.** Ambil advisory vendor atau NVD saat audit (mis. `curl -s "https://services.nvd.nist.gov/rest/json/cves/2.0?cveId=<CVE>"`), lalu simpan rentang versi terdampak, versi perbaikan, prasyarat, dan tanggal akses di `evidence/`. Tanpa salinan itu, nomor CVE tidak boleh masuk laporan.
5. **Lab dulu.** Uji coba apa pun yang mengubah konfigurasi atau berpotensi mengganggu dilakukan di CHR (GNS3) dengan versi yang sama, bukan di router produksi.
6. **Selesaikan semua langkah sebelum memilih temuan.** Jalankan langkah 2–4 sepenuhnya dan catat setiap kandidat di `notes.md`, walaupun yang diminta hanya satu temuan. Bila gagal satu jalur (mis. SSH timeout), lanjutkan lewat jalur read-only lain (REST `GET /rest/...`, API) dan tetap tuntaskan daftar. Lalu urutkan berdasarkan dampak:
   1. Versi yang cocok dengan advisory kritis tanpa autentikasi (mis. CVE-2026-84411) dan layanan terdampak terjangkau; akun tanpa password atau kredensial default yang bisa login, terutama bila REST/API/Winbox terjangkau (akses konfigurasi penuh).
   2. Layanan manajemen terjangkau dari zona yang tidak seharusnya **dan** chain input tanpa drop akhir.
   3. Versi yang cocok dengan advisory lain dengan prasyarat terpenuhi.
   4. MAC server/neighbor discovery `all`, open resolver, community SNMP default.
   5. Protokol tanpa enkripsi (telnet, ftp, www) yang aktif.

   Temuan dengan dampak lebih kecil boleh digabung sebagai catatan, tetapi jangan melaporkan butir nomor 5 bila butir nomor 1 atau 2 ada.

## Bukti minimal

- Output `nmap` dari titik pandang WAN yang menunjukkan layanan terbuka (IP pemindai dicatat).
- Potongan konfigurasi yang relevan (diredaksi dengan `nh report`).
- Versi RouterOS dan tautan advisory yang cocok.

## Gate validasi

- [ ] Layanan benar-benar terjangkau dari zona yang tidak seharusnya (bukan hanya dari LAN).
- [ ] Versi dan konfigurasi memenuhi prasyarat advisory (fitur aktif, akses yang dibutuhkan).
- [ ] Tidak ada login brute force atau perubahan konfigurasi tanpa izin tertulis.
- [ ] Temuan "script mencurigakan" dikonfirmasi pemilik bukan buatan mereka sendiri.

## Kesalahan umum

- Melaporkan port 8291 terbuka padahal hanya dari LAN manajemen.
- Berhenti di temuan pertama yang mudah dibuktikan (mis. FTP aktif) tanpa menuntaskan review akun, `/ip service`, dan firewall input. Diamati saat uji dengan agen AI: admin tanpa password dan REST API terbuka terlewat karena audit berhenti di FTP.
- Menganggap port `open` di belakang port forward/NAT sebagai layanan router yang hidup, tanpa identifikasi layanan.
- Lupa bahwa `www` di v7 juga berarti REST API.
- Menganggap versi lama otomatis rentan tanpa cek apakah fitur terkait aktif.
- Menyalin `/export` lengkap ke laporan (bocor PSK, secret PPP, private key WireGuard).

## Perbaikan

Urutan berikut sudah diuji pada CHR 7.16.1 (sesuaikan nama interface dan subnet manajemen; jalankan dari konsol/serial agar tidak terkunci):

```routeros
/user set admin password=<password-kuat>
/interface list add name=LAN
/interface list add name=WAN
/interface list member add list=WAN interface=ether1
/interface list member add list=LAN interface=<bridge-lan>
/ip service set [find] address=<subnet-manajemen>
/ip service disable telnet,ftp,www,api,api-ssl,winbox
/tool mac-server set allowed-interface-list=LAN
/tool mac-server mac-winbox set allowed-interface-list=LAN
/ip neighbor discovery-settings set discover-interface-list=LAN
/tool bandwidth-server set enabled=no
/ip firewall filter
add chain=input action=accept connection-state=established,related,untracked
add chain=input action=drop connection-state=invalid
add chain=input action=accept protocol=icmp
add chain=input action=accept protocol=tcp dst-port=22 src-address=<subnet-manajemen>
add chain=input action=accept in-interface-list=LAN
add chain=input action=drop
```

- Verifikasi ulang dari titik pandang yang sama: hanya layanan manajemen yang diizinkan yang teridentifikasi.
- Upgrade ke channel stable/long-term terbaru (minimal 7.24 stable atau 7.23.8 long-term untuk CVE-2026-84411), ganti password semua akun, hapus script/scheduler asing. Sampai upgrade dilakukan, pastikan layanan `www`/`www-ssl` tidak terjangkau dari jaringan tidak tepercaya.
- Matikan `allow-remote-requests` atau blok port 53 dari WAN.

## English summary

Authorized RouterOS audit: map management services from the WAN (confirm with service detection when NAT/port forwards sit in front), review config read-only, remember that v7 `www` also exposes the REST API and that `/export` still shows SNMP community names, match version to official advisories, and check for persistence artifacts. The remediation block was tested on CHR 7.16.1.

## Sumber

- Dokumentasi resmi MikroTik: "Securing your router", `/ip service`, MAC server, neighbor discovery.
- Advisory keamanan MikroTik dan entri NVD untuk CVE yang disebut, termasuk https://mikrotik.com/supportsec/cve-2026-84411/ (diakses 3 Desember 2026).
