---
name: hunt-xss
description: Menguji Cross-Site Scripting secara berizin — reflected, stored, dan DOM — termasuk di panel web perangkat jaringan (nama interface, hostname DHCP, SSID) yang dirender tanpa escaping. Pakai saat input pengguna atau data dari jaringan tampil kembali di halaman.
license: MIT
metadata:
  author: Emil Rahmat
  category: web
  version: "0.1"
---

# XSS

## Konteks

XSS menjalankan skrip di browser korban dalam konteks situs target. Sudut pandang jaringan yang sering terlewat: data yang dikirim *perangkat* — hostname DHCP, nama SSID, deskripsi LLDP/CDP, User-Agent di log — bisa tampil di dashboard admin router atau NMS tanpa escaping. Itu stored XSS yang korbannya administrator.

## Pemeriksaan

1. **Temukan refleksi:** kirim penanda unik yang tidak berbahaya (mis. `nhx7q1`) ke setiap input dan cari di mana muncul kembali: HTML body, atribut, JavaScript, URL.
2. **Tentukan konteks:** apakah karakter `<`, `>`, `"`, `'` diubah menjadi entitas? Konteks menentukan payload minimal yang perlu dibuktikan.
3. **Bukti minimal tidak merusak:** payload yang hanya menampilkan `document.domain` atau menulis ke console. Hindari payload yang mencuri cookie atau mengirim data ke luar.
4. **Stored dari jaringan (lab):** set hostname DHCP atau SSID klien uji ke penanda, lalu buka halaman lease/klien di panel admin perangkat *milik sendiri*. Ganti penanda dengan payload minimal hanya setelah konteks diketahui.
5. **DOM XSS:** periksa sink seperti `innerHTML`, `document.write`, `eval`, dan `location` yang memakai data dari `location.hash`/`search` atau `postMessage`.
6. **Pertahanan:** catat header `Content-Security-Policy` dan flag cookie `HttpOnly` — memengaruhi dampak, bukan keberadaan bug.

## Bukti minimal

- Lokasi input, lokasi render, dan konteks.
- Screenshot/rekaman payload minimal berjalan di domain target (data lain diredaksi).
- Siapa korban potensial (pengguna biasa vs administrator) dan interaksi yang dibutuhkan.

## Gate validasi

- [ ] Skrip berjalan di origin target, bukan di sandbox/preview terpisah.
- [ ] Bukan self-XSS tanpa jalur ke korban lain.
- [ ] Payload stored dihapus setelah pembuktian.

## Kesalahan umum

- Melaporkan refleksi yang sudah di-escape dengan benar.
- Meninggalkan payload stored di sistem bersama.
- Menggunakan payload yang mengeksfiltrasi cookie sebagai "bukti".

## Perbaikan

- Output encoding sesuai konteks (HTML, atribut, JS, URL) lewat templating yang aman secara default.
- Hindari sink DOM berbahaya; gunakan `textContent` atau sanitizer yang terawat.
- CSP ketat (nonce/hash), cookie `HttpOnly` + `Secure` + `SameSite`.
- Untuk firmware/NMS: perlakukan semua data dari jaringan (hostname, SSID, LLDP) sebagai input tidak tepercaya.

## English summary

Trace a harmless marker to every render point, identify the context, prove execution with a minimal non-exfiltrating payload, and remember network-sourced stored XSS (DHCP hostname, SSID, LLDP) in admin dashboards. Clean up stored payloads.

## Sumber

- OWASP XSS Prevention Cheat Sheet dan DOM-based XSS Prevention Cheat Sheet.
- OWASP WSTG — Input Validation Testing.
