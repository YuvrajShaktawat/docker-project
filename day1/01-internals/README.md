# 01 — Container Internals: a container is just a process

**Core idea:** Docker does not "virtualize". A container is a normal Linux process that the kernel
restricts in three ways:

| Mechanism | Controls | Example |
|-----------|----------|---------|
| **Namespaces** | what the process can *see* | own PID tree, hostname, network stack, mounts, users |
| **cgroups (v2)** | what it can *use* | max 256 MB RAM, 0.5 CPU, 100 PIDs |
| **Root filesystem** (`pivot_root`/`chroot` + OverlayFS) | what files it has | an Alpine userland on an Ubuntu host |

Plus security layers on top: **capabilities**, **seccomp**, **AppArmor/SELinux**.

## The 7 namespaces you should name in an interview

`pid` · `net` · `mnt` · `uts` (hostname) · `ipc` · `user` · `cgroup` (+ `time` on newer kernels)

## The stack when you type `docker run`

```
docker CLI ──REST──> dockerd ──gRPC──> containerd ──> containerd-shim ──> runc ──> your process
                                         (image mgmt,     (keeps container     (creates namespaces,
                                          snapshots)       alive if dockerd     cgroups, then execs
                                                           restarts)            and exits)
```
Kubernetes skips dockerd entirely: kubelet → CRI → containerd → runc. **That is why "Docker was removed
from Kubernetes" did not break your images** — images are an OCI standard.

## Lab (Linux / WSL2, needs sudo)

```bash
sudo ./container-from-scratch.sh     # builds a mini container with unshare + chroot
sudo ./cgroup-demo.sh                # caps memory via cgroup v2 and watches the OOM killer
```

Then prove it with real Docker:
```bash
docker run -d --name sleeper alpine sleep 1000
PID=$(docker inspect -f '{{.State.Pid}}' sleeper)
sudo ls -l /proc/$PID/ns            # the namespaces Docker created
ps -ef | grep "sleep 1000"          # it's just a process on the host!
cat /sys/fs/cgroup/system.slice/docker-$(docker inspect -f '{{.Id}}' sleeper).scope/memory.max
docker rm -f sleeper
```

## Check yourself
- Why can a container see only its own processes, but the host can see all of them?
- What's the difference between a VM and a container in terms of the kernel?
- Why is running as root inside a container dangerous *without* user namespaces?
