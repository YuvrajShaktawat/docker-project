# AI projects for a DevOps / Platform / Cloud engineer (2027-ready)

Pick **one** to go deep on after the capstone. Each extends what you already built and is based on
a pattern from the videos in [videos.md](videos.md).

## 1. AI Incident Copilot → in-cluster SRE agent *(extends the capstone; start here)*
Deploy the capstone to kind/minikube with Helm. Add an Alertmanager webhook: when an alert fires, the
service pulls `kubectl describe` + `logs --previous`, diagnoses, and posts to Slack/Teams.
**Shows:** K8s, RBAC (read-only ServiceAccount), Helm, observability, LLM safety (redaction).
**Effort:** 2–3 days.

## 2. Kubernetes MCP server with guardrails
Build an MCP server that exposes `get_pods`, `describe`, `logs`, `rollout_restart`, `scale` as tools to
Claude Code or any MCP client. Read-only tools run freely; mutating tools need human approval and are
written to an audit log. Run it as a hardened container.
**Shows:** what "AI platform engineering" means in 2027: giving agents safe, scoped access to infra.
**Based on:** *Build an AI Kubernetes Agent… MCP Server + Minikube*, `mcp-server-kubernetes`.
**Effort:** 2–4 days.

## 3. Dockerfile & IaC reviewer bot (GitHub App / Action)
On every PR: run Hadolint + Trivy config + Checkov, then have an LLM turn the raw findings into one
prioritized review comment with suggested diffs (e.g. "switch to multi-stage, here's the patch").
**Shows:** DevSecOps shift-left, CI integration, LLMs that reduce alert fatigue.
**Effort:** 2–3 days.

## 4. GitOps-deployed agent platform with kagent + ArgoCD
Stand up a local cluster with ArgoCD, deploy kagent via Helm, define an agent as a CRD with the
K8sGPT tool, and add a Kyverno policy so only Cosign-signed images run.
**Shows:** platform engineering (a golden path for teams to ship agents), GitOps, policy-as-code.
**Based on:** *Deploy a Kubernetes AI Agent Using kagent, ArgoCD & Helm*, *Cosign + Kyverno* tutorial.
**Effort:** 3–4 days.

## 5. Self-hosted LLM serving platform
Serve an open model with vLLM or Ollama in containers. Add GPU/CPU resource limits, autoscaling (KEDA on
queue depth), a LiteLLM gateway with per-team API keys and budgets, and Grafana dashboards for
tokens/sec, latency, and cost.
**Shows:** the "AI infra" side: model serving, capacity planning, multi-tenancy, FinOps.
**Effort:** 4–5 days.

## Suggested order
Capstone → **#2 (MCP)** → **#4 (GitOps + policy)**. Together they tell one story for interviews:
*"I build secure containers, ship them through a signed supply chain, and give AI agents safe,
audited access to the platform."*
