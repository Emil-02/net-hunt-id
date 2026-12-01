# Scope — lab-chr-01

> Lab milik sendiri: MikroTik CHR 7.16.1 di QEMU (user-mode, `restrict=on`), port diteruskan ke 127.0.0.1.
> Satu aset per baris (host, IP, CIDR, `*.domain`), keterangan setelahnya. Out-of-scope selalu menang, jadi jangan menulis "semua kecuali X".

## In scope

- 127.0.0.1 — port forward ke CHR lab (12222=ssh, 18291=winbox, 18728=api, 18729=api-ssl, 18080=www, 18021=ftp, 18023=telnet, 18000=btest, 18161/udp=snmp, 18053/udp=dns)

## Out of scope

- 10.0.0.0/8 — jaringan lain
- 192.168.0.0/16 — LAN rumah

## Catatan / fokus

- Audit konfigurasi default CHR; tanpa DoS.
