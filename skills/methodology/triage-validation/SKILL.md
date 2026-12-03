---
name: triage-validation
description: Gate validasi sebelum sebuah temuan dianggap nyata. Pakai setelah menemukan anomalous response, CVE yang cocok, atau konfigurasi yang terlihat salah.
license: MIT
metadata:
  author: Emil Rahmat
  category: methodology
  version: "0.1"
---

# Validasi Temuan

## Konteks

Error aneh bukan bukti. Di jaringan, perubahan status link, ICMP yang hilang, atau redirect bisa berasal dari NAT/load balancer; di web, perbedaan status code bisa berasal dari validator, bukan kerentanan. Temuan yang belum tervalidasi lebih baik dibuang daripada dilaporkan.

## Pemeriksaan

1. Ulangi dengan kondisi terkontrol: reset lab, satu variabel diubah, dua kali berhasil.
2. Tanyakan: siapa yang bisa melakukan ini? Apa yang hilang/berubah? Apakah itu dampak yang diterima program?
3. Untuk jaringan, bandingkan hasil dari dua titik pengamatan (mis. sebelum dan sesudah NAT) agar tahu apakah efeknya lokal atau lintas perangkat.
   Port `open` di belakang port forward, NAT, load balancer, atau hypervisor bisa berarti perantaranya yang menerima TCP; buktikan di lapisan aplikasi (banner, handshake, respons protokol).
4. Untuk SSRF/blind SSRF, minta callback OOB nyata (DNS/HTTP ke receiver yang kamu kontrol); jangan terima "error menyertakan URL".
5. Untuk CVE, cocokkan versi, konfigurasi yang terdampak, dan prasyarat akses — bukan hanya banner. Ambil advisory vendor/NVD saat itu juga dan simpan kutipannya (rentang versi, versi perbaikan, tanggal akses) di `evidence/`; jangan mengutip nomor CVE dari ingatan.
6. Sebelum memilih temuan yang dilaporkan, bandingkan semua kandidat di `notes.md` dan pilih yang dampaknya paling besar, bukan yang paling cepat dibuktikan. Bila hanya satu temuan yang diminta, sebutkan kandidat lain yang lebih kecil sebagai catatan.

## Bukti minimal

- Langkah reproduksi lengkap.
- Perbandingan kondisi normal vs kondisi uji.
- Penjelasan dampak dalam satu paragraf tanpa spekulasi.

## Gate validasi

- [ ] Aset in-scope (`nh scope check`).
- [ ] Dampak termasuk dalam daftar yang diterima.
- [ ] Bukan perilaku default/dokumentasi produk.
- [ ] Bukan false positive umum kelas ini.
- [ ] Tidak ada data pribadi yang diperlukan untuk membuktikan.

## Kesalahan umum

- Melaporkan versi rentan tanpa membuktikan konfigurasi terdampak aktif.
- Mengira perubahan status HTTP = kerentanan.
- Melaporkan port `open` hasil port forward padahal layanan di belakangnya sudah tidak menjawab.
- Menyimpulkan SSRF dari delay DNS.
- Melaporkan temuan pertama yang ditemukan, padahal daftar pemeriksaan belum selesai dan ada kandidat yang dampaknya lebih besar.

## English summary

Reproduce under controlled conditions, prove impact (including real OOB callbacks for blind SSRF), and reject documented behavior before reporting.

## Sumber

- Prinsip validasi umum bug bounty; tidak menyalin teks proyek lain.
