#!/usr/bin/env bash
# Lab L2 tanpa root: MikroTik CHR sebagai switch/router + node Linux (network namespace).
#
#   pc10  ── ether2 (akses VLAN10) ┐
#   rogue ── ether4 (akses VLAN10) ├─ CHR bridge1 (vlan10 10.10.0.1/24, vlan20 10.20.0.1/24)
#   iot20 ── ether3 (akses VLAN20) ┘
#
# Semua berjalan di user+network namespace (unshare) tanpa akses internet. Image CHR
# asli tidak diubah (overlay qcow2). Manajemen CHR: ssh admin@127.0.0.1 -p 12222 dari node "lab".
#
# Pakai:
#   bash lab.sh up <chr.img> [folder-kerja]          # foreground; Ctrl+C untuk berhenti
#   bash lab.sh exec <lab|pc10|rogue|iot20> [folder] -- <perintah...>
#   bash lab.sh ros [folder] -- '<perintah RouterOS>' # jalankan perintah di CHR lewat SSH
#   bash lab.sh setup [folder]                        # muat konfigurasi awal (chr-setup.rsc)
#   bash lab.sh down [folder]
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
NODES=(pc10 iot20 rogue)
declare -A PORT=([pc10]=2 [iot20]=3 [rogue]=4)

workdir() { local w="${1:-./.lab-runs/l2}"; mkdir -p "$w"; realpath "$w"; }

node_exec() {
  local work="$1" node="$2"; shift 2
  local pid
  pid="$(cat "$work/$node.pid" 2>/dev/null || true)"
  if [ -z "$pid" ] || ! kill -0 "$pid" 2>/dev/null; then
    echo "error: node $node tidak berjalan ($work/$node.pid)" >&2
    exit 2
  fi
  exec nsenter -t "$pid" -U -n --preserve-credentials -- "$@"
}

inner() {
  # Berjalan sebagai "root" di user namespace baru dengan network namespace kosong.
  local work="$1"
  ip link set lo up
  echo $$ >"$work/lab.pid"
  local qemu_nics=()
  for node in "${NODES[@]}"; do
    local n="${PORT[$node]}"
    unshare --net sh -c 'ip link set lo up; exec sleep infinity' &
    echo $! >"$work/$node.pid"
    sleep 0.2
    ip tuntap add dev "tap$n" mode tap
    ip link add "br$n" type bridge
    ip link set "br$n" type bridge stp_state 0 forward_delay 0
    ip link add "c$n" type veth peer name "n$n"
    ip link set "tap$n" master "br$n"
    ip link set "c$n" master "br$n"
    ip link set "n$n" netns "$(cat "$work/$node.pid")"
    nsenter -t "$(cat "$work/$node.pid")" -n sh -c "ip link set n$n name eth0 && ip link set eth0 up"
    for dev in "tap$n" "br$n" "c$n"; do ip link set "$dev" up; done
    qemu_nics+=(-netdev "tap,id=t$n,ifname=tap$n,script=no,downscript=no" -device "virtio-net-pci,netdev=t$n")
  done
  local kvm=()
  [ -w /dev/kvm ] && kvm=(-enable-kvm)
  local node_pids
  node_pids="$(cat "$work"/{pc10,iot20,rogue}.pid | tr '\n' ' ')"
  # Ekspansi sekarang: saat EXIT, variabel lokal fungsi ini sudah tidak ada.
  # shellcheck disable=SC2064
  trap "kill $node_pids 2>/dev/null || true" EXIT INT TERM
  qemu-system-x86_64 "${kvm[@]}" -m 256 -smp 1 -display none \
    -drive "file=$work/chr-overlay.qcow2,if=virtio,format=qcow2" \
    -netdev "user,id=n0,hostfwd=tcp:127.0.0.1:12222-:22,hostfwd=tcp:127.0.0.1:18080-:80" \
    -device virtio-net-pci,netdev=n0 "${qemu_nics[@]}" \
    -serial "unix:$work/serial.sock,server,nowait" -pidfile "$work/qemu.pid"
}

# Argumen opsional [folder] diikuti "--" lalu perintah.
split_args() {
  WORK_ARG=""
  if [ "${1:-}" != "--" ] && [ -n "${1:-}" ]; then WORK_ARG="$1"; shift; fi
  [ "${1:-}" = "--" ] && shift
  REST=("$@")
}

cmd="${1:-}"
shift || true
case "$cmd" in
  up)
    image="${1:?pakai: lab.sh up <chr.img> [folder-kerja]}"
    work="$(workdir "${2:-}")"
    [ -f "$work/chr-overlay.qcow2" ] || qemu-img create -q -f qcow2 -F raw -b "$(realpath "$image")" "$work/chr-overlay.qcow2"
    echo "Lab L2 di $work. Node: lab ${NODES[*]}"
    exec unshare --user --map-root-user --net --fork -- bash "$0" _inner "$work"
    ;;
  _inner) inner "$@" ;;
  exec)
    node="${1:?node: lab|pc10|iot20|rogue}"
    shift
    split_args "$@"
    work="$(workdir "$WORK_ARG")"
    [ ${#REST[@]} -eq 0 ] && REST=(bash)
    node_exec "$work" "$node" "${REST[@]}"
    ;;
  ros)
    split_args "$@"
    work="$(workdir "$WORK_ARG")"
    printf '#!/bin/sh\necho "${LAB_ROS_PASSWORD:-}"\n' >"$work/askpass"
    chmod 700 "$work/askpass"
    export SSH_ASKPASS="$work/askpass" SSH_ASKPASS_REQUIRE=force
    node_exec "$work" lab setsid -w ssh -F none -p 12222 -o StrictHostKeyChecking=no \
      -o UserKnownHostsFile=/dev/null -o LogLevel=ERROR admin@127.0.0.1 "${REST[*]}"
    ;;
  setup)
    work="$(workdir "${1:-}")"
    bash "$0" ros "$work" -- "$(grep -v '^#' "$HERE/chr-setup.rsc" | tr '\n' ';')"
    ;;
  down)
    work="$(workdir "${1:-}")"
    for f in qemu pc10 iot20 rogue; do
      pid="$(cat "$work/$f.pid" 2>/dev/null || true)"
      [ -n "$pid" ] && kill "$pid" 2>/dev/null || true
    done
    ;;
  *)
    sed -n '2,17p' "$0"
    exit 2
    ;;
esac
