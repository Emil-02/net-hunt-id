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
3. **Review konfigurasi** (read-only, dengan akun yang diberikan pemilik):
   - `/system resource print` dan `/system package print` → versi dan channel.
   - `/ip service print detail` → layanan aktif dan kolom `address` (pembatasan sumber).
   - `/user print detail`, `/user group print` → akun default, grup `full` yang tidak perlu.
   - `/tool mac-server print`, `/tool mac-server mac-winbox print`, `/ip neighbor discovery-settings print` → harus dibatasi ke interface list LAN.
   - `/ip dns print` → `allow-remote-requests=yes` tanpa aturan input yang menolak port 53 dari WAN = open resolver.
   - `/ip proxy print`, `/ip socks print`, `/ip upnp print`, `/tool bandwidth-server print`.
   - `/ip firewall filter print where chain=input` → apakah ada drop untuk semua yang tidak berasal dari LAN.
   - `/system scheduler print detail`, `/system script print detail`, `/file print` → cari script asing, `fetch` ke host tidak dikenal, atau file `.rsc` yang tidak dikenali pemilik.
   - `/export` (RouterOS v7 menyembunyikan data sensitif secara default; jangan pakai `show-sensitive` kecuali diminta dan simpan hasilnya hanya di `evidence/`).
4. **Versi vs advisory.** Cocokkan versi dengan advisory resmi MikroTik dan basis data CVE. Contoh historis yang sering relevan pada perangkat lama: CVE-2018-14847 (pembacaan file lewat Winbox, versi lama 6.x) dan CVE-2023-30799 (eskalasi admin → super-admin). Cek rentang versi yang tepat di advisory; jangan menyimpulkan dari banner saja.
5. **Lab dulu.** Uji coba apa pun yang mengubah konfigurasi atau berpotensi mengganggu dilakukan di CHR (GNS3) dengan versi yang sama, bukan di router produksi.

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
- Menganggap versi lama otomatis rentan tanpa cek apakah fitur terkait aktif.
- Menyalin `/export` lengkap ke laporan (bocor PSK, secret PPP, private key WireGuard).

## Perbaikan

- `/ip service set [find] address=<subnet-manajemen>`; matikan layanan yang tidak dipakai (`telnet`, `ftp`, `www`, `api`).
- Aturan input: terima established/related dan dari interface list LAN, lalu drop sisanya.
- `/tool mac-server set allowed-interface-list=LAN`, `/tool mac-server mac-winbox set allowed-interface-list=LAN`, `/ip neighbor discovery-settings set discover-interface-list=LAN`.
- Upgrade ke channel stable/long-term terbaru, ganti password semua akun, hapus script/scheduler asing.
- Matikan `allow-remote-requests` atau blok port 53 dari WAN.

## English summary

Authorized RouterOS audit: map management services from the WAN, review config read-only, match version to official advisories, and check for persistence artifacts. Reproduce disruptive tests only in a CHR lab.

## Sumber

- Dokumentasi resmi MikroTik: "Securing your router", `/ip service`, MAC server, neighbor discovery.
- Advisory keamanan MikroTik dan entri NVD untuk CVE yang disebut.
