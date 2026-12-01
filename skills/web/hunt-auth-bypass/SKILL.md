---
name: hunt-auth-bypass
description: Menguji kelemahan autentikasi dan kontrol akses secara berizin — endpoint tanpa autentikasi, perbedaan normalisasi path di proxy, kepercayaan pada header IP, kredensial bawaan perangkat sendiri, serta sesi/reset password. Pakai pada panel admin web, API, dan antarmuka manajemen perangkat jaringan.
license: MIT
metadata:
  author: Emil Rahmat
  category: web
  version: "0.1"
---

# Auth Bypass

## Konteks

Bypass autentikasi jarang berupa trik ajaib; biasanya ada lapisan yang tidak sepakat. Contoh: UI meminta login tetapi API di belakangnya tidak, reverse proxy membatasi `/admin` tetapi aplikasi menerima variasi path lain, atau aplikasi mempercayai header `X-Forwarded-For` untuk "akses dari jaringan internal".

## Pemeriksaan

1. **Peta endpoint:** dari JavaScript front-end, dokumentasi API, dan lalu lintas aplikasi. Bandingkan endpoint yang dipakai UI setelah login dengan yang bisa diakses tanpa sesi.
2. **Request tanpa/dengan sesi rendah:** ulangi request admin dengan sesi pengguna biasa milikmu dan tanpa cookie sama sekali. Catat perbedaan status dan isi.
3. **Normalisasi path** (bila ada reverse proxy/WAF): uji beberapa variasi yang wajar — huruf besar/kecil, garis miring ganda atau akhir, segmen `;` atau encoding — untuk melihat apakah proxy dan aplikasi menafsirkan path berbeda. Dokumentasikan satu varian yang berhasil.
4. **Kepercayaan header:** cek apakah aplikasi memberi hak khusus berdasarkan `X-Forwarded-For`, `X-Real-IP`, atau `X-Original-URL` yang bisa dikirim klien.
5. **Perangkat jaringan milik sendiri/lab:** cek kredensial bawaan sesuai dokumentasi vendor dan apakah halaman konfigurasi/backup bisa diunduh tanpa login.
6. **Sesi & reset:** token reset yang bisa ditebak atau tidak kedaluwarsa, sesi tetap valid setelah logout/ganti password, MFA yang hanya divalidasi di UI.
7. **Tanpa brute force** kecuali diizinkan secara eksplisit dengan batas rate.

## Bukti minimal

- Request/response yang menunjukkan akses ke fungsi terlindungi tanpa hak yang semestinya.
- Pembanding: request sah yang ditolak dalam kondisi normal.
- Akun yang dipakai (alias akun uji).

## Gate validasi

- [ ] Fungsi yang diakses memang terlindungi (bukan halaman publik bertampilan admin).
- [ ] Ada data atau aksi nyata yang tercapai, bukan sekadar status 200 dengan halaman kosong/redirect.
- [ ] Tidak ada perubahan pada data milik orang lain.

## Kesalahan umum

- Status 200 dari SPA (selalu mengembalikan `index.html`) dianggap bypass.
- Melaporkan kredensial bawaan pada perangkat yang bukan milikmu.
- Lupa bahwa beberapa endpoint memang publik menurut dokumentasi.

## Perbaikan

- Autentikasi dan otorisasi di aplikasi, bukan hanya di proxy; deny by default.
- Samakan normalisasi path antara proxy dan aplikasi, tolak path ambigu.
- Hanya percaya header IP dari proxy tepercaya yang dikonfigurasi eksplisit.
- Wajibkan penggantian kredensial bawaan, invalidasi sesi saat logout/ganti password, token reset sekali pakai dan berumur pendek.

## English summary

Look for layers that disagree: unauthenticated APIs behind authenticated UIs, proxy vs app path normalization, trusted client-controlled IP headers, default credentials on owned devices, and weak session/reset flows. Prove real access, not just a 200.

## Sumber

- OWASP Authentication Cheat Sheet dan Session Management Cheat Sheet.
- OWASP WSTG — Authentication & Authorization Testing.
