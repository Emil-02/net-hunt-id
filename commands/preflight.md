---
description: Preflight sebelum commit/push atau berbagi — cari secret, file sensitif, dan bukti yang ikut ter-commit.
argument-hint: [path]
---

Jalankan preflight untuk `$ARGUMENTS` (kosong = folder kerja saat ini).

1. Muat skill `evidence-hygiene`.
2. Jalankan `nh check $ARGUMENTS`.
3. Untuk setiap temuan, jelaskan risikonya dan sarankan tindakan: hapus dari index (`git rm --cached`), tambahkan ke `.gitignore`, atau rotasi kredensial bila sudah pernah di-push.
4. Jangan menampilkan ulang nilai secret yang ditemukan di percakapan.
