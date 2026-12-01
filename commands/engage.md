---
description: Mulai engagement audit jaringan berizin — buat folder, isi scope, dan susun rencana awal.
argument-hint: <nama-target>
---

Mulai engagement baru untuk target `$ARGUMENTS`.

1. Jalankan `nh init $ARGUMENTS` (folder default `engagements/`). Jika `nh` belum terpasang, minta pengguna memasangnya dengan `pipx install git+https://github.com/Emil-02/net-hunt-id`.
2. Muat skill `scope-discipline`. Tanyakan kepemilikan/izin dan bantu pengguna mengisi `scope.md`: in-scope, out-of-scope, dan catatan. Jangan menebak aset.
3. Jalankan `nh scope show engagements/$ARGUMENTS/scope.md`. Jika ada aturan tidak terbaca, perbaiki dulu.
4. Susun rencana awal di `notes.md`: aset, skill `hunt-*` yang relevan, dan pengujian mana yang hanya boleh di lab.
5. Jangan menjalankan perintah apa pun ke target sebelum `nh scope check <aset>` mengembalikan IN-SCOPE.
