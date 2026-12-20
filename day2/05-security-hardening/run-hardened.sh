#!/usr/bin/env bash
# Compare a default container with a hardened one by attempting common post-exploitation actions.
set -uo pipefail

IMG=alpine:3.20
ATTACKS='
echo "--- whoami: $(id)";
touch /bin/backdoor 2>/dev/null && echo "[FAIL] wrote to /bin" || echo "[OK]   cannot write to /bin";
chown nobody /etc/hostname 2>/dev/null && echo "[FAIL] chown allowed (CAP_CHOWN)" || echo "[OK]   chown denied";
ping -c1 -W1 127.0.0.1 >/dev/null 2>&1 && echo "[FAIL] raw sockets (CAP_NET_RAW)" || echo "[OK]   raw sockets denied";
(for i in $(seq 1 200); do sleep 5 & done) 2>/dev/null; echo "      spawned procs: $(ls /proc | grep -c "^[0-9]")";
grep -E "CapEff|NoNewPrivs|Seccomp:" /proc/self/status
'

echo "================ DEFAULT container ================"
docker run --rm "$IMG" sh -c "$ATTACKS"

echo
echo "================ HARDENED container ================"
docker run --rm \
  --user 10001:10001 \
  --cap-drop ALL \
  --security-opt no-new-privileges \
  --read-only --tmpfs /tmp:rw,noexec,nosuid,size=16m \
  --memory 128m --cpus 0.5 --pids-limit 50 \
  "$IMG" sh -c "$ATTACKS"

echo
echo "CapEff 0000000000000000 = zero capabilities. NoNewPrivs 1 = setuid can't escalate. Seccomp 2 = filter active."
