---
description: Periksa apakah aset (host, IP, CIDR, URL) termasuk scope engagement saat ini sebelum diuji.
argument-hint: <aset> [scope.md]
---

Periksa scope untuk: `$ARGUMENTS`.

1. Cari `scope.md` engagement aktif (folder kerja atau `engagements/<target>/scope.md`) bila tidak disebutkan.
2. Jalankan `nh scope check <aset> <scope.md>` untuk setiap aset.
3. Laporkan hasilnya apa adanya. Jika `OUT-OF-SCOPE`, berhenti dan jelaskan alasannya; jangan menyarankan cara "mencoba sebentar".
4. Untuk subnet, ingatkan bahwa seluruh subnet harus tercakup dan tidak boleh overlap dengan out-of-scope.
