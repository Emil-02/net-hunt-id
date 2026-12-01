---
name: hunt-snmp
description: Audit SNMP yang berizin — community v1/v2c default atau mudah ditebak, akses tulis (RW), SNMPv3 tanpa autentikasi/enkripsi, eksposur ke WAN, dan kebocoran informasi jaringan. Pakai saat port 161/udp terbuka atau perangkat dipantau lewat SNMP.
license: MIT
metadata:
  author: Emil Rahmat
  category: network
  version: "0.1"
---

# Audit SNMP

## Konteks

SNMP v1/v2c mengirim community string dalam teks biasa dan sering dibiarkan `public`. Akses baca saja sudah membocorkan tabel ARP, routing, interface, dan kadang daftar proses atau perangkat lunak. Akses tulis berarti konfigurasi perangkat bisa diubah. SNMPv3 aman hanya bila memakai `authPriv`.

## Pemeriksaan

1. **Deteksi:** `sudo nmap -Pn -sU -p 161 --script snmp-info <ip>`.
2. **Community umum** (hanya bila diizinkan, dengan daftar pendek dan rate rendah):
   `onesixtyone -c communities.txt <ip>` — daftar berisi kandidat seperti nama default vendor, bukan wordlist besar.
3. **Baca informasi sistem** dengan community yang ditemukan atau diberikan:
   - `snmpget -v2c -c <community> <ip> 1.3.6.1.2.1.1.1.0 1.3.6.1.2.1.1.5.0` (sysDescr, sysName).
   - Batasi walk ke subtree yang relevan, mis. `snmpwalk -v2c -c <community> <ip> 1.3.6.1.2.1.2.2.1.2` (nama interface). Hindari walk penuh pada perangkat lemah.
4. **Akses tulis.** Jangan mengubah nilai produksi. Bila izin eksplisit ada, buktikan dengan menulis ulang nilai yang sama pada OID yang aman (mis. `sysLocation`): baca dulu, `snmpset` dengan nilai identik, baca lagi.
5. **Review konfigurasi:**
   - MikroTik: `/snmp print`, `/snmp community print detail` → `addresses` (default `::/0`, artinya semua sumber), `write-access`, `security`, `authentication-protocol`, `encryption-protocol`. Community `public` tetap ada walaupun `/snmp` sedang `enabled=no`; begitu SNMP diaktifkan, community itu langsung berlaku.
   - Cisco: `show running-config | include snmp-server` (diredaksi), `show snmp user`.
6. **Eksposur:** apakah 161/udp menjawab dari WAN atau dari VLAN tamu.

## Bukti minimal

- Versi SNMP dan level akses (RO/RW) yang terbukti.
- Contoh OID yang terbaca (nilai sensitif diredaksi).
- Titik pandang pengujian (WAN/tamu/LAN).

## Gate validasi

- [ ] Community bukan milik sistem monitoring resmi yang memang dibatasi sumbernya.
- [ ] RW dibuktikan tanpa mengubah nilai efektif.
- [ ] Tidak ada walk penuh yang membebani CPU perangkat produksi.

## Kesalahan umum

- Mencantumkan community string asli di laporan. Ingat: `/export` RouterOS v7 tetap menampilkan nama community walaupun data sensitif lain disembunyikan.
- Menyimpulkan RW dari konfigurasi tanpa membuktikan sumber yang diizinkan.
- Melupakan trap receiver yang mengirim community ke host lain.

## Perbaikan

- Pindah ke SNMPv3 `authPriv` (SHA-2/AES); nonaktifkan v1/v2c.
- Batasi sumber (`addresses=` di MikroTik, ACL di Cisco) ke server monitoring.
- Hapus community default, matikan akses tulis kecuali benar-benar diperlukan, blok 161/udp dari WAN.

## English summary

Find SNMP exposure, test a short list of common communities only when allowed, read a limited set of OIDs, prove write access by rewriting an identical value, and recommend SNMPv3 authPriv with source restrictions.

## Sumber

- RFC 3414 (USM SNMPv3), RFC 3418 (SNMPv2-MIB).
- Dokumentasi MikroTik SNMP dan Net-SNMP.
