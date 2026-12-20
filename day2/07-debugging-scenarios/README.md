# 07 — Real-World Debugging Scenarios

Break it on purpose, then fix it. These are the incidents you will actually get paged for.

## Exit codes decoder
| Code | Meaning | Usual cause |
|------|---------|-------------|
| 0 | clean exit | a "server" that isn't long-running (CMD finishes) |
| 1 | app error | read the logs |
| 125 | docker run itself failed | bad flag, name conflict |
| 126 | not executable | missing `chmod +x`, wrong arch, noexec mount |
| 127 | command not found | typo, binary missing in slim/distroless image, CRLF in script shebang |
| 137 | 128+9 = SIGKILL | **OOMKilled**, or didn't stop within 10 s grace period |
| 139 | 128+11 = SIGSEGV | native crash, wrong arch / libc (musl vs glibc) |
| 143 | 128+15 = SIGTERM | graceful stop (good) |

## Scenarios (`./run-scenario.sh <n>`)

| # | Symptom | Root cause | Fix |
|---|---------|-----------|-----|
| 1 | `docker stop` takes 10 s, exit 137 | shell-form CMD → `/bin/sh` is PID 1 and doesn't forward SIGTERM | exec-form CMD, or `--init` / tini |
| 2 | container dies, `OOMKilled: true` | memory limit lower than working set | right-size limit, fix leak, check `docker stats` |
| 3 | `exec /entrypoint.sh: no such file or directory` but the file exists | Windows CRLF line endings in the shebang | `.gitattributes` `*.sh text eol=lf`, `dos2unix` |
| 4 | app can't reach `localhost:5432` DB | `localhost` inside a container is the container itself | use the service name (`db`) on a shared network |
| 5 | permission denied writing to a volume | non-root user vs root-owned bind mount | `chown` in the image, match uid, or use named volume |

## Debugging toolkit
```bash
docker ps -a                                 # includes dead containers + exit code
docker logs --tail 100 -f <c>
docker inspect <c> --format '{{json .State}}' | jq     # OOMKilled, ExitCode, Health
docker events --since 10m                    # die / oom / health_status events
docker stats                                 # live CPU / mem
docker exec -it <c> sh                       # if there's a shell...
docker debug <c>                             # ...or attach a toolbox to slim/distroless images
docker run --rm -it --network container:<c> nicolaka/netshoot   # tcpdump, dig, curl in its netns
docker run --rm -it --pid container:<c> alpine ps aux           # see its processes
docker system df / docker system prune       # disk full on the build agent (very common!)
```
K8s equivalents: `kubectl describe pod` (Last State: OOMKilled), `kubectl logs --previous`,
`kubectl debug -it <pod> --image=nicolaka/netshoot --target=<container>`.
