---
name: evidence-hygiene
description: Aturan merekam bukti audit tanpa membocorkan cookie, token, data pribadi, atau konfigurasi produksi. Pakai sebelum screenshot, export HAR, atau menyimpan output perangkat jaringan.
license: MIT
metadata:
  author: Emil Rahmat
  category: methodology
  version: "0.1"
---

# Kebersihan Bukti

## Konteks

Bukti yang bagus harus bisa direproduksi, tapi besarnya bisa membahayakan: HAR mengandung session cookie, `show running-config` mengandung password hash dan SNMP community, screenshot bisa menampilkan nomor telepon pengguna. Simpan mentah secara lokal, kirim versi bersih.

## Pemeriksaan

1. Simpan bukti mentah hanya di `evidence/` (sudah di-gitignore oleh `nh init`).
2. Catat perintah/asal data di `notes.md`: jam, host, akun yang dipakai (alias, bukan password).
3. Sebelum berbagi, jalankan `nh report <finding.md>` — redaksi otomatis (best-effort) email, telepon Indonesia, cookie, header Authorization, JWT, token, dan secret konfigurasi perangkat. Tetap baca ulang manual.
4. `/export` RouterOS v7 tanpa `show-sensitive` *tidak* sepenuhnya bersih: nama community SNMP tetap tampil. REST API (`/rest`) juga mengembalikan kunci dan password apa adanya.
5. Untuk konfigurasi perangkat, hapus: community string, PSK/WPA key, private key WireGuard, API token, dan hash password sebelum ditempel di laporan.
6. Jangan pernah menyertakan `*.pcap`, `*.har`, atau `.env` dalam commit.

## Bukti minimal

- Daftar berkas bukti (nama saja) di finding.
- Output perintah yang sudah diredaksi.
- `nh check .` bersih sebelum push.

## Gate validasi

- [ ] Tidak ada kredensial yang masih hidup di teks laporan.
- [ ] Tidak ada data pribadi yang tidak relevan dengan dampak.
- [ ] Bukti bisa dijelaskan ulang tanpa berkas mentah.
- [ ] Lampiran dikirim lewat kanal resmi program, bukan repo publik.

## Kesalahan umum

- Screenshot seluruh dashboard yang menampilkan daftar pengguna.
- Copy `running-config` lengkap ke issue publik.
- Mengira mode "private repo" sama dengan aman.

## English summary

Keep raw evidence local and gitignored; sanitize with `nh report` before sharing. Never commit pcaps, HARs, or device configs containing secrets.

## Sumber

- `SECURITY.md` proyek ini.
