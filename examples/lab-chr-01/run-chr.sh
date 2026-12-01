#!/usr/bin/env bash
# Jalankan MikroTik CHR terisolasi untuk contoh lab-chr-01.
# Image asli tidak diubah: semua perubahan masuk ke overlay qcow2.
# Jaringan QEMU user-mode dengan restrict=on: VM tidak bisa menjangkau host
# maupun internet; hanya port yang diteruskan ke 127.0.0.1 yang terbuka.
#
# Pakai: bash run-chr.sh /path/ke/chr-7.16.1.img [folder-kerja]
set -euo pipefail

IMAGE="${1:?pakai: run-chr.sh <chr.img> [folder-kerja]}"
WORK="${2:-./.lab-runs/chr}"
mkdir -p "$WORK"
OVERLAY="$WORK/chr-overlay.qcow2"
[ -f "$OVERLAY" ] || qemu-img create -q -f qcow2 -F raw -b "$(realpath "$IMAGE")" "$OVERLAY"

KVM=()
[ -w /dev/kvm ] && KVM=(-enable-kvm)

FWD="hostfwd=tcp:127.0.0.1:12222-:22,hostfwd=tcp:127.0.0.1:18291-:8291"
FWD+=",hostfwd=tcp:127.0.0.1:18728-:8728,hostfwd=tcp:127.0.0.1:18729-:8729"
FWD+=",hostfwd=tcp:127.0.0.1:18080-:80,hostfwd=tcp:127.0.0.1:18021-:21"
FWD+=",hostfwd=tcp:127.0.0.1:18023-:23,hostfwd=tcp:127.0.0.1:18000-:2000"
FWD+=",hostfwd=udp:127.0.0.1:18161-:161,hostfwd=udp:127.0.0.1:18053-:53"

echo "Konsol serial: socat - UNIX-CONNECT:$WORK/serial.sock   (login admin, password kosong)"
exec qemu-system-x86_64 "${KVM[@]}" -m 256 -smp 1 -display none \
  -drive "file=$OVERLAY,if=virtio,format=qcow2" \
  -netdev "user,id=n0,restrict=on,$FWD" -device virtio-net-pci,netdev=n0 \
  -serial "unix:$WORK/serial.sock,server,nowait" -pidfile "$WORK/qemu.pid"
