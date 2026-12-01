# Lab L2: VLAN dan DHCP dengan MikroTik CHR

Topologi multi-perangkat tanpa root untuk menguji skill `hunt-vlan-trunk`, `hunt-dhcp-snooping`, dan `hunt-mqtt-iot`. CHR berperan sebagai switch/router, sedangkan klien adalah *network namespace* Linux. Semua berjalan di user namespace tanpa akses internet, dan image CHR asli tidak diubah (overlay qcow2).

```text
pc10  ── ether2 (akses VLAN10) ┐
rogue ── ether4 (akses VLAN10) ├─ CHR bridge1 (vlan10 10.10.0.1/24, vlan20 10.20.0.1/24)
iot20 ── ether3 (akses VLAN20) ┘
```

## Cara menjalankan

```bash
bash examples/lab-l2/lab.sh up ~/chr-7.16.1.img .lab-runs/l2        # terminal 1 (foreground)
bash examples/lab-l2/lab.sh setup .lab-runs/l2                      # muat chr-setup.rsc
bash examples/lab-l2/lab.sh exec pc10 .lab-runs/l2 -- ip -br addr    # perintah di node
bash examples/lab-l2/lab.sh ros .lab-runs/l2 -- '/interface bridge port print'
bash examples/lab-l2/lab.sh down .lab-runs/l2
```

Butuh `qemu-system-x86_64`, `unshare`/`nsenter` (util-linux), `iproute2`, dan akses ke `/dev/net/tun`. Klien DHCP: `busybox udhcpc`.

Catatan di dalam namespace:

- `ssh` perlu `-F none` (berkas config sistem terlihat dimiliki `nobody`); `lab.sh ros` sudah menanganinya.
- `/sys/class/net/*` milik host; baca MAC dengan `ip -br link`.
- dnsmasq perlu `--user=root --group=` agar tidak gagal mengganti group-id.

## Hasil uji `hunt-vlan-trunk` (CHR 7.16.1)

Uji dari port akses `rogue` (VLAN10): buat sub-interface bertag VLAN20, minta DHCP, dan rekam di `iot20` (sisi tujuan).

| Kondisi port `ether4` | Frame tiba di VLAN20 | Lease / ARP VLAN20 |
| --- | --- | --- |
| Default (`ingress-filtering=yes`, `frame-types=admit-all`) | Tidak | Tidak |
| `ingress-filtering=no` | **Ya** (5 frame terekam) | Tidak |
| Port ikut `tagged` di VLAN20 | **Ya** | **Ya**: lease 10.20.0.x dan balasan ARP dari host VLAN20 |
| Perbaikan `frame-types=admit-only-untagged-and-priority-tagged` | Tidak (kedua kasus di atas) | Tidak; DHCP klien normal tetap jalan |

Routing antar-VLAN: tanpa firewall, `pc10` (VLAN10) bisa menjangkau port layanan di `iot20` (VLAN20). Setelah firewall default-deny dari skill diterapkan, port itu `filtered` dan counter aturan drop naik, sementara gateway sendiri tetap terjangkau.

## Hasil uji `hunt-dhcp-snooping`

- Langkah inventaris (`nmap --script broadcast-dhcp-discover`) menampilkan **dua** `Server Identifier` di VLAN10 ketika ada server DHCP kedua di port akses, lengkap dengan gateway dan DNS yang ditawarkan masing-masing. Script butuh alamat IP di interface.
- Lease klien tetap dari server resmi (tercepat), sehingga satu lease normal bukan bukti tidak ada server lain.

| Kondisi | Server terlihat | DHCP klien VLAN10/VLAN20 |
| --- | --- | --- |
| Snooping mati | 2 | Normal |
| `dhcp-snooping=yes`, semua port akses untrusted | **1** (server kedua tidak menerima DISCOVER sama sekali) | Normal |
| Port server kedua keliru di-set `trusted=yes` | 2 | Normal |
| `/ip dhcp-server alert` (setelah `disabled=no`) | Log: `discovered unknown dhcp server, mac ..., ip 10.10.0.66` | — |

## Hasil uji `hunt-mqtt-iot`

Broker Mosquitto 2.1.2 di `iot20` (VLAN20), diuji dari `pc10` (VLAN10) tanpa firewall antar-VLAN.

| Langkah | Konfigurasi lemah (`allow_anonymous true`) | Setelah perbaikan dari skill |
| --- | --- | --- |
| `nmap -sV` | `mosquitto version 2.1.2` | — |
| `$SYS/broker/version` anonim | Terbaca | Ditolak |
| `#` anonim (`-C 20 -W 5`) | Topik *retained* terlihat, termasuk topik perintah | Ditolak |
| `nmap --script mqtt-subscribe` | Menampilkan **payload** tiap topik | — |
| Akun A baca/tulis topik akun B | — | Ditolak, tanpa pesan error (diam) |
| Password salah | — | Ditolak |

Catatan lab: jalankan nmap dengan `-n` di dalam namespace; tanpa itu nmap menunggu resolver DNS host yang tidak terjangkau.
