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
   - Script `snmp-*` nmap hanya berjalan di port 161. Untuk port non-standar (port forward, NAT), `-sV` biasa melaporkan `open|filtered unknown`; pakai `nmap -sU -sV --version-all -p <port>` atau langsung `snmpget`.
   - `open|filtered` bukan bukti SNMP aktif. Agen SNMP **tidak menjawab** community yang salah atau sumber yang tidak diizinkan, jadi diam bisa berarti filtered, salah community, atau dibatasi `addresses`.
2. **Community umum** (hanya bila diizinkan, dengan daftar pendek dan rate rendah):
   `onesixtyone -c communities.txt <ip>` — daftar berisi kandidat seperti nama default vendor, bukan wordlist besar.
   Tanpa `onesixtyone`: `for c in public private; do snmpget -v2c -c "$c" -t 1 -r 0 -Ovq <ip> 1.3.6.1.2.1.1.5.0; done`.
3. **Baca informasi sistem** dengan community yang ditemukan atau diberikan:
   - `snmpget -v2c -c <community> <ip> 1.3.6.1.2.1.1.1.0 1.3.6.1.2.1.1.5.0` (sysDescr, sysName).
   - Batasi walk ke subtree yang relevan, mis. `snmpwalk -v2c -c <community> <ip> 1.3.6.1.2.1.2.2.1.2` (nama interface) atau `1.3.6.1.2.1.4.20.1.1` (alamat IP router, berguna untuk memetakan jaringan internal). Hindari walk penuh pada perangkat lemah.
4. **Akses tulis.** Jangan mengubah nilai produksi. Bila izin eksplisit ada, buktikan dengan menulis ulang nilai yang sama pada OID yang aman (mis. `sysLocation`):
   ```bash
   V=$(snmpget -v2c -c <community> -Ovq <ip> 1.3.6.1.2.1.1.6.0)
   snmpset -v2c -c <community> <ip> 1.3.6.1.2.1.1.6.0 s "$V"
   ```
   Community read-only menghasilkan `(readOnly) ... do not have access`, dan itu bukti pembanding yang bagus.
5. **SNMPv3:** `snmpget -v3 -l authPriv -u <user> -a SHA -A <auth> -x AES -X <priv> <ip> 1.3.6.1.2.1.1.5.0`. Agen menjawab `Unknown user name` untuk user yang tidak ada (perilaku standar RFC 3414), jadi nama user v3 bisa ditebak. Ini informasi untuk laporan, bukan izin untuk brute force.
6. **Review konfigurasi:**
   - MikroTik: `/snmp print`, `/snmp community print` → `addresses` (default `::/0`, artinya semua sumber), `write-access`, `security`. Community `public` tetap ada walaupun `/snmp` sedang `enabled=no`; begitu SNMP diaktifkan, community itu langsung berlaku.
   - **Hati-hati:** `/snmp community print detail` dan REST API `/rest/snmp/community` menampilkan `authentication-password`/`encryption-password` SNMPv3 **tanpa disamarkan**, sedangkan `/export` menyembunyikannya. Pakai `print` tanpa `detail` kecuali memang perlu, dan simpan output mentah hanya di `evidence/`.
   - Cisco: `show running-config | include snmp-server` (diredaksi), `show snmp user`.
7. **Eksposur:** apakah 161/udp menjawab dari WAN atau dari VLAN tamu.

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
- Menyimpan output `print detail` atau REST API ke catatan bersama (password v3 ikut tersalin).
- Menyimpulkan "tidak ada SNMP" dari timeout: agen diam terhadap community yang salah.
- Menyimpulkan RW dari konfigurasi tanpa membuktikan sumber yang diizinkan.
- Melupakan trap receiver yang mengirim community ke host lain.

## Perbaikan

- Pindah ke SNMPv3 `authPriv` dengan algoritma terkuat yang didukung perangkat; nonaktifkan community v1/v2c. RouterOS 7.16 hanya mendukung MD5/SHA1 untuk autentikasi (SHA-2 ditolak), jadi pilih `SHA1` + `AES` dan andalkan pembatasan sumber.
- Batasi sumber (`addresses=` di MikroTik, ACL di Cisco) ke server monitoring.
- Community default MikroTik tidak bisa dihapus (`can not remove default community`); nonaktifkan atau batasi sumbernya. Contoh yang sudah diuji pada CHR 7.16.1:
  ```routeros
  /snmp community set [find default=yes] disabled=yes
  /snmp community add name=<user-v3> security=private authentication-protocol=SHA1 \
      authentication-password=<auth> encryption-protocol=AES encryption-password=<priv> \
      addresses=<ip-nms>/32
  /snmp set enabled=yes
  ```
- Matikan akses tulis kecuali benar-benar diperlukan, blok 161/udp dari WAN.

## English summary

Find SNMP exposure (nmap SNMP scripts only run on port 161; agents stay silent on wrong communities), test a short list of common communities only when allowed, read a limited set of OIDs, prove write access by rewriting an identical value, and recommend SNMPv3 authPriv with source restrictions. On RouterOS, `print detail` and the REST API reveal SNMPv3 passwords; 7.16 supports only MD5/SHA1 auth; the default community can only be disabled. Verified on CHR 7.16.1.

## Sumber

- RFC 3414 (USM SNMPv3), RFC 3418 (SNMPv2-MIB).
- Dokumentasi MikroTik SNMP dan Net-SNMP.
