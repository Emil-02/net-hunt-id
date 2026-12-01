---
description: Jalankan gate validasi pada draf temuan sebelum ditulis sebagai laporan.
argument-hint: <findings/finding-xx.md>
---

Triage temuan di `$ARGUMENTS`.

1. Muat skill `triage-validation` dan skill `hunt-*` yang sesuai kelas temuan.
2. Baca berkas temuan dan periksa setiap butir gate validasi: scope, reproduksi, dampak, bukan perilaku terdokumentasi, bukan false positive umum, tanpa data pribadi.
3. Beri keputusan: **lanjut**, **perlu bukti tambahan** (sebutkan apa), atau **buang** (sebutkan alasan).
4. Jangan mengubah status menjadi tervalidasi tanpa bukti yang tercatat.
