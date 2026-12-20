# 02 — Images & Layers

**Core idea:** an image is a stack of read-only tarball layers + a JSON config, addressed by content hash.
At runtime OverlayFS stacks them and adds one thin writable layer per container.

```
container A (rw)   container B (rw)        <- copy-on-write, deleted with the container
        \             /
      layer 3: COPY app.py                 <- shared, read-only
      layer 2: RUN pip install ...
      layer 1: python:3.12-slim base
```

| Term | Meaning |
|------|---------|
| **Layer** | a filesystem diff produced by `RUN`, `COPY`, `ADD` |
| **Manifest** | lists layers + config for one platform |
| **Index / manifest list** | points to per-arch manifests (amd64, arm64) |
| **Tag** | mutable pointer (`:latest`, `:1.2`) — can be moved! |
| **Digest** | immutable `sha256:...` — **pin by digest in prod** |
| **OCI** | the open spec; Docker, Podman, containerd, K8s all speak it |

## Lab

```bash
docker build -t layers-demo .
docker history layers-demo                 # one row per instruction, with size
./inspect-layers.sh layers-demo            # save + untar the image and look inside
docker image inspect layers-demo --format '{{json .RootFS.Layers}}'
docker buildx imagetools inspect python:3.12-slim   # see the multi-arch index
```

### Experiment: the "deleted file still ships" trap
The Dockerfile here downloads a 50 MB file in one layer and deletes it in the next.
Run `docker history` — the image is still 50 MB bigger. **Deleting in a later layer never shrinks an
image.** Fix: do it in the same `RUN`, or better, use a multi-stage build (module 03).

### Experiment: secrets in layers
If you ever `COPY .env` and later `RUN rm .env`, anyone with the image can extract it with
`docker save`. Use BuildKit secrets (module 08).

## Check yourself
- Why do two images based on `python:3.12-slim` not use twice the disk?
- Why does changing one line of code invalidate `pip install` if `COPY . .` comes first?
- What's the risk of `FROM node:latest` in a CI pipeline?
