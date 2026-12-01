---
name: hunt-vpn-ipsec-wireguard
description: Audit VPN yang berizin — IPsec/IKE (proposal lemah, aggressive mode, PSK), L2TP/PPTP lama, OpenVPN, appliance SSL-VPN, dan WireGuard (AllowedIPs, kunci, akses lateral). Pakai saat target punya port 500/4500/1701/1723/1194/51820 atau gateway VPN.
license: MIT
metadata:
  author: Emil Rahmat
  category: network
  version: "0.1"
---

# Audit VPN: IPsec, WireGuard, dan Kawan-kawan

## Konteks

VPN adalah pintu ke jaringan internal, jadi kelemahannya berdampak besar: proposal kriptografi usang, PSK yang lemah, protokol yang sudah lama dianggap tidak aman (PPTP), appliance SSL-VPN yang tertinggal patch, dan — setelah tersambung — akses yang terlalu luas ke seluruh LAN.

## Pemeriksaan

1. **Identifikasi layanan:** `nmap -Pn -sU -p 500,4500,1701,1194,51820 <ip>` dan `nmap -Pn -sV -p 443,1723,1194 <ip>`.
2. **IPsec/IKE:**
   - Jalankan **ketiganya**; gateway sering hanya menjawab satu mode:
     ```bash
     sudo ike-scan -M <ip>                 # IKEv1 main mode
     sudo ike-scan -M -A --id=<id> <ip>    # IKEv1 aggressive mode
     sudo ike-scan -M --ikev2 <ip>         # IKEv2
     ```
     Peer yang hanya aggressive mode **tidak menjawab** main mode sama sekali, jadi main mode yang diam bukan bukti "tidak ada IPsec". Tanpa root, tambahkan `--sport=0` (ike-scan default memakai port sumber 500); untuk port non-standar pakai `--dport=<port>`.
   - Jawaban `Notify message 14 (NO_PROPOSAL_CHOSEN)` berarti gateway hidup tetapi menolak proposal yang dikirim, dan ini bukti yang baik bahwa proposal lemah ditolak.
   - Script `ike-version` nmap hanya berjalan di port 500; di port non-standar pakai `ike-scan`.
   - Temuan umum: DES/3DES, MD5/SHA1, DH group 1/2/5 masih diterima.
   - Aggressive mode dengan PSK bisa membocorkan hash yang dapat diuji offline. Hanya cek apakah aggressive mode diterima; uji kekuatan PSK hanya bila diizinkan dan di luar perangkat target.
3. **Protokol lama:** PPTP (1723/tcp) memakai MS-CHAPv2 yang sudah lama dianggap tidak aman → cukup laporkan keberadaannya beserta konteks pemakaian.
4. **OpenVPN:** review konfigurasi server bila tersedia — `tls-crypt`/`tls-auth`, `cipher`/`data-ciphers`, verifikasi sertifikat klien, CRL.
5. **Appliance SSL-VPN:** ambil versi dari halaman login/header hanya dengan request normal, cocokkan dengan advisory vendor. Jangan menjalankan exploit publik pada perangkat produksi; buktikan dengan versi + konfigurasi, atau minta replika lab.
6. **WireGuard** tidak menjawab paket yang tidak terautentikasi, jadi port scan bukan bukti. Review konfigurasi:
   - `wg show`, `/interface wireguard peers print` (MikroTik), berkas `/etc/wireguard/*.conf` (izin harus 600).
   - **Hati-hati di RouterOS 7.16:** `/interface wireguard print` biasa sudah menampilkan `private-key` dan `peers print detail` menampilkan `preshared-key` tanpa disamarkan. Simpan output mentah hanya di `evidence/` dan redaksi dengan `nh report`.
   - Di MikroTik, padanan `AllowedIPs` adalah kolom `allowed-address` pada peer.
   - `AllowedIPs` peer di sisi server terlalu luas (mis. `0.0.0.0/0`) membuat peer itu boleh mengirim dengan IP sumber apa pun.
   - Kunci privat yang sama dipakai banyak perangkat, atau berkas konfigurasi klien beredar di chat/repo.
7. **Setelah tersambung (dengan akun uji):** petakan apa yang terjangkau dari subnet VPN. `nh scope check` setiap subnet sebelum memindai.

## Bukti minimal

- Output `ike-scan`/`nmap` yang menunjukkan proposal atau layanan bermasalah.
- Potongan konfigurasi (kunci dan PSK selalu diredaksi).
- Untuk akses lateral: daftar subnet/host yang terjangkau dari akun VPN uji vs kebijakan.

## Gate validasi

- [ ] Proposal lemah memang *diterima*, bukan sekadar ditawarkan oleh klien.
- [ ] Versi appliance cocok dengan rentang advisory dan fitur rentan aktif.
- [ ] Tidak ada brute force ke gateway produksi.

## Kesalahan umum

- Melaporkan "WireGuard port tertutup" padahal memang tidak menjawab secara desain.
- Menyimpulkan "tidak ada IPsec" dari `ike-scan -M` yang diam, padahal peer hanya menerima aggressive mode atau IKEv2.
- Menyalin output `print` WireGuard RouterOS ke catatan bersama (kunci privat ikut tersalin).
- Mengekspos PSK/kunci privat di laporan atau tiket.
- Menyamakan "VPN pakai PSK" dengan kerentanan tanpa menilai kekuatan dan distribusi PSK.

## Perbaikan

- IKEv2 dengan AES-GCM, SHA-256+, dan DH group 14/19/20 ke atas; matikan aggressive mode; pakai sertifikat bila memungkinkan.
  Contoh RouterOS yang sudah diuji pada CHR 7.16.1. Setelah diterapkan, IKEv1 main/aggressive diam dan proposal lemah IKEv2 dijawab `NO_PROPOSAL_CHOSEN`:
  ```routeros
  /ip ipsec profile add name=strong hash-algorithm=sha256 enc-algorithm=aes-256 dh-group=ecp256,modp2048
  /ip ipsec peer set [find name=<peer>] exchange-mode=ike2 profile=strong
  ```
  Uji koneksi dengan klien IKEv2 sungguhan (mis. strongSwan) sebelum diterapkan ke produksi, karena klien lama bisa ikut tertolak.
- Pensiunkan PPTP; pindah ke WireGuard, IKEv2, atau OpenVPN dengan `tls-crypt`.
- Patch appliance SSL-VPN sesuai advisory dan batasi antarmuka admin.
- WireGuard: `AllowedIPs` (`allowed-address` di MikroTik) per peer sesempit mungkin, mis. `/interface wireguard peers set [find comment=<peer>] allowed-address=<ip-tunnel>/32`; kunci unik per perangkat; firewall antara subnet VPN dan LAN.

## English summary

Audit VPN gateways: accepted IKE proposals and aggressive mode (always scan main, aggressive, and IKEv2; aggressive-only peers ignore main mode), legacy PPTP, OpenVPN hardening, SSL-VPN versions vs vendor advisories, and WireGuard AllowedIPs/key hygiene (RouterOS 7.16 prints WireGuard private and preshared keys in plain text). Measure post-connection reach against policy. No brute force on production. IPsec findings and fixes verified on CHR 7.16.1.

## Sumber

- RFC 8221 / RFC 8247 (rekomendasi algoritma ESP dan IKEv2).
- Dokumentasi WireGuard (cryptokey routing) dan MikroTik WireGuard.
- Advisory keamanan vendor appliance VPN terkait.
