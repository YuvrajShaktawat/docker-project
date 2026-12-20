# 06 — Software Supply Chain Security

"Is this image safe, what's in it, and did *we* build it?" — three questions, three tools.

| Question | Tool | Output |
|----------|------|--------|
| Known vulnerabilities? | **Trivy** (or Grype, Docker Scout) | CVE list, severity, fixed version |
| What's inside? | **Syft** (or `trivy image --format cyclonedx`) | SBOM in SPDX / CycloneDX |
| Who built it, unchanged since? | **Cosign** (Sigstore) | signature + attestations in the registry |
| Is the Dockerfile/IaC sane? | **Hadolint**, Trivy `config`, Checkov | misconfig findings |
| Any secrets baked in? | Trivy `--scanners secret`, gitleaks | leaked keys |

Bigger picture: **SLSA** levels (provenance of builds), **in-toto** attestations, and admission
control in K8s (Kyverno `verifyImages`, Sigstore policy-controller) that *rejects unsigned images*.

## Lab

```bash
./scan-sign.sh ../../day1/03-dockerfile-mastery   # builds api:bad and api:good, then compares
```

The script runs every tool as a container, so you only need Docker. It:
1. Lints both Dockerfiles with Hadolint
2. Scans both images with Trivy and prints the HIGH/CRITICAL counts
3. Scans for baked-in secrets (finds `API_KEY` in the bad image)
4. Generates a CycloneDX SBOM with Syft
5. Shows the Cosign commands for signing + verifying (needs a registry; done for real in the capstone CI)

## Fixing CVEs — the real workflow
1. Upgrade the base image (most CVEs live there) → rebuild.
2. Switch to slim / distroless / Chainguard / Docker Hardened Images.
3. Upgrade the app dependency that Trivy names in "Fixed Version".
4. If no fix exists: assess reachability, document in `.trivyignore` with an expiry + reason.
5. Gate CI: fail on `CRITICAL` with a fix available (`--ignore-unfixed --exit-code 1`).
