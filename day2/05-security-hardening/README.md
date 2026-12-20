# 05 — Runtime Security Hardening

Defense in depth: assume the app *will* be compromised, then limit what an attacker can do.

## The hardening checklist (memorize this)

| Control | Flag / Compose key | Stops |
|---------|--------------------|-------|
| Non-root user | `--user 10001` / `USER` | root-in-container → root-on-host escapes |
| Drop all capabilities | `--cap-drop ALL` (+ add back only what's needed) | raw sockets, mounting, chown, etc. |
| No privilege escalation | `--security-opt no-new-privileges` | setuid binaries (sudo, su) |
| Read-only root FS | `--read-only` + `--tmpfs /tmp` | dropping malware, modifying binaries |
| Resource limits | `--memory 256m --cpus 0.5 --pids-limit 100` | DoS, fork bombs, noisy neighbors |
| Seccomp profile | default is on; never `--security-opt seccomp=unconfined` | ~44 dangerous syscalls blocked |
| Never `--privileged` | — | it disables almost everything above |
| Never mount the Docker socket | no `-v /var/run/docker.sock:...` | socket = root on the host |
| Rootless Docker / userns-remap | daemon config | even container root maps to an unprivileged host uid |
| Secrets via files, not env | `secrets:` in Compose, K8s Secrets/CSI | `docker inspect` and `/proc/*/environ` leaks |

## Lab

```bash
./run-hardened.sh            # side-by-side: default vs hardened container, then attack attempts
docker compose -f compose.hardened.yaml up -d
docker compose -f compose.hardened.yaml exec app sh -c 'touch /etc/pwned'   # Read-only file system
```

### Show the Docker socket danger (only on a throwaway VM!)
```bash
docker run --rm -it -v /var/run/docker.sock:/var/run/docker.sock docker:cli \
  docker run --rm -it --privileged --pid=host alpine nsenter -t 1 -m -u -n -i sh
# You are now root on the host. This is why CI runners with socket mounts are a classic finding.
```

## Map to Kubernetes (you'll be asked this)
Everything above is a field in `securityContext`: `runAsNonRoot`, `runAsUser`,
`allowPrivilegeEscalation: false`, `readOnlyRootFilesystem: true`, `capabilities.drop: [ALL]`,
`seccompProfile.type: RuntimeDefault`. Enforce cluster-wide with **Pod Security Admission
(restricted)** or Kyverno/OPA Gatekeeper policies.
