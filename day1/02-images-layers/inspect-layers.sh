#!/usr/bin/env bash
# Export an image to a tarball and list what's inside each layer.
# Usage: ./inspect-layers.sh <image>
set -euo pipefail
IMAGE=${1:?usage: $0 <image>}
OUT=$(mktemp -d)
trap 'rm -rf "$OUT"' EXIT

docker save "$IMAGE" -o "$OUT/image.tar"
tar -xf "$OUT/image.tar" -C "$OUT"

echo "== index.json / manifest (OCI layout) =="
cat "$OUT/index.json" 2>/dev/null || cat "$OUT/manifest.json"
echo

echo "== layers (largest first) =="
find "$OUT/blobs" -type f -size +1k -printf '%s\t%p\n' 2>/dev/null | sort -rn | head -10 | while IFS=$'\t' read -r size path; do
  if tar -tf "$path" >/dev/null 2>&1; then
    printf '%8d KB  %s\n' $((size / 1024)) "$(basename "$path")"
    tar -tf "$path" | head -5 | sed 's/^/              /'
  fi
done
