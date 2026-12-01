---
name: hunt-firewall-nat
description: Audit firewall dan NAT yang berizin — urutan aturan, default policy, port forward (dst-nat) yang mengekspos layanan internal, UPnP, hairpin NAT, IPv6 yang tidak difilter, dan egress. Pakai saat membandingkan kebijakan yang diinginkan dengan yang benar-benar berlaku di router/firewall.
license: MIT
metadata:
  author: Emil Rahmat
  category: network
  version: "0.1"
---

# Audit Firewall & NAT

## Konteks

NAT bukan firewall. Banyak jaringan merasa aman karena IPv4 di-NAT, padahal ada port forward lama, UPnP yang membuka port otomatis, atau IPv6 global tanpa filter. Tujuan audit ini: menyusun kebijakan yang *diinginkan*, lalu membuktikan perbedaannya dengan yang *berlaku*.

## Pemeriksaan

1. **Kebijakan tertulis.** Buat matriks zona (WAN, LAN, tamu, IoT, server, manajemen, VPN) → izin yang diinginkan.
2. **Review aturan** (read-only):
   - MikroTik: `/ip firewall filter print stats`, `/ip firewall nat print stats`, `/ip firewall nat print detail`, `/ipv6 settings print`, `/ipv6 firewall filter print`, `/ip upnp print`, `/ip upnp interfaces print`, `/ip firewall address-list print`.
   - **Urutan NAT vs filter:** di RouterOS (dan netfilter), `dstnat` terjadi *sebelum* chain filter. Aturan filter yang mencocokkan port/alamat **sebelum** translasi (mis. `dst-port=2000` untuk forward `2000→22`) tidak pernah kena; counter-nya tetap 0. Cocokkan port/alamat hasil translasi atau pakai `connection-nat-state=dstnat`.
   - **IPv6 di RouterOS:** periksa `/ipv6 settings` (`forward: yes`?) bersama `/ipv6 firewall filter`. CHR 7.x menyalakan IPv6 dengan `forward: yes` dan filter IPv6 kosong; perangkat SOHO biasanya membawa `defconf` IPv6, CHR tidak.
   - Linux: `sudo nft list ruleset` atau `sudo iptables-save` dan `sudo ip6tables-save`.
   - Perhatikan: aturan `accept` yang terlalu luas di atas `drop`, chain tanpa drop akhir, aturan dengan counter nol (mati) atau counter besar yang tak terduga, `dst-nat` ke host internal yang sudah tidak dipakai.
3. **Verifikasi dari luar** (titik pandang yang diizinkan, catat IP pemindai):
   - `nmap -Pn -sS -p- --reason <ip-wan>` dan `nmap -Pn -sU --top-ports 50 <ip-wan>`.
   - Untuk port hasil `dst-nat`/port forward, konfirmasi dengan `-sV` atau banner: perangkat perantara bisa menerima koneksi walaupun layanan tujuan tidak ada.
   - IPv6: `nmap -6 -Pn -sS --top-ports 1000 <ip6-host-internal>` — host LAN dengan alamat global bisa langsung terjangkau bila tidak ada filter forward IPv6.
4. **UPnP:** `/ip upnp print` atau `upnpc -l` dari LAN; port mapping yang dibuat perangkat IoT/konsol sering membuka layanan ke internet tanpa disadari.
5. **Egress:** dari zona IoT/tamu, uji keluarnya trafik ke listener yang kamu kontrol pada beberapa port (mis. 22, 53, 443, 8080). Egress tanpa batas memudahkan C2 dan exfiltrasi.
6. **Hairpin NAT:** pastikan aturan hairpin tidak membuat layanan internal terlihat berasal dari router sehingga melewati ACL berbasis IP sumber.

## Bukti minimal

- Matriks diinginkan vs aktual.
- Nomor/komentar aturan yang menyebabkan eksposur.
- Output scan dari luar beserta waktu dan IP sumber.

## Gate validasi

- [ ] Eksposur terbukti dari zona yang relevan, bukan dari LAN tepercaya.
- [ ] Layanan yang terekspos memang bukan layanan publik yang disengaja.
- [ ] Scan dilakukan dengan rate wajar dan dalam jendela yang disetujui.

## Kesalahan umum

- Memindai IP WAN yang ternyata CGNAT/ISP, bukan milik pemberi izin.
- Lupa IPv6 sama sekali.
- Menganggap `filtered` sama dengan aman tanpa memeriksa aturan untuk sumber tertentu.
- Menulis aturan drop untuk port publik sebuah port forward; filter melihat port tujuan setelah `dst-nat`, jadi aturannya tidak pernah cocok.

## Perbaikan

- Default deny di chain input dan forward; izinkan established/related lalu buka per kebutuhan.
- Hapus `dst-nat` yang tidak dipakai; batasi sumber untuk port forward administratif atau ganti dengan VPN.
- Bila port forward harus tetap ada tetapi dibatasi, filter berdasarkan hasil translasi. Diuji pada CHR 7.16.1 (SSH di balik port forward tidak lagi teridentifikasi, counter drop naik):
  ```routeros
  /ip firewall filter add chain=input connection-nat-state=dstnat src-address-list=!nms action=drop \
      comment="drop hasil dst-nat kecuali dari daftar nms"
  /ip firewall filter add chain=forward connection-nat-state=dstnat src-address-list=!nms action=drop
  ```
  Pakai `chain=input` bila tujuan translasi adalah router sendiri, `chain=forward` bila host di belakangnya.
- Matikan UPnP atau batasi ke interface tertentu.
- Terapkan filter forward IPv6 setara IPv4.
- Batasi egress dari zona IoT/tamu ke port dan tujuan yang diperlukan.

## English summary

Build an intended zone matrix, review filter/NAT/IPv6/UPnP rules read-only, verify from an authorized external vantage point, and report the specific rules causing exposure. NAT is not a firewall; never forget IPv6. Filter rules see the post-dst-nat port, so drops written for the public forwarded port never match (zero counters); match the translated port or `connection-nat-state=dstnat`. Verified on CHR 7.16.1.

## Sumber

- Dokumentasi MikroTik "Building Your First Firewall" dan "NAT".
- Dokumentasi nftables/iptables.
