---
description: Buat draf laporan yang sudah diredaksi dari berkas temuan.
argument-hint: <findings/finding-xx.md> [id|en]
---

Buat draf laporan dari `$ARGUMENTS`.

1. Muat skill `report-writing`. Pastikan temuan sudah lolos `/triage`.
2. Jalankan `nh report <berkas> --lang <id|en> --output <folder-engagement>/reports/<nama>.md`.
3. Baca draf hasilnya dan periksa ulang secara manual: redaksi otomatis bersifat best-effort. Tandai sisa token, IP pihak ketiga, atau data pribadi.
4. Rapikan judul, ringkasan, langkah reproduksi, dampak, dan perbaikan tanpa melebih-lebihkan severity.
