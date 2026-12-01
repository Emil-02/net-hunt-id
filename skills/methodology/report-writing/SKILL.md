---
name: report-writing
description: Menyusun laporan temuan bahasa Indonesia (dan ringkasan Inggris) yang jelas, bisa diaudit, dan tidak membocorkan data. Pakai setelah temuan lolos gate validasi.
license: MIT
metadata:
  author: Emil Rahmat
  category: methodology
  version: "0.1"
---

# Menulis Laporan

## Konteks

Laporan yang baik menghemat waktu triager: apa masalahnya, siapa yang bisa melakukannya, bagaimana membuktikannya, dan apa dampaknya. Panjang tidak penting; kejelasan dan kelengkapan bukti yang penting.

## Pemeriksaan

1. Judul: `[Kelas] dampak singkat pada aset` — tanpa kata "critical" jika severity belum disepakati.
2. Ringkasan eksekutif maksimal tiga kalimat.
3. Langkah reproduksi bernomor, lengkap dengan perintah atau request yang dipakai (sudah diredaksi).
4. Dampak: jelaskan hak akses yang dibutuhkan penyerang dan apa yang bisa dicapai.
5. Perbaikan: sarankan konfigurasi/validasi yang konkret, bukan "tingkatkan keamanan".
6. Jalankan `nh report findings/<file>.md --lang id` (atau `--lang en`) untuk draf bersih.

## Bukti minimal

- Output/perintah tervalidasi.
- Scope sudah diverifikasi.
- Tidak ada secret, cookie, email, atau nomor telepon yang tersisa.

## Gate validasi

- [ ] Dapat dibaca ulang oleh orang yang tidak melihat sesi kamu.
- [ ] Severity didasarkan pada dampak dan prasyarat, bukan pada perasaan.
- [ ] Lampiran mentah tidak ikut di repo.
- [ ] Bahasa Indonesia rapi; ringkasan Inggris ada jika program meminta.

## Kesalahan umum

- Mengklaim "RCE" tanpa proof of execution.
- Memasukkan alamat IP korban yang tidak relevan.
- Menyalin seluruh config perangkat ke badan laporan.

## English summary

Write a concise, reproducible report: title, summary, steps, impact, remediation. Generate the sanitized draft with `nh report` before sending.

## Sumber

- Templat `src/nh/templates/report-id.md` dan `report-en.md`.
