---
name: hunt-ssrf
description: Menguji Server-Side Request Forgery secara berizin — parameter URL/webhook/import, jangkauan ke jaringan internal dan metadata cloud, serta validasi dengan callback OOB. Pakai saat aplikasi mengambil URL atas permintaan pengguna atau bisa menjangkau panel manajemen internal.
license: MIT
metadata:
  author: Emil Rahmat
  category: web
  version: "0.1"
---

# SSRF

## Konteks

SSRF membuat server mengirim request atas nama penyerang. Dari sudut pandang jaringan, dampaknya ditentukan oleh *apa yang bisa dijangkau server*: panel router, API internal, layanan metadata cloud, atau segmen manajemen yang tidak terlihat dari internet.

## Pemeriksaan

1. **Cari sink:** parameter seperti `url`, `uri`, `callback`, `webhook`, `feed`, `image`, `avatar_url`, impor dari URL, pratinjau tautan, render PDF/HTML, integrasi pihak ketiga.
2. **Konfirmasi fetch dengan OOB:** arahkan ke receiver HTTP/DNS milikmu (mis. server sendiri atau interactsh). Catat IP sumber dan User-Agent yang datang.
3. **Petakan batas:** setelah fetch terbukti, cek apakah validator memblokir `127.0.0.1`, `localhost`, `::1`, rentang privat RFC1918, `169.254.0.0/16`, dan apakah redirect 30x dari server milikmu ke alamat internal diikuti.
4. **Jangkauan internal** hanya ke host yang in-scope (`nh scope check`). Bedakan respons (status, panjang, waktu) antara port terbuka dan tertutup dengan beberapa sampel, bukan satu.
5. **Metadata cloud:** cukup buktikan dengan endpoint non-rahasia (mis. ID instance). **Jangan** mengambil kredensial IAM/token; berhenti dan laporkan.
6. **Varian parser:** representasi IP alternatif dan perbedaan parser URL hanya dipakai untuk menunjukkan validator bisa dilewati — dokumentasikan satu varian yang berhasil, tidak perlu daftar lengkap.

## Bukti minimal

- Request yang dikirim (diredaksi) dan log callback OOB dengan IP sumber server.
- Bukti jangkauan internal yang tidak bisa diakses dari luar (mis. judul panel admin internal).
- Penjelasan validator yang dilewati.

## Gate validasi

- [ ] Callback berasal dari infrastruktur target, bukan dari browser kamu atau layanan pratinjau pihak ketiga.
- [ ] Ada dampak di luar "server bisa fetch URL publik" (yang sering memang fitur).
- [ ] Tidak ada kredensial atau data internal yang diambil melebihi bukti minimal.

## Kesalahan umum

- Menganggap DNS lookup saja (tanpa HTTP) sebagai SSRF berdampak tinggi.
- Menyimpulkan port terbuka dari satu perbedaan waktu respons.
- Menyimpan token metadata cloud di catatan.

## Perbaikan

- Allowlist tujuan; resolve DNS di sisi server lalu tolak alamat privat/loopback/link-local, dan *pin* IP hasil resolve untuk koneksi (cegah DNS rebinding).
- Validasi ulang setiap redirect atau matikan redirect.
- Jalankan fetcher di segmen egress terbatas; aktifkan IMDSv2 atau proteksi metadata setara.

## English summary

Find URL-fetching sinks, confirm with an out-of-band callback, map what the server can reach internally (in-scope hosts only), and stop at non-secret proof for cloud metadata. Fix with allowlists, post-resolution IP checks, and egress isolation.

## Sumber

- OWASP SSRF Prevention Cheat Sheet.
- Dokumentasi IMDSv2 AWS dan metadata server GCP/Azure.
