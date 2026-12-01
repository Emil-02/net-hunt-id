# Scope — {{TARGET}}

> Isi sebelum aktif menguji. Kosong = tidak ada yang boleh diuji.
> Satu aset per baris (host, IP, CIDR, `*.domain`), keterangan setelahnya. Out-of-scope selalu menang, jadi jangan menulis "semua kecuali X".

## In scope

- router.lab.internal — perangkat lab milik sendiri
- 192.168.88.0/24 — segmen lab terisolasi

## Out of scope

- *.example.com — contoh, hapus atau ganti
- 10.0.0.0/8 — jaringan produksi

## Catatan / fokus

- Uji konfigurasi, bukan ketersediaan layanan publik.
- Serangan yang memutus koneksi hanya di GNS3/Packet Tracer.
