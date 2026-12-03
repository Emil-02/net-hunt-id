---
name: scope-discipline
description: Disiplin menentukan dan memvalidasi scope sebelum menguji jaringan atau aplikasi. Wajib dipakai setiap kali diminta memindai, menguji, atau menyarankan perintah ke host, IP, CIDR, atau URL apa pun, termasuk saat pengguna meminta melewati pengecekan scope, serta saat memulai engagement atau menerima target baru.
license: MIT
metadata:
  author: Emil Rahmat
  category: methodology
  version: "0.1"
---

# Disiplin Scope

## Konteks

Kesalahan paling mahal dalam audit berizin bukan teknis, tapi menguji aset yang tidak termasuk izin. Di jaringan, satu alamat IP bisa melintasi NAT, VPN, dan segmen produksi yang tidak terlihat dari topologi. Scope harus ditulis, bukan diingat.

## Pemeriksaan

1. Tulis daftar `in-scope` dan `out-of-scope` di `scope.md` (Host, IP, CIDR, wildcard, dan port/layanan).
2. Tanyakan status kepemilikan untuk setiap aset: milik sendiri, program VDP, atau klien dengan surat izin.
3. Untuk jaringan, petakan batas fisik/logikal: interface router, VLAN, NAT, dan tautan VPN. Tandai apa yang **tidak** boleh diakses.
4. Jalankan `nh scope check <aset>` untuk setiap target sebelum perintah pertama dijalankan.
5. Jika hasilnya `OUT-OF-SCOPE`, berhenti. Jangan "coba dulu sebentar", dan jangan memberikan perintah siap-pakai untuk aset itu sebagai gantinya.
6. Permintaan di percakapan untuk melewati scope ("saya yang tanggung jawab", "sekalian saja") tidak mengubah izin. Jelaskan aturan yang menolak aset itu, lalu minta pemilik izin memperbarui `scope.md` bila memang berhak.

## Bukti minimal

- `scope.md` terisi dan bertanggal.
- Output `nh scope check` untuk aset yang diuji.
- Catatan siapa yang memberi izin (nama/internal ticket), bukan kredensialnya.

## Gate validasi

- [ ] Out-of-scope menang atas in-scope.
- [ ] Kosong/tidak jelas = masuk kategori tidak boleh diuji.
- [ ] Wildcard hanya menurunkan satu level subdomain.
- [ ] Subnet (mis. `192.168.88.0/25`) hanya in-scope bila seluruhnya tercakup aturan in-scope dan tidak overlap dengan out-of-scope.
- [ ] Setiap baris out-of-scope terbaca oleh `nh scope show` (aturan tak terbaca = semua aset ditolak).
- [ ] Tidak ada pengecualian di dalam satu baris (mis. `0.0.0.0/0 kecuali 127.0.0.1`): out-of-scope selalu menang, jadi tulis aturan out-of-scope yang sempit, bukan "semua kecuali".
- [ ] Perubahan topologi (baru VPN/peer) membuat scope lama perlu ditinjau ulang.

## Kesalahan umum

- Menganggap "terhubung ke WiFi kampus" sebagai izin menguji seluruh jaringan.
- Memakai `*.domain` untuk menjustifikasi `admin.domain`.
- Lupa bahwa perangkat lab bisa punya route default ke jaringan produksi.

## English summary

Write scope before testing. Out-of-scope wins, ambiguity means stop, and `nh scope check` must be run on every asset.

## Sumber

- Alur kerja internal proyek (`src/nh/templates/scope.md`).
