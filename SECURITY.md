# Kebijakan Keamanan

## Ruang lingkup yang diizinkan

Gunakan skill dan CLI di repo ini hanya untuk:

- perangkat, jaringan, dan aplikasi yang kamu miliki;
- aset dalam program bug bounty / VDP yang **in-scope** dan sesuai aturan program;
- engagement dengan surat izin tertulis;
- laboratorium terisolasi (GNS3, Packet Tracer, DVWA, Juice Shop, host lokal).

Dilarang: menargetkan pihak ketiga tanpa izin, melakukan denial-of-service terhadap jaringan produksi, memindahkan data pengguna, atau menyimpan kredensial yang ditemukan.

## Sebelum memulai

1. Isi `scope.md` di folder engagement. Jika ragu, anggap **di luar scope**.
2. Pastikan lingkungan terisolasi untuk serangan yang berpotensi mengganggu (misalnya uji DHCP rogue).
3. Jalankan `nh check` untuk memastikan tidak ada secret atau data pribadi yang ikut ter-commit.

## Bukti & data pribadi

- `evidence/` dan `*.pcap` sengaja diabaikan git. Jangan pernah memaksanya masuk ke repo.
- Semua screenshot HAR/log harus diredaksi (cookie, token, nomor telepon, alamat email) sebelum dibagikan.
- Jangan simpan token HackerOne/Bugcrowd di file mana pun di repo ini.

## Melaporkan masalah pada proyek ini

Kirim laporan lewat GitHub Security Advisory (private), bukan issue publik. Sertakan langkah reproduksi dan dampak. Terima kasih.

## Bahasa Inggris

Use these skills only on assets you own or are explicitly authorized to assess. Keep evidence redacted, never commit secrets or pcaps, and report issues privately via GitHub Security Advisory.
