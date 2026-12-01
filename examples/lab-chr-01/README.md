# Contoh engagement: lab-chr-01

Uji end-to-end `net-hunt-id` pada MikroTik CHR 7.16.1 yang berjalan terisolasi di QEMU. Semua isi folder ini sudah diredaksi; bukti mentah (`evidence/`) tidak ikut di-commit.

## Cara mengulang

```bash
# 1. Jalankan CHR (image asli tidak diubah; pakai overlay)
bash examples/lab-chr-01/run-chr.sh ~/chr-7.16.1.img

# 2. Di terminal lain
nh init lab-chr-01
cp examples/lab-chr-01/scope.md engagements/lab-chr-01/scope.md
cd engagements/lab-chr-01
nh scope check 127.0.0.1
nmap -Pn -sV -p 12222,18291,18728,18080,18021,18023,18729,18000 127.0.0.1 -oN evidence/nmap-tcp.txt
curl -u admin: http://127.0.0.1:18080/rest/system/resource
```

Lalu ikuti skill `hunt-routeros`: review konfigurasi read-only, tulis temuan di `findings/`, terapkan blok perbaikan, ulangi scan, dan buat laporan dengan `nh report`.

## Hasil

| Langkah | Hasil |
| --- | --- |
| `nh scope check` | IN-SCOPE untuk 127.0.0.1; aturan "semua kecuali" ditolak fail-closed |
| Scan awal | 8 layanan manajemen teridentifikasi, tanpa firewall input |
| Review konfigurasi | `admin` tanpa password, REST API aktif lewat `www`, MAC server `all`, community `public` `::/0` |
| Perbaikan dari skill | Semua perintah berhasil di 7.16.1 |
| Scan ulang | Hanya SSH manajemen yang teridentifikasi; REST API timeout |
| `nh report` | Draf [laporan-id.md](laporan-id.md) |

## Yang diperbaiki di repo berkat lab ini

- `nh report`/`nh check` melewatkan `private-key` WireGuard yang dipecah dengan baris lanjutan `\` di `/export`.
- `nh check` belum membaca community SNMP di bawah header `/snmp community`.
- Redaksi belum menangani `Authorization:` di tengah kalimat, `community ... name=` di prosa, dan `curl -u user:pass`.
- Skill `hunt-routeros` kini mencakup REST API, akun admin kosong di CHR, ketiadaan firewall/interface list default di CHR, community di `/export`, dan validasi port `open` di belakang NAT.

Berkas: [scope.md](scope.md), [notes.md](notes.md), [finding](findings/finding-01-default-mgmt-exposure.md), [laporan](laporan-id.md), [run-chr.sh](run-chr.sh).
