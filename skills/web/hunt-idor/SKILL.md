---
name: hunt-idor
description: Menguji Insecure Direct Object Reference / Broken Object Level Authorization secara berizin dengan dua akun milik sendiri — ID di path, query, body, header, dan API perangkat/portal ISP. Pakai saat aplikasi atau panel perangkat memakai ID objek yang bisa diganti.
license: MIT
metadata:
  author: Emil Rahmat
  category: web
  version: "0.1"
---

# IDOR / BOLA

## Konteks

IDOR terjadi saat server percaya bahwa pengguna hanya meminta objek miliknya sendiri. Di dunia jaringan, pola ini sering muncul di portal pelanggan ISP, dashboard manajemen perangkat (CPE, kamera, router cloud), dan API IoT: `/api/devices/123/config`.

## Pemeriksaan

1. **Siapkan dua akun milikmu** (A dan B) dengan objek masing-masing. Jangan pernah memakai akun atau data pengguna lain.
2. **Inventaris referensi objek:** ID numerik, UUID, slug, nomor seri perangkat, MAC, ID di JWT/claim, ID di header kustom.
3. **Tukar ID:** dengan sesi A, minta objek B pada setiap metode (GET, PUT/PATCH, DELETE, POST ke sub-resource). Uji juga ekspor, unduhan berkas, dan endpoint mobile/API lama yang mungkin tidak memakai pemeriksaan yang sama.
4. **Variasi:** ID di body JSON vs path, array (`[idA, idB]`), parameter ganda, versi API lain (`/v1/` vs `/v2/`).
5. **Operasi tulis:** buktikan hanya pada objek akun B milikmu, dan kembalikan seperti semula.

## Bukti minimal

- Pasangan request/response A→objek B (token diredaksi).
- Bukti bahwa objek memang milik B (dibuat dari sesi B).
- Daftar endpoint/metode yang terdampak.

## Gate validasi

- [ ] Hanya akun dan objek milik sendiri yang disentuh.
- [ ] Tidak ada enumerasi ID pengguna nyata untuk "membuktikan skala"; jelaskan skala dengan logika (mis. ID berurutan).
- [ ] Objek yang terbaca memang tidak dimaksudkan publik.

## Kesalahan umum

- Melaporkan akses ke objek publik/bersama sebagai IDOR.
- Menganggap UUID acak menghilangkan dampak (UUID bisa bocor di tempat lain); sebaliknya, jangan melebih-lebihkan bila ID tidak bisa diperoleh.
- Lupa menguji metode selain GET.

## Perbaikan

- Pemeriksaan otorisasi per objek di sisi server untuk setiap metode, berbasis identitas sesi — bukan ID yang dikirim klien.
- Kebijakan terpusat (middleware/policy) agar endpoint baru tidak terlewat; tambahkan test otorisasi lintas akun.

## English summary

Use two accounts you own, swap object references across every method and API version, prove ownership of the accessed object, and never enumerate real users. Fix with server-side per-object authorization.

## Sumber

- OWASP API Security Top 10 — API1 Broken Object Level Authorization.
- OWASP Authorization Cheat Sheet.
