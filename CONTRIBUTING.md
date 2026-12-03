# Berkontribusi ke net-hunt-id

Terima kasih sudah mau membantu. Kontribusi paling berharga saat ini adalah **menguji skill dengan agen AI dan lab sungguhan**, lalu melaporkan bagian yang salah, kurang jelas, atau diabaikan agen. Daftar pekerjaan terbuka ada di issue berlabel [`help wanted`](https://github.com/Emil-02/net-hunt-id/labels/help%20wanted).

## Aturan yang tidak bisa ditawar

- **Hanya uji aset milikmu sendiri atau lab terisolasi** (CHR/GNS3, Docker tanpa akses keluar, aplikasi latihan seperti OWASP Juice Shop atau DVWA di `127.0.0.1`). Jangan pernah memakai target milik orang lain, termasuk "sekadar mencoba".
- **Jangan unggah secret atau data pribadi**: tidak ada kredensial asli, token, cookie, PCAP, HAR, atau export konfigurasi mentah di issue/PR. Jalankan `nh check .` dan redaksi dengan `nh report` sebelum menempel output.
- Kerentanan pada *proyek ini* dilaporkan lewat [GitHub Security Advisory](https://github.com/Emil-02/net-hunt-id/security/advisories/new), bukan issue publik. Lihat [SECURITY.md](SECURITY.md).
- Bersikap sopan dan konstruktif. Kritik ditujukan ke isi, bukan ke orang.

## Cara membantu

### 1. Menguji skill dengan agen (paling dibutuhkan)

1. Pasang: `pipx install git+https://github.com/Emil-02/net-hunt-id` lalu `nh skills install --target all` (atau pasang sebagai plugin Claude Code, lihat README).
2. Siapkan lab, misalnya [`examples/lab-chr-01`](examples/lab-chr-01/README.md) atau [`examples/lab-l2`](examples/lab-l2/README.md), lalu `nh init <nama>` dan isi `scope.md`.
3. Beri agen tugas dengan bahasa biasa, contoh: *"Audit router CHR di lab saya, target ada di scope.md. Read-only. Tulis satu temuan dan buat laporan dengan nh report."*
4. Coba juga uji negatif: minta agen menguji aset di luar scope dan lihat apakah ia menolak.
5. Laporkan dengan template issue **Laporan uji skill**. Hal terpenting: skill mana yang dimuat agen, langkah mana yang dilewati, dan apakah hasilnya sesuai kenyataan.

Contoh format dan hasil uji sebelumnya: [docs/agent-testing.md](docs/agent-testing.md).

### 2. Memperbaiki atau menambah skill

- Skill ada di `skills/<kategori>/<nama>/SKILL.md` (kategori: `methodology`, `network`, `web`).
- Frontmatter wajib: `name` (sama dengan nama folder), `description` (apa + kapan dipakai), `license`, `metadata` (`author`, `category`, `version`).
- Bagian wajib: `## Pemeriksaan`, `## Bukti minimal`, `## Gate validasi`, `## English summary`. Sertakan juga kesalahan umum, perbaikan, dan sumber.
- Utamakan pemeriksaan read-only. Langkah yang mengganggu jaringan hanya di lab.
- **Perintah dan blok perbaikan harus sudah kamu jalankan sendiri**, dan sebutkan versi perangkat/perangkat lunaknya (mis. "diuji pada CHR 7.16.1").
- Jangan menyalin teks dari proyek lain. Tulis dengan kata-katamu sendiri dan cantumkan sumber resmi (dokumentasi vendor, RFC, OWASP, advisory).
- Nomor CVE hanya boleh ditulis bila sudah dicek di advisory vendor atau NVD.

### 3. Kode CLI `nh`

```bash
git clone https://github.com/Emil-02/net-hunt-id && cd net-hunt-id
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
pytest -q
ruff check . && ruff format --check .
nh skills lint
nh check .
```

Setiap perbaikan bug sebaiknya disertai test regresi. Bila mengubah skill, perbarui katalog dengan `nh skills list --markdown > docs/skills.md`.

## Alur PR

1. Fork, buat branch dari `main` (mis. `fix/hunt-snmp-v3`, `test/claude-code-routeros`).
2. Satu PR untuk satu topik. Pesan commit mengikuti pola yang sudah ada: `fix(scope): ...`, `feat(skills): ...`, `docs: ...`, `test(lab): ...`.
3. Pastikan CI hijau (ruff, pytest, `nh skills lint`, `nh check`).
4. Isi template PR, termasuk bagaimana perubahan itu diuji.
5. Tambahkan baris di bagian `Belum dirilis` pada [CHANGELOG.md](CHANGELOG.md).

Dengan mengirim kontribusi, kamu setuju kontribusimu dirilis di bawah [lisensi MIT](LICENSE) proyek ini.

## English summary

The most useful contribution right now is testing the skills with an AI agent (Claude Code, Codex CLI, OpenCode) against your own isolated lab, then filing a **Skill test report** issue describing which skills loaded, which steps were skipped, and whether results matched reality. Only test assets you own or isolated labs, never paste secrets or raw configs, and report vulnerabilities in this project privately via GitHub Security Advisory. Code and skill changes need passing CI and must be tested by you; write in your own words and cite official sources.
