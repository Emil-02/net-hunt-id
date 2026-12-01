#!/usr/bin/env bash
# Jalankan MikroTik CHR terisolasi untuk contoh lab-chr-01.
# Image asli tidak diubah: semua perubahan masuk ke overlay qcow2.
#
# Pakai:
#   bash run-chr.sh <chr.img> [folder-kerja]     # jalankan VM (foreground)
#   bash run-chr.sh shell [folder-kerja]         # shell di jaringan lab (mode netns)
#
# Mode isolasi (ISOLATE=...):
#   netns    (default) QEMU berjalan di network namespace tanpa akses keluar
#            (unshare, tanpa root). TCP dan UDP (SNMP, DNS, IKE) diteruskan ke
#            127.0.0.1 di dalam namespace; jalankan alat uji lewat `run-chr.sh shell`.
#   restrict QEMU `restrict=on`, port langsung terbuka di 127.0.0.1 host.
#            Hanya TCP yang bekerja: slirp membuang balasan UDP dari guest.
#
# Port tambahan: EXTRA_FWD="hostfwd=udp:127.0.0.1:18500-:500" bash run-chr.sh ...
set -euo pipefail

if [ "${1:-}" = "shell" ]; then
  WORK="${2:-./.lab-runs/chr}"
  PID="$(cat "$WORK/qemu.pid" 2>/dev/null || true)"
  if [ -z "$PID" ] || ! kill -0 "$PID" 2>/dev/null; then
    echo "error: VM tidak berjalan (pidfile $WORK/qemu.pid)" >&2
    exit 2
  fi
  shift $(($# < 2 ? $# : 2))
  exec nsenter -t "$PID" -U -n --preserve-credentials -- "${@:-${SHELL:-bash}}"
fi

IMAGE="${1:?pakai: run-chr.sh <chr.img> [folder-kerja] | run-chr.sh shell [folder-kerja]}"
WORK="${2:-./.lab-runs/chr}"
ISOLATE="${ISOLATE:-netns}"
mkdir -p "$WORK"
WORK="$(realpath "$WORK")"
OVERLAY="$WORK/chr-overlay.qcow2"
[ -f "$OVERLAY" ] || qemu-img create -q -f qcow2 -F raw -b "$(realpath "$IMAGE")" "$OVERLAY"

KVM=()
[ -w /dev/kvm ] && KVM=(-enable-kvm)

FWD="hostfwd=tcp:127.0.0.1:12222-:22,hostfwd=tcp:127.0.0.1:18291-:8291"
FWD+=",hostfwd=tcp:127.0.0.1:18728-:8728,hostfwd=tcp:127.0.0.1:18729-:8729"
FWD+=",hostfwd=tcp:127.0.0.1:18080-:80,hostfwd=tcp:127.0.0.1:18021-:21"
FWD+=",hostfwd=tcp:127.0.0.1:18023-:23,hostfwd=tcp:127.0.0.1:18000-:2000"
FWD+=",hostfwd=udp:127.0.0.1:18161-:161,hostfwd=udp:127.0.0.1:18053-:53"
[ -n "${EXTRA_FWD:-}" ] && FWD+=",${EXTRA_FWD}"

case "$ISOLATE" in
  netns) RESTRICT=off ;;
  restrict) RESTRICT=on ;;
  *) echo "error: ISOLATE harus netns atau restrict" >&2; exit 2 ;;
esac

QEMU=(qemu-system-x86_64 "${KVM[@]}" -m 256 -smp 1 -display none
  -drive "file=$OVERLAY,if=virtio,format=qcow2"
  -netdev "user,id=n0,restrict=$RESTRICT,$FWD" -device virtio-net-pci,netdev=n0
  -serial "unix:$WORK/serial.sock,server,nowait" -pidfile "$WORK/qemu.pid")

echo "Konsol serial : socat - UNIX-CONNECT:$WORK/serial.sock   (login admin, password kosong)"
if [ "$ISOLATE" = netns ]; then
  echo "Shell lab     : bash $0 shell $WORK   (port VM ada di 127.0.0.1 di dalam shell ini)"
  exec unshare --user --map-root-user --net -- sh -c 'ip link set lo up && exec "$@"' sh "${QEMU[@]}"
fi
exec "${QEMU[@]}"
