# Docker Inside Out — 2-Day DevSecOps & Platform Engineering Lab

A hands-on path from "what *is* a container?" to a signed, scanned, AI-powered service shipped through CI.
Every module has runnable code plus a short write-up of what I learned.

> **Goal:** clear fundamentals + real-world scenarios for AI DevOps / Platform / Cloud engineering roles (2027-ready).

## What's inside

| # | Module | You'll be able to... |
|---|--------|----------------------|
| 01 | [Container internals](day1/01-internals/) | Build a "container" with `unshare`, `chroot`, cgroups — no Docker |
| 02 | [Images & layers](day1/02-images-layers/) | Explain OverlayFS, layers, digests, and inspect any image |
| 03 | [Dockerfile mastery](day1/03-dockerfile-mastery/) | Turn a 1 GB root image into a ~60 MB non-root multi-stage image |
| 04 | [Networking & storage](day1/04-networking-storage/) | Wire a 3-tier app with Compose: networks, volumes, healthchecks |
| 05 | [Runtime security](day2/05-security-hardening/) | Run with dropped caps, read-only FS, no-new-privileges, limits |
| 06 | [Supply chain security](day2/06-supply-chain/) | Scan (Trivy), SBOM (Syft), sign & verify (Cosign) |
| 07 | [Debugging scenarios](day2/07-debugging-scenarios/) | Diagnose exit 137, OOMKilled, PID 1 signal bugs, DNS, crash loops |
| 08 | [BuildKit & multi-arch](day2/08-buildkit-multiarch/) | Cache mounts, secrets at build time, amd64+arm64 images |
| ★ | [Capstone: AI Incident Copilot](capstone/ai-incident-copilot/) | Ship a hardened LLM service with a full DevSecOps CI pipeline |

Extras: [interview questions](docs/interview-questions.md) · [AI project ideas for 2027](docs/ai-projects.md) · [video references](docs/videos.md)

## 2-day schedule (≈8–9 focused hours/day)

### Day 1 — Fundamentals: how it actually works
| Time | Block |
|------|-------|
| 0:00–1:30 | **01 Internals** — watch Liz Rice's *Containers From Scratch*, then run `container-from-scratch.sh` |
| 1:30–3:00 | **02 Images & layers** — OverlayFS, `docker history`, `docker save` + untar an image |
| 3:00–3:30 | Break / notes |
| 3:30–5:30 | **03 Dockerfile mastery** — bad vs good Dockerfile, measure size + build time |
| 5:30–7:30 | **04 Networking & storage** — bridge/host/none, DNS, volumes vs bind mounts, Compose |
| 7:30–8:30 | Write `NOTES.md` in each module in your own words; commit |

### Day 2 — Security, operations, shipping
| Time | Block |
|------|-------|
| 0:00–1:30 | **05 Runtime security** — caps, seccomp, user namespaces, rootless |
| 1:30–3:00 | **06 Supply chain** — Trivy, Syft, Cosign, fix the CVEs you find |
| 3:00–4:30 | **07 Debugging** — break things on purpose, fix them |
| 4:30–5:00 | **08 BuildKit** (skim + one exercise) |
| 5:00–8:30 | **Capstone** — build, harden, run CI, push to GHCR, write the README |

## Prerequisites

- Docker Desktop (or Docker Engine on Linux) — `docker version` must show a Server section
- A Linux shell for module 01 (WSL2 Ubuntu on Windows works)
- Optional: `trivy`, `syft`, `cosign`, `hadolint` (or run them as containers — commands included)

## How to present this repo

1. Each module: keep my `README.md`, add your own `NOTES.md` (what surprised you, commands you ran, output).
2. Commit per module with clear messages (`feat(day1): multi-stage image 1.1GB -> 58MB`).
3. Pin the repo on GitHub; the capstone CI badge + signed image on GHCR are the "proof".
