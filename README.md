# net-hunt-id

> Skill + alur kerja berburu bug untuk **jaringan** dan permukaan web dasar, ditulis ulang dari nol dalam Bahasa Indonesia.

`net-hunt-id` membungkus pengetahuan operasional audit jaringan (RouterOS/MikroTik, VLAN, DHCP snooping, VPN, firewall/NAT, SNMP, MQTT/IoT) dan kelas kerentanan web dasar (SSRF, IDOR, auth bypass, XSS) menjadi `SKILL.md` yang bisa dimuat otomatis oleh **Claude Code**, **OpenCode**, dan **Codex CLI**. Ditambah CLI `nh` untuk membuat folder engagement, mengelola scope, dan merapikan laporan.

[![CI](https://github.com/Emil-02/net-hunt-id/actions/workflows/ci.yml/badge.svg)](https://github.com/Emil-02/net-hunt-id/actions/workflows/ci.yml)

**Status:** v0.2 — 15 skill (4 metodologi, 7 jaringan, 4 web), 5 slash command, dan CLI `nh`. Lihat [katalog skill](docs/skills.md), [CHANGELOG](CHANGELOG.md), dan [contoh engagement lab CHR](examples/lab-chr-01/README.md) yang diuji end-to-end, [lab L2 VLAN/DHCP](examples/lab-l2/README.md), serta [hasil uji dengan Codex CLI](docs/agent-testing.md).

## Kenapa ini ada

Kebanyakan bundle bug-hunting berfokus pada web app. Portofolio dan laboratorium saya berbasis jaringan (GNS3, MikroTik CHR, Zeek, flow-based IDS), jadi saya butuh seperangkat skill yang berangkat dari topologi, NAT, dan konfigurasi perangkat — bukan dari daftar payload OWASP.

Proyek ini **terinspirasi** oleh [Claude-BugHunter](https://github.com/elementalsouls/Claude-BugHunter), tetapi seluruh teks skill, kode, dan templat di sini ditulis ulang. Tidak ada konten yang disalin dari proyek tersebut.

## Fokus

- **Jaringan dulu:** RouterOS, VLAN/trunk, DHCP snooping & rogue server, VPN, firewall/NAT, SNMP, MQTT/IoT.
- **Web dasar:** SSRF, IDOR, auth bypass, XSS — cukup untuk memvalidasi temuan pada aplikasi yang menyentuh jaringan.
- **Disiplin:** scope tertulis, bukti minimal, gate validasi, dan laporan yang bisa diaudit.
- **Bahasa:** Bahasa Indonesia, dengan ringkasan Inggris di setiap skill.

## Instalasi

**A — plugin Claude Code** (skill + slash command, ter-namespace `net-hunt-id:`):

```text
/plugin marketplace add Emil-02/net-hunt-id
/plugin install net-hunt-id@emil-02
```

**B — CLI `nh` + skill untuk semua harness:**

```bash
pipx install git+https://github.com/Emil-02/net-hunt-id
nh skills install --target all   # ~/.claude/skills, ~/.agents/skills, dan ~/.claude/commands
```

**C — dari clone, tanpa pip:**

```bash
git clone https://github.com/Emil-02/net-hunt-id && cd net-hunt-id
bash scripts/install.sh --target all
```

| Harness | Folder skill | Target |
| --- | --- | --- |
| Claude Code | `~/.claude/skills/` | `claude` (default) |
| OpenCode | membaca `~/.claude/skills/` dan `~/.agents/skills/` | `claude` / `agents` |
| Codex CLI | `~/.agents/skills/` | `agents` |

Slash command (`/nh-engage`, `/nh-scope-check`, `/nh-preflight`, `/nh-triage`, `/nh-report`) hanya untuk Claude Code. Skill dimuat otomatis berdasarkan topik — cukup jelaskan apa yang sedang diuji.

`nh init` membuat `CLAUDE.md` (Claude Code) dan `AGENTS.md` (Codex CLI, OpenCode) berisi aturan engagement. Agen menjalankan perintah lewat `bash -lc`, jadi pastikan `~/.local/bin` ada di PATH shell login bash agar `nh` bisa dipanggil langsung.

## Pemakaian cepat

```bash
nh init lab-router-01                       # folder engagement + templat
cd engagements/lab-router-01
nh scope show                               # aturan yang terbaca dari scope.md
nh scope check 192.168.88.1                 # IN-SCOPE / OUT-OF-SCOPE (exit 0/1)
nh scope check 192.168.88.0/25              # subnet harus tercakup penuh
nh check .                                  # preflight secret/file sensitif sebelum push
nh report findings/finding-01-winbox.md --lang id --output reports/winbox.md
nh skills list --category network           # katalog skill
```

Perilaku penting:

- **Scope fail-closed.** Out-of-scope menang, scope kosong menolak semuanya, subnet yang overlap dengan out-of-scope ditolak, dan baris out-of-scope yang tidak terbaca membuat semua aset ditolak sampai `scope.md` diperbaiki.
- **Preflight sadar git.** Di dalam repo, `nh check` hanya memindai file yang akan ter-commit (menghormati `.gitignore`), termasuk export RouterOS `.rsc` dan file tanpa ekstensi. Tandai contoh palsu dengan komentar `nh-allow-fake`.
- **Redaksi best-effort.** `nh report` menyamarkan header Authorization, cookie, JWT, token berformat dikenal, kredensial di URL, private key, community SNMP, PSK/secret perangkat, email, dan nomor telepon Indonesia. Tetap baca ulang manual.

## Struktur

```text
skills/<kategori>/<nama>/SKILL.md   # format Agent Skills; kategori: methodology, network, web
commands/*.md                       # slash command Claude Code
.claude-plugin/                     # manifest plugin + marketplace
src/nh/                             # CLI: scope, check, redact, engagement, skills
scripts/install.sh                  # pemasang dari clone
docs/skills.md                      # katalog (dibuat oleh `nh skills list --markdown`)
```

## Menulis skill baru

1. Buat `skills/<kategori>/<nama>/SKILL.md` dengan frontmatter `name` (sama dengan nama folder), `description` (apa + kapan dipakai), `license`, dan `metadata` (`author`, `category`, `version`).
2. Wajib ada bagian `## Pemeriksaan`, `## Bukti minimal`, `## Gate validasi`, dan `## English summary`. Sertakan juga kesalahan umum, perbaikan, dan sumber.
3. Utamakan pemeriksaan read-only; pengujian yang mengganggu hanya di lab.
4. Jalankan `nh skills lint`, `nh skills list --markdown > docs/skills.md`, dan `pytest`.

## Posisi dalam ekosistem saya

| Proyek | Hubungan |
| --- | --- |
| `flowguard` (private) | Sensor flow; hasil audit jaringan bisa jadi baseline alert |
| [`netsec-lab`](https://github.com/Emil-02/netsec-lab) | Visualisasi topologi untuk menjelaskan temuan |
| `iot-flow-ids-lab` (private) | Testbed GNS3 + tangkapan trafik untuk verifikasi |
| [`jaga`](https://github.com/Emil-02/jaga), [`leakboy`](https://github.com/Emil-02/leakboy), [`sensor`](https://github.com/Emil-02/sensor) | Preflight secret/PII sebelum apa pun di-commit |

## Kontribusi

Bantuan paling dibutuhkan: **menguji skill dengan agen AI** (terutama Claude Code) dan **menguji skill web** di aplikasi latihan lokal, lalu melaporkan hasilnya lewat template issue *Laporan uji skill*. Lihat [CONTRIBUTING.md](CONTRIBUTING.md) dan issue berlabel [`help wanted`](https://github.com/Emil-02/net-hunt-id/labels/help%20wanted).

## Izin & etika

Gunakan **hanya** pada aset yang kamu miliki atau punya izin tertulis. Tidak untuk target orang lain, tidak untuk eksploitasi tanpa izin, tidak untuk menyimpan kredensial korban. Baca [`SECURITY.md`](SECURITY.md).

## Lisensi

MIT untuk kode dan dokumen di repo ini. Lihat [`LICENSE`](LICENSE).

## English summary

A from-scratch, Indonesian-language skill bundle and CLI for authorized network-first bug hunting: RouterOS, VLAN, DHCP snooping, VPN, NAT, SNMP, IoT, plus basic web classes. Runs as plain `SKILL.md` files in Claude Code, OpenCode, and Codex CLI, ships as a Claude Code plugin, and includes `nh` for fail-closed scope checks, git-aware secret preflight, and best-effort report redaction. Inspired by Claude-BugHunter; no content copied.
