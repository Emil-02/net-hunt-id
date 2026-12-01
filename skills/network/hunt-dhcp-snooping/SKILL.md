---
name: hunt-dhcp-snooping
description: Audit perlindungan DHCP dan layer-2 yang berizin — DHCP snooping, port trusted, rogue DHCP, rate limit, Dynamic ARP Inspection, dan RA guard IPv6. Pakai saat menilai apakah klien di LAN bisa dialihkan ke gateway/DNS palsu.
license: MIT
metadata:
  author: Emil Rahmat
  category: network
  version: "0.1"
---

# Audit DHCP Snooping & Layer-2

## Konteks

Siapa pun yang bisa menjawab DHCP lebih cepat dari server resmi bisa menentukan gateway dan DNS korban. DHCP snooping memblokir offer dari port yang tidak trusted; DAI dan IP source guard memakai tabel binding snooping untuk menolak ARP/IP palsu. Di IPv6, peran serupa dimainkan Router Advertisement, sehingga RA guard sama pentingnya.

## Pemeriksaan

1. **Inventaris server DHCP** (pasif/ringan):
   - `sudo nmap --script broadcast-dhcp-discover -e eth0` → daftar server yang menjawab. Lebih dari satu server tak terduga = temuan awal.
     Interface harus sudah punya alamat IP; tanpa itu nmap berhenti dengan `I cannot figure out what source address to use`. Diuji di lab CHR 7.16.1: script menampilkan setiap `Server Identifier` beserta `Router` dan `Domain Name Server` yang ditawarkan.
   - Satu lease klien yang normal **bukan** bukti jaringan aman: klien mengambil tawaran tercepat, sehingga server tambahan bisa tidak terlihat dari lease saja. Selalu inventaris semua tawaran.
   - `sudo tcpdump -ni eth0 -vvv 'udp port 67 or udp port 68'` selama beberapa menit.
   - IPv6: `sudo tcpdump -ni eth0 'icmp6 and ip6[40] == 134'` untuk melihat RA dari router yang tidak dikenal.
2. **Review konfigurasi** (read-only):
   - Cisco: `show ip dhcp snooping`, `show ip dhcp snooping binding`, `show ip arp inspection`, `show ip verify source`.
   - MikroTik: `/interface bridge print detail` (`dhcp-snooping`, `add-dhcp-option82`), `/interface bridge port print detail` (kolom `trusted`), `/ip dhcp-server alert print`.
     Perilaku yang terverifikasi di CHR 7.16.1: dengan snooping aktif, permintaan DHCP klien hanya diteruskan ke port trusted, sehingga server di port untrusted bahkan tidak menerima DISCOVER. Server DHCP milik router sendiri (di interface bridge/VLAN) tetap melayani walaupun tidak ada port yang trusted. Satu port akses yang keliru di-set `trusted=yes` langsung membuat server di port itu terlihat lagi.
   - Pastikan hanya uplink ke server DHCP resmi yang trusted.
3. **Uji rogue DHCP hanya di lab terisolasi.** Contoh di segmen GNS3:
   `sudo dnsmasq --no-daemon --port=0 --interface=eth1 --dhcp-range=10.99.0.50,10.99.0.60,2m`
   Lalu perbarui lease di klien uji. Dengan snooping aktif, offer dari port untrusted harus dibuang dan tercatat di log/counter switch.
4. **Starvation dan ARP spoofing** adalah pengujian yang mengganggu ketersediaan; hanya di lab dan hanya bila tercantum di scope.

## Bukti minimal

- Daftar server DHCP yang terdeteksi (MAC/IP diredaksi bila milik pihak lain).
- Konfigurasi port trusted/untrusted.
- Di lab: lease klien uji yang menunjukkan gateway/DNS dari server rogue, atau log drop bila perlindungan bekerja.

## Gate validasi

- [ ] Server "rogue" bukan server cadangan resmi (konfirmasi pemilik).
- [ ] Pengujian aktif dilakukan di segmen lab atau jendela yang disetujui.
- [ ] Dampak dijelaskan: siapa yang bisa dialihkan, ke mana, dan prasyarat akses fisik/WiFi.

## Kesalahan umum

- Lupa mematikan dnsmasq lab dan ikut menjawab klien lain.
- Menganggap snooping aktif hanya karena perintah global ada, padahal VLAN-nya tidak diaktifkan (`ip dhcp snooping vlan <id>`).
- Mengabaikan IPv6: klien dual-stack bisa menerima RA palsu walaupun DHCPv4 terlindungi.
- Menandai port akses sebagai `trusted` "sementara" lalu lupa mengembalikannya.
- Membuat `/ip dhcp-server alert` tanpa `disabled=no`, sehingga deteksi tidak pernah aktif.

## Perbaikan

- Cisco: `ip dhcp snooping`, `ip dhcp snooping vlan <id>`, `ip dhcp snooping trust` hanya di uplink, `ip dhcp snooping limit rate <n>` di port akses, lalu `ip arp inspection vlan <id>` dan `ip verify source`.
- MikroTik: `/interface bridge set <br> dhcp-snooping=yes`, tandai uplink `trusted=yes`, aktifkan `/ip dhcp-server alert` untuk deteksi. Diuji di CHR 7.16.1: setelah snooping aktif, `broadcast-dhcp-discover` hanya melihat server resmi dan DHCP klien tetap normal.
  ```routeros
  /interface bridge set bridge1 dhcp-snooping=yes
  /interface bridge port set [find interface=<uplink-ke-server-dhcp>] trusted=yes
  /ip dhcp-server alert add interface=<vlan> alert-timeout=1h on-alert=":log warning dhcp-server-tak-dikenal" disabled=no
  ```
  Entri `/ip dhcp-server alert` dibuat **disabled** bila `disabled=no` tidak ditulis. Setelah aktif, router mencatat `discovered unknown dhcp server, mac ..., ip ...` di log.
- IPv6: RA guard di switch atau matikan IPv6 di segmen yang tidak membutuhkannya.

## English summary

Check that only trusted uplinks may answer DHCP, that DAI/source guard rely on snooping bindings, and that IPv6 RA guard exists. Run rogue DHCP and starvation tests only in an isolated lab.

## Sumber

- Dokumentasi Cisco "DHCP Snooping" dan "Dynamic ARP Inspection".
- Dokumentasi MikroTik "Bridge — DHCP Snooping and Option 82" dan "DHCP server alert".
