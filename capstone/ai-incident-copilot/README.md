# AI Incident Copilot

Paste container / Kubernetes logs → get root cause, evidence, fix, and prevention steps.
Built as the capstone of the 2-day Docker lab to show **containers + DevSecOps + AI** in one service.

```
logs ──> [1] secret redaction ──> [2] rule engine (OOM, CrashLoop, ImagePull, arch, CRLF...) ──> [3] Claude ──> Markdown report
              (nothing sensitive       (instant, free, works offline)                       (optional depth)
               leaves the cluster)
```

## Why it's interesting (talking points)
- **Security first:** secrets (AWS keys, tokens, JWTs, DB URLs, private keys) are redacted *before* the LLM call; counts are exported as Prometheus metrics.
- **Graceful degradation:** no API key, rate limit, or outage → still returns deterministic findings.
- **Hardened image:** multi-stage, venv, non-root uid 10001, healthcheck, runs with read-only FS + `cap_drop: ALL`.
- **Supply chain:** CI runs tests in a Dockerfile stage, Hadolint, Trivy (misconfig, secrets, CVE gate), CycloneDX SBOM, multi-arch push to GHCR with provenance, **keyless Cosign signing + verification**.
- **Observability:** `/metrics` with request, latency, and redaction counters.

## Run it

```bash
cp .env.example .env              # optional: add ANTHROPIC_API_KEY
docker compose up --build -d
curl -s localhost:8000/healthz

# Rule engine only
curl -s localhost:8000/diagnose -H 'content-type: application/json' \
  -d "$(jq -Rs '{logs: ., use_llm: false}' samples/oomkilled.txt)" | jq

# With Claude
curl -s localhost:8000/diagnose -H 'content-type: application/json' \
  -d "$(jq -Rs '{logs: ., context: "EKS 1.31, after deploy v2.3"}' samples/oomkilled.txt)" | jq -r .analysis
```
Notice the sample contains a DB password; the response shows `"redactions": {"URL_CREDENTIALS": 1}`.

Tests: `docker build --target test .` (or `pip install -r requirements-dev.txt && pytest`).

## Config
| Env | Default | |
|-----|---------|--|
| `ANTHROPIC_API_KEY` | — | unset = rule engine only |
| `CLAUDE_MODEL` | `claude-opus-5-5` | |
| `CLAUDE_EFFORT` | `low` | `low` / `medium` / `high` |

Server-side refusal fallback is enabled (`fallbacks: "default"`), so a declined request is retried on a fallback model automatically.

## Roadmap (good next commits)
- [ ] Helm chart + deploy to kind/minikube with a `restricted` Pod Security profile
- [ ] Kyverno policy that only admits images signed by this repo's workflow
- [ ] `kubectl` plugin: `kubectl copilot <pod>` → collects describe + logs --previous and calls the API
- [ ] Expose as an **MCP server** so Claude Code / other agents can call `diagnose` as a tool
- [ ] Slack/Teams alert hook: Alertmanager webhook → diagnosis posted to the incident channel
