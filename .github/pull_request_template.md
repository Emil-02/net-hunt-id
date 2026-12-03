## Ringkasan

<!-- Apa yang diubah dan kenapa. Tautkan issue: Closes #... -->

## Cara diuji

<!-- Perintah yang dijalankan, versi perangkat/agen, dan hasilnya. Untuk skill: "diuji pada CHR 7.16.1 dengan ..." -->

## Checklist

- [ ] CI lulus secara lokal: `pytest -q`, `ruff check .`, `ruff format --check .`, `nh skills lint`, `nh check .`
- [ ] Perintah dan blok perbaikan di skill sudah saya jalankan sendiri di lab, dengan versi yang disebutkan
- [ ] Nomor CVE (bila ada) sudah dicek di advisory vendor atau NVD
- [ ] Tidak ada kredensial, token, PCAP/HAR, atau data pribadi
- [ ] `docs/skills.md` diperbarui bila skill berubah (`nh skills list --markdown > docs/skills.md`)
- [ ] Baris baru di bagian `Belum dirilis` pada `CHANGELOG.md`
- [ ] Teks ditulis sendiri, tidak disalin dari proyek lain
