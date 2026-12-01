# Contoh engagement: lab-chr-01

Uji end-to-end `net-hunt-id` pada MikroTik CHR 7.16.1 yang berjalan terisolasi di QEMU. Semua isi folder ini sudah diredaksi; bukti mentah (`evidence/`) tidak ikut di-commit.

## Cara mengulang

```bash
# 1. Jalankan CHR (image asli tidak diubah; pakai overlay)
bash examples/lab-chr-01/run-chr.sh ~/chr-7.16.1.img .lab-runs/chr

# 2. Di terminal lain: masuk ke jaringan lab (tanpa internet, port VM ada di 127.0.0.1)
bash examples/lab-chr-01/run-chr.sh shell .lab-runs/chr
nh init lab-chr-01
cp examples/lab-chr-01/scope.md engagements/lab-chr-01/scope.md
cd engagements/lab-chr-01
nh scope check 127.0.0.1
nmap -Pn -sV -p 12222,18291,18728,18080,18021,18023,18729,18000 127.0.0.1 -oN evidence/nmap-tcp.txt
curl -u admin: http://127.0.0.1:18080/rest/system/resource
```

Secara default VM berjalan di *network namespace* tanpa root (`unshare`): tidak ada akses internet, port VM tidak terbuka di host, dan TCP maupun UDP (SNMP, DNS, IKE) bisa diuji dari `run-chr.sh shell`. Di dalam shell itu, `ssh` perlu `-F none` karena berkas config sistem terlihat dimiliki `nobody`. Mode lama (`ISOLATE=restrict`) membuka port langsung di 127.0.0.1 host, tetapi hanya TCP yang bekerja karena slirp membuang balasan UDP saat `restrict=on`.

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

## Uji lanjutan: `hunt-snmp`

| Langkah skill | Hasil di CHR 7.16.1 |
| --- | --- |
| `nmap --script snmp-info` di port non-standar | Script tidak berjalan; `-sV` biasa `open\|filtered`. Hanya `-sV --version-all` atau `snmpget` yang mengidentifikasi SNMP |
| Daftar community pendek | `public` menjawab; community salah **tidak dijawab** (diam, bukan error) |
| Baca sysDescr/sysName, ifDescr, ipAdEntAddr | Terbaca dengan `public` |
| Bukti RW (tulis ulang nilai sama) | Berhasil dengan community RW; `public` ditolak `readOnly` |
| SNMPv3 | `authPriv` berhasil; user tak dikenal dijawab `Unknown user name` |
| `/snmp community print detail` dan REST | **Menampilkan password SNMPv3 tanpa disamarkan** (`/export` menyembunyikannya) |
| Perbaikan | Community default tidak bisa dihapus (hanya disable); SHA-2 belum didukung, pakai SHA1+AES; `addresses=` membatasi sumber |

## Uji lanjutan: `hunt-firewall-nat`

Skenario: port forward lama `2000→22` ke router, lalu aturan drop yang ditulis untuk port publik `2000`.

| Langkah skill | Hasil di CHR 7.16.1 |
| --- | --- |
| Semua perintah review | Valid; IPv6 aktif dengan `forward: yes` dan filter IPv6 kosong |
| `nmap -sV` dari luar | SSH RouterOS teridentifikasi di balik port forward |
| `print stats` | Counter aturan drop `dst-port=2000` tetap **0**: filter melihat port setelah `dst-nat` |
| Perbaikan `connection-nat-state=dstnat` | SSH tidak lagi teridentifikasi; counter drop naik |


- `nh report`/`nh check` melewatkan `private-key` WireGuard yang dipecah dengan baris lanjutan `\` di `/export`.
- `nh check` belum membaca community SNMP di bawah header `/snmp community`.
- Redaksi belum menangani `Authorization:` di tengah kalimat, `community ... name=` di prosa, dan `curl -u user:pass`.
- Redaksi menyamarkan nama community di output `print` dan JSON REST, serta password SNMPv3 dari `print detail`; nilai `<...>` di dokumentasi tidak lagi dianggap secret.
- `run-chr.sh` kini memakai network namespace agar UDP bisa diuji tanpa membuka port di host.
- Skill `hunt-vpn-ipsec-wireguard` kini mewajibkan scan main, aggressive, dan IKEv2; menjelaskan `NO_PROPOSAL_CHOSEN`, `--sport=0` tanpa root, kebocoran kunci WireGuard lewat `print`, dan perbaikan IPsec/WireGuard yang sudah diuji.
- Skill `hunt-firewall-nat` kini mencakup urutan `dstnat` sebelum filter, pemeriksaan IPv6 RouterOS, dan blok perbaikan `connection-nat-state=dstnat` yang sudah diuji.
- Skill `hunt-snmp` kini mencakup batasan nmap di port non-standar, agen yang diam terhadap community salah, enumerasi user v3, kebocoran password v3 lewat `print detail`/REST, serta perbaikan yang sudah diuji.
- Skill `hunt-routeros` kini mencakup REST API, akun admin kosong di CHR, ketiadaan firewall/interface list default di CHR, community di `/export`, dan validasi port `open` di belakang NAT.

Berkas: [scope.md](scope.md), [notes.md](notes.md), [finding](findings/finding-01-default-mgmt-exposure.md), [laporan](laporan-id.md), [run-chr.sh](run-chr.sh).
