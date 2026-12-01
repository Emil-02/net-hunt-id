# Lab L2: VLAN dan DHCP dengan MikroTik CHR

Topologi multi-perangkat tanpa root untuk menguji skill `hunt-vlan-trunk` dan `hunt-dhcp-snooping`. CHR berperan sebagai switch/router, sedangkan klien adalah *network namespace* Linux. Semua berjalan di user namespace tanpa akses internet, dan image CHR asli tidak diubah (overlay qcow2).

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

## Hasil uji `hunt-dhcp-snooping` (sebagian)

- Langkah inventaris (`nmap --script broadcast-dhcp-discover`) menampilkan **dua** `Server Identifier` di VLAN10 ketika ada server DHCP kedua di port akses, lengkap dengan gateway dan DNS yang ditawarkan masing-masing.
- Script butuh alamat IP di interface.
- Lease klien selalu dari server resmi (tercepat), sehingga satu lease normal bukan bukti tidak ada server lain.

Belum diuji: pengaktifan `dhcp-snooping` + port trusted di CHR dan efeknya pada tawaran dari port untrusted, serta skill `hunt-mqtt-iot`.
