"""Deterministic first pass: cheap, instant, explainable. The LLM only adds depth on top."""
import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Finding:
    id: str
    title: str
    likely_cause: str
    fix: str


_RULES: list[tuple[re.Pattern[str], Finding]] = [
    (re.compile(r"OOMKilled|exit code:? ?137|Exit Code:\s*137|Out of memory", re.I),
     Finding("OOM", "Container killed for exceeding memory (exit 137)",
             "Working set exceeds the memory limit, or a leak.",
             "Check `docker stats`/`kubectl top`, raise the limit or fix the leak; for JVM/Node set heap below the limit.")),
    (re.compile(r"CrashLoopBackOff", re.I),
     Finding("CRASHLOOP", "Pod in CrashLoopBackOff",
             "Process exits right after start: bad config, missing env/secret, failing dependency.",
             "`kubectl logs --previous <pod>` and `kubectl describe pod <pod>`; check probes and env.")),
    (re.compile(r"ImagePullBackOff|ErrImagePull|manifest unknown|pull access denied", re.I),
     Finding("IMAGE_PULL", "Image cannot be pulled",
             "Wrong tag/digest, private registry without imagePullSecret, or registry rate limit.",
             "Verify the tag exists, add imagePullSecrets / IRSA for ECR, mirror Docker Hub images.")),
    (re.compile(r"exec format error", re.I),
     Finding("ARCH", "Wrong CPU architecture",
             "amd64 image on an arm64 node (or the reverse).",
             "Build multi-arch with `docker buildx --platform linux/amd64,linux/arm64`.")),
    (re.compile(r"/bin/sh\^M|\r: not found|no such file or directory.*entrypoint", re.I),
     Finding("CRLF", "Entrypoint script has Windows line endings",
             "CRLF in the shebang makes the interpreter '/bin/sh\\r'.",
             "Add `*.sh text eol=lf` to .gitattributes and run dos2unix.")),
    (re.compile(r"permission denied", re.I),
     Finding("PERMS", "Permission denied",
             "Non-root user writing to a root-owned path or volume, or read-only root FS.",
             "chown the path in the image, use a writable tmpfs/volume, or match the uid (fsGroup in K8s).")),
    (re.compile(r"connection refused.*(localhost|127\.0\.0\.1)", re.I),
     Finding("LOCALHOST", "Connecting to localhost inside a container",
             "localhost is the container itself, not the host or another service.",
             "Use the service/DNS name (e.g. `db:5432`) on a shared network.")),
    (re.compile(r"no space left on device", re.I),
     Finding("DISK", "Disk full", "Image/build cache or logs filled the node/agent disk.",
             "`docker system df`, `docker system prune`, set log rotation (max-size) in daemon.json.")),
]


def analyze(text: str) -> list[Finding]:
    return [finding for pattern, finding in _RULES if pattern.search(text)]
