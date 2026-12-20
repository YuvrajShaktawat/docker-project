#!/usr/bin/env bash
# Reproduce common container incidents. Usage: ./run-scenario.sh <1-5>
set -uo pipefail
cd "$(dirname "$0")"

case "${1:-}" in
1)
  echo "## Scenario 1: PID 1 does not forward SIGTERM"
  docker build -q -t sig:bad  -f scenarios/Dockerfile.signals-bad  scenarios >/dev/null
  docker build -q -t sig:good -f scenarios/Dockerfile.signals-good scenarios >/dev/null
  for t in bad good; do
    docker run -d --name "sig-$t" "sig:$t" >/dev/null; sleep 1
    start=$(date +%s); docker stop "sig-$t" >/dev/null; end=$(date +%s)
    echo "sig:$t -> stopped in $((end-start))s, exit code $(docker inspect -f '{{.State.ExitCode}}' sig-$t)"
    docker rm "sig-$t" >/dev/null
  done
  echo "Also try: docker run --init sig:bad   (tini as PID 1 fixes it without changing the image)"
  ;;
2)
  echo "## Scenario 2: OOMKilled"
  docker run --name oom --memory 64m --memory-swap 64m python:3.12-alpine \
    python -c "x = bytearray(200*1024*1024)"
  docker inspect oom --format 'ExitCode={{.State.ExitCode}} OOMKilled={{.State.OOMKilled}}'
  docker rm oom >/dev/null
  ;;
3)
  echo "## Scenario 3: CRLF shebang"
  printf '#!/bin/sh\r\necho hello\r\n' > scenarios/crlf.sh
  docker build -q -t crlf -f scenarios/Dockerfile.crlf scenarios >/dev/null
  docker run --rm crlf || echo "^ the file exists - the interpreter is '/bin/sh\\r'. Fix: dos2unix / .gitattributes"
  rm -f scenarios/crlf.sh
  ;;
4)
  echo "## Scenario 4: localhost is not the host"
  docker network create dbg >/dev/null 2>&1 || true
  docker run -d --rm --name db --network dbg -e POSTGRES_PASSWORD=x postgres:16-alpine >/dev/null
  sleep 4
  docker run --rm --network dbg postgres:16-alpine pg_isready -h localhost || echo "^ localhost = the client container"
  docker run --rm --network dbg postgres:16-alpine pg_isready -h db
  docker rm -f db >/dev/null; docker network rm dbg >/dev/null
  ;;
5)
  echo "## Scenario 5: non-root user vs root-owned bind mount"
  mkdir -p ./tmp-data && sudo chown root:root ./tmp-data 2>/dev/null || true
  docker run --rm --user 10001 -v "$PWD/tmp-data:/data" alpine touch /data/x || echo "^ permission denied"
  docker volume create dbgvol >/dev/null
  docker run --rm -v dbgvol:/data alpine chown 10001 /data
  docker run --rm --user 10001 -v dbgvol:/data alpine touch /data/x && echo "named volume + chown works"
  docker volume rm dbgvol >/dev/null; sudo rm -rf ./tmp-data 2>/dev/null || rm -rf ./tmp-data
  ;;
*) echo "usage: $0 <1-5>"; exit 1 ;;
esac
