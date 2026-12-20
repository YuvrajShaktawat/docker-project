#!/usr/bin/env bash
# Show cgroup v2 memory limits + the OOM killer, the same thing `docker run --memory` does.
# Run on Linux/WSL2 with cgroup v2:  sudo ./cgroup-demo.sh
set -euo pipefail

CG=/sys/fs/cgroup/demo-$$
[[ -f /sys/fs/cgroup/cgroup.controllers ]] || { echo "cgroup v2 not mounted"; exit 1; }
[[ $EUID -eq 0 ]] || { echo "run with sudo"; exit 1; }

echo "+memory +pids" > /sys/fs/cgroup/cgroup.subtree_control 2>/dev/null || true
mkdir "$CG"
trap 'rmdir "$CG" 2>/dev/null || true' EXIT

echo $((50 * 1024 * 1024)) > "$CG/memory.max"   # 50 MB
echo 0                     > "$CG/memory.swap.max" 2>/dev/null || true
echo 20                    > "$CG/pids.max"

echo "Limits: memory.max=$(cat $CG/memory.max) pids.max=$(cat $CG/pids.max)"
echo "Starting a process that tries to allocate 200 MB inside the cgroup..."

# Move a subshell into the cgroup, then try to eat memory.
bash -c "echo \$\$ > $CG/cgroup.procs; python3 -c 'b = bytearray(200*1024*1024); print(\"survived?!\")'" \
  && echo "unexpected: not killed" \
  || echo "Killed with exit code $? -> 137 = 128 + SIGKILL(9). This is what 'OOMKilled' means in Docker/K8s."

echo "memory.events:"; cat "$CG/memory.events"
