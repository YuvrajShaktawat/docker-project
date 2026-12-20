# 08 — BuildKit, Caching & Multi-Arch

## Build secrets (never `ARG`/`ENV` a token)
```dockerfile
# syntax=docker/dockerfile:1.7
RUN --mount=type=secret,id=pip_token \
    PIP_INDEX_URL="https://__token__:$(cat /run/secrets/pip_token)@pypi.example.com/simple" \
    pip install -r requirements.txt
```
```bash
docker build --secret id=pip_token,src=$HOME/.pip_token .
```
The secret is mounted only for that `RUN`; it never lands in a layer or `docker history`.

## Cache mounts (fast rebuilds)
```dockerfile
RUN --mount=type=cache,target=/root/.cache/pip pip install -r requirements.txt
RUN --mount=type=cache,target=/var/cache/apt --mount=type=cache,target=/var/lib/apt \
    apt-get update && apt-get install -y --no-install-recommends curl
```

## CI cache (GitHub Actions)
```yaml
- uses: docker/build-push-action@v6
  with:
    cache-from: type=gha
    cache-to: type=gha,mode=max
```

## Multi-arch (Graviton / Apple Silicon / edge)
```bash
docker buildx create --use --name multi
docker buildx build --platform linux/amd64,linux/arm64 -t ghcr.io/<you>/app:1.0 --push .
docker buildx imagetools inspect ghcr.io/<you>/app:1.0
```
Exit 139 / `exec format error` on a node = wrong-arch image. ARM (AWS Graviton) is ~20–40% cheaper —
a real platform-engineering cost win.

## Exercise
Rewrite `day1/03-dockerfile-mastery/Dockerfile.good` to use a pip cache mount; measure rebuild time
after changing `requirements.txt` with and without it.
