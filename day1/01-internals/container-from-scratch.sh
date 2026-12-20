#!/usr/bin/env bash
# Build a "container" with no Docker: Alpine rootfs + namespaces + chroot.
# Run on Linux/WSL2:  sudo ./container-from-scratch.sh
set -euo pipefail

ROOTFS=${ROOTFS:-/tmp/mini-container/rootfs}
ALPINE_URL=${ALPINE_URL:-https://dl-cdn.alpinelinux.org/alpine/v3.20/releases/x86_64/alpine-minirootfs-3.20.3-x86_64.tar.gz}

if [[ $EUID -ne 0 ]]; then echo "run with sudo"; exit 1; fi

if [[ ! -x "$ROOTFS/bin/sh" ]]; then
  echo "[1/3] Downloading Alpine minirootfs (this is all an 'image' really is: a tarball)"
  mkdir -p "$ROOTFS"
  curl -fsSL "$ALPINE_URL" | tar -xz -C "$ROOTFS"
fi

echo "[2/3] Creating new PID, mount, UTS, IPC and network namespaces"
echo "[3/3] chroot into the rootfs and mount a fresh /proc"
echo "      Try: ps aux   hostname   ip a   ls /   exit"
echo

# --fork + --pid  => our shell becomes PID 1 in a new PID namespace
# --mount-proc    => /proc shows only processes in this namespace
# --net           => empty network namespace (only loopback, and it's down)
exec unshare --pid --fork --mount --uts --ipc --net --mount-proc="$ROOTFS/proc" \
  chroot "$ROOTFS" /bin/sh -c 'hostname mini-container; export PS1="[mini-container] # "; exec /bin/sh'
