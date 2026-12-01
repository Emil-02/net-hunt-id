---
name: hunt-vlan-trunk
description: Audit segmentasi VLAN dan trunk yang berizin — negosiasi trunk otomatis (DTP), native VLAN, double tagging, port akses yang menerima frame bertag, dan routing antar-VLAN tanpa ACL. Pakai saat menilai isolasi segmen di switch Cisco, MikroTik bridge, atau lab GNS3.
license: MIT
metadata:
  author: Emil Rahmat
  category: network
  version: "0.1"
---

# Audit VLAN & Trunk

## Konteks

VLAN dipakai untuk memisahkan tamu, IoT, server, dan manajemen. Isolasi gagal karena tiga hal: port akses yang bisa berubah menjadi trunk, native VLAN yang sama dengan VLAN pengguna, dan — paling sering — router/firewall yang meneruskan trafik antar-VLAN tanpa aturan. Temuan VLAN hopping murni jarang; temuan routing antar-VLAN yang terlalu longgar sangat umum.

## Pemeriksaan

1. **Peta dulu.** Minta atau buat tabel: VLAN ID, fungsi, subnet, gateway, dan aturan antar-VLAN yang *diinginkan*.
2. **Review konfigurasi switch** (read-only):
   - Cisco: `show interfaces trunk`, `show interfaces switchport`, `show vlan brief`, `show dtp interface`.
     Cari port pengguna dengan `Administrative Mode: dynamic auto/desirable`, native VLAN = VLAN pengguna, atau trunk yang mengizinkan semua VLAN.
   - MikroTik: `/interface bridge print` (`vlan-filtering=yes`?), `/interface bridge port print detail` (`pvid`, `frame-types`, `ingress-filtering`), `/interface bridge vlan print`.
     Default RouterOS 7.16 untuk port baru: `ingress-filtering=yes` tetapi `frame-types=admit-all`. Satu-satunya pengaman port akses adalah ingress filtering; begitu dimatikan, atau port ikut terdaftar *tagged* di VLAN lain, frame bertag menyeberang.
3. **Uji dari port akses** (lab atau port yang diizinkan):
   - Buat sub-interface bertag untuk VLAN lain dan lihat apakah mendapat DHCP atau bisa ARP ke gateway VLAN itu:
     `sudo ip link add link eth0 name eth0.20 type vlan id 20 && sudo ip link set eth0.20 up && sudo dhclient -v eth0.20`
   - Port akses yang sehat membuang frame bertag. Lepaskan sub-interface setelah selesai: `sudo ip link del eth0.20`.
4. **Double tagging** hanya di lab GNS3 dan hanya bila native VLAN trunk = VLAN akses penguji. Efeknya satu arah; buktikan dengan `tcpdump` di sisi VLAN tujuan, bukan dari asumsi.
5. **Routing antar-VLAN.** Dari VLAN tamu/IoT, uji jangkauan ke subnet manajemen dan server dengan probe ringan (`nmap -sn`, lalu port spesifik). Bandingkan hasilnya dengan tabel aturan yang diinginkan.

## Bukti minimal

- Potongan konfigurasi port/trunk yang bermasalah.
- Bukti trafik tiba di segmen lain (capture di sisi tujuan atau lease DHCP dari VLAN lain).
- Tabel "diinginkan vs aktual" untuk aturan antar-VLAN.

## Gate validasi

- [ ] Bukti dari dua titik: pengirim dan penerima di VLAN berbeda.
- [ ] Bukan perilaku yang memang diizinkan oleh kebijakan (mis. VLAN staf boleh ke printer).
- [ ] Tidak ada flooding/loop yang mengganggu jaringan produksi.

## Kesalahan umum

- Menyimpulkan VLAN hopping dari interface `eth0.20` yang "up" padahal tidak ada balasan.
- Lupa bahwa `ingress-filtering=no` di MikroTik bridge bisa membuat port menerima VLAN yang tidak terdaftar.
- Port akses yang tercantum di kolom `tagged` sebuah VLAN (`/interface bridge vlan`) diam-diam menjadi trunk untuk VLAN itu.
- Menguji DTP di switch produksi; negosiasi trunk bisa memicu reconvergence.

## Perbaikan

- Cisco: `switchport mode access`, `switchport nonegotiate`, native VLAN ke VLAN kosong, `switchport trunk allowed vlan` eksplisit, port tidak terpakai `shutdown` di VLAN parkir.
- MikroTik: `vlan-filtering=yes`, `frame-types=admit-only-untagged-and-priority-tagged` dan `ingress-filtering=yes` di port akses. Diuji pada CHR 7.16.1: `frame-types` menutup penyeberangan VLAN baik saat `ingress-filtering=no` maupun saat port terdaftar *tagged*, tanpa mengganggu DHCP klien normal.
  ```routeros
  /interface bridge port set [find interface=<port-akses>] frame-types=admit-only-untagged-and-priority-tagged ingress-filtering=yes
  ```
- Firewall antar-VLAN default deny (diuji: port layanan di VLAN lain berubah `filtered`, gateway sendiri tetap terjangkau):
  ```routeros
  /interface list add name=VLANS
  /interface list member add list=VLANS interface=<vlan-a>
  /interface list member add list=VLANS interface=<vlan-b>
  /ip firewall filter add chain=forward action=accept connection-state=established,related,untracked
  /ip firewall filter add chain=forward action=drop connection-state=invalid
  /ip firewall filter add chain=forward action=drop in-interface-list=VLANS out-interface-list=VLANS
  ```
  Tambahkan aturan `accept` spesifik di atas aturan drop terakhir untuk akses antar-VLAN yang memang diizinkan.
- Terapkan ACL/firewall antar-VLAN dengan default deny.

## English summary

Assess VLAN isolation: review trunk/access port config, test whether access ports accept tagged frames, reproduce double tagging only in a lab, and compare intended vs actual inter-VLAN routing. Prove crossings with captures on the destination side.

## Sumber

- Panduan hardening Cisco Catalyst (DTP, native VLAN).
- Dokumentasi MikroTik "Bridge VLAN Table" dan "Bridging and Switching".
