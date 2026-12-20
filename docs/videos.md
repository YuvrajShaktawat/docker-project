# Video & reading references

These are the videos and articles this lab was built from, in the order to watch them.
Watch at 1.25–1.5x and pause to run the matching lab.

## Day 1: internals and fundamentals
| Watch | Why | Lab |
|-------|-----|-----|
| [Containers From Scratch, Liz Rice (GOTO 2018)](https://www.youtube.com/watch?v=8fi7uSYlOdc) | **The** talk. Builds a container live in ~80 lines of Go using namespaces + chroot + cgroups | 01 |
| [Rootless Containers from Scratch, Liz Rice](https://www.youtube.com/watch?v=jeTKgAEyhsA) | The follow-up: user namespaces and why rootless matters for security | 01, 05 |
| [What Have Namespaces Done for You Lately?](https://www.youtube.com/watch?v=MHv6cWjvQjM) | Namespaces in more depth | 01 |
| [Docker Tutorial for Beginners, TechWorld with Nana](https://youtu.be/3c-iBn73dDE) ([channel](https://www.youtube.com/@TechWorldwithNana/videos)) | Clear CLI/Dockerfile/Compose basics if any command feels new | 02–04 |
| [Ultimate Docker Compose Tutorial, TechWorld with Nana (playlist)](https://www.youtube.com/playlist?list=PLpm99KpnMKpY_TlyFbQPaG6RSnGGDEKbR) | Compose networking and volumes | 04 |

Reading: [Containers in 100 lines of shell, Michael Kerrisk (2026 slides)](https://www.man7.org/conf/osseu2026/containers-in-100-lines-of-shell--OSS.eu-2026--Kerrisk-man7.org.pdf) ·
[Container filesystem from scratch, iximiuz Labs](https://labs.iximiuz.com/tutorials/container-filesystem-from-scratch) ·
[lizrice/containers-from-scratch](https://github.com/lizrice/containers-from-scratch)

## Day 2: security and supply chain
| Watch | Why | Lab |
|-------|-----|-----|
| [Docker Security & Build Best Practices](https://www.youtube.com/watch?v=6LXoAjelmN0) | Hardening checklist in practice | 03, 05 |
| [Your Docker Image Is Probably Vulnerable (Trivy)](https://www.youtube.com/watch?v=244NS-3DkYk) | Scanning and fixing CVEs | 06 |
| [Continuous Security Scanning with Docker, Trivy & GitHub Actions](https://www.youtube.com/watch?v=EwduKvCeFzw) | The CI gate used in the capstone | 06, ★ |
| [Tutorial: Cosign Signature, Attestation, Trivy Reports and Kyverno Policies](https://www.youtube.com/watch?v=soTg-b-Uqkw) | Sign, attest, then **enforce** in K8s. This is the full supply-chain story | 06, ★ |
| [Master SBOM Creation & Image Scanning for CKS](https://m.youtube.com/watch?v=qtP-opKqDRw) | SBOMs (also good CKS exam prep) | 06 |
| [Docker Hardened Images](https://www.youtube.com/watch?v=Pw1t9k1XOTY) | Minimal, low-CVE base images | 03, 06 |

Reading: [Trivy tutorial 2026 (12 steps)](https://tech-insider.org/trivy-tutorial-2026/) ·
[opscart/docker-security-practical-guide](https://github.com/opscart/docker-security-practical-guide)

## AI + platform engineering (for the project ideas)
| Watch | Why |
|-------|-----|
| [Build an AI Kubernetes Agent: LLM + MCP Server + Minikube](https://www.youtube.com/watch?v=pAPAlZt8YeI) | End-to-end build of an agent that operates a cluster. Template for project idea #2 |
| [How to Connect Your AI Agent to Kubernetes: Hands-On MCP Server Demo](https://youtube.com/watch?v=vbbP6Q6BY_U) | Uses the open-source `mcp-server-kubernetes` |
| [Using MCP with Kubernetes (K8sGPT MCP server)](https://www.youtube.com/watch?v=Dm5pdKwnFis) | Claude + K8sGPT for cluster diagnosis |
| [Deploy AI Agents and MCPs to Kubernetes: Is kagent and kmcp Worth It?](https://www.youtube.com/watch?v=3jkGJvmUMYE) | Honest review of the CNCF kagent project |
| [Deploy a Kubernetes AI Agent Using kagent, ArgoCD & Helm](https://www.youtube.com/watch?v=JEtg2V4dBN4) | GitOps-deploying an agent. Template for project idea #4 |
| [Building AI agents with kagent](https://www.youtube.com/watch?v=qiCkScw6h1k) | kagent CRDs: agents, tools, and models as K8s resources |
