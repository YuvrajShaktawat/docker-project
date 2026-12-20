#!/usr/bin/env bash
# Lint, scan, SBOM and (dry-run) sign the bad vs good images from module 03.
# Usage: ./scan-sign.sh <path-to-03-dockerfile-mastery>
set -euo pipefail
SRC=${1:-../../day1/03-dockerfile-mastery}
OUT=./reports
mkdir -p "$OUT"
TRIVY="docker run --rm -v /var/run/docker.sock:/var/run/docker.sock -v trivy-cache:/root/.cache aquasec/trivy:0.58.1"

echo "== 1. Build =="
docker build -q -f "$SRC/Dockerfile.bad"  -t api:bad  "$SRC"
docker build -q -f "$SRC/Dockerfile.good" -t api:good "$SRC"
docker images api --format 'table {{.Tag}}\t{{.Size}}'

echo; echo "== 2. Hadolint =="
for f in bad good; do
  echo "-- Dockerfile.$f"
  docker run --rm -i hadolint/hadolint < "$SRC/Dockerfile.$f" || true
done

echo; echo "== 3. Trivy vulnerability scan (HIGH,CRITICAL) =="
for t in bad good; do
  n=$($TRIVY image --quiet --severity HIGH,CRITICAL --format json "api:$t" \
      | python3 -c 'import json,sys; d=json.load(sys.stdin); print(sum(len(r.get("Vulnerabilities") or []) for r in d.get("Results",[])))')
  echo "api:$t -> $n HIGH/CRITICAL vulnerabilities"
done

echo; echo "== 4. Secret scan =="
$TRIVY image --quiet --scanners secret api:bad || true
echo "(also try: docker history --no-trunc api:bad | grep API_KEY)"

echo; echo "== 5. SBOM (CycloneDX) =="
docker run --rm -v /var/run/docker.sock:/var/run/docker.sock anchore/syft:v1.18.1 \
  api:good -o cyclonedx-json > "$OUT/api-good.sbom.cdx.json"
echo "wrote $OUT/api-good.sbom.cdx.json ($(python3 -c "import json;print(len(json.load(open('$OUT/api-good.sbom.cdx.json'))['components']))") components)"

echo; echo "== 6. Sign & verify (needs a pushed image; run for real in capstone CI) =="
cat <<'EOF'
  # keyless (OIDC identity from GitHub Actions / your browser):
  cosign sign --yes ghcr.io/<you>/api@sha256:<digest>
  cosign attest --yes --type cyclonedx --predicate api-good.sbom.cdx.json ghcr.io/<you>/api@sha256:<digest>
  cosign verify ghcr.io/<you>/api@sha256:<digest> \
    --certificate-identity-regexp 'https://github.com/<you>/.*' \
    --certificate-oidc-issuer https://token.actions.githubusercontent.com
EOF
