# 03 — Dockerfile Mastery: bad vs good

Same tiny Flask API, two Dockerfiles. Build both and compare.

```bash
docker build -f Dockerfile.bad  -t api:bad  .
docker build -f Dockerfile.good -t api:good .
docker images api                         # compare sizes
docker run --rm api:bad  id               # uid=0(root)
docker run --rm api:good id               # uid=10001(app)
docker run --rm -p 8080:8080 api:good     # curl localhost:8080/healthz
```

## What changed and why

| Bad | Good | Why it matters |
|-----|------|----------------|
| `FROM python:3.12` (~1 GB) | multi-stage, runtime on `python:3.12-slim` | smaller attack surface, faster pulls |
| `COPY . .` before `pip install` | copy `requirements.txt` first | dependency layer cached across code changes |
| runs as root | `USER 10001` | container escape = host root otherwise |
| no `.dockerignore` | `.dockerignore` | keeps `.git`, `.env`, venvs out of the build context |
| `pip install` with cache | `--no-cache-dir` + wheels built in builder | no build tools or caches in final image |
| shell-form `CMD python app.py` | exec-form `CMD ["gunicorn", ...]` | PID 1 gets SIGTERM → graceful shutdown (see module 07) |
| `:latest` tags | pinned versions (pin digest in prod) | reproducible builds |
| no healthcheck | `HEALTHCHECK` | orchestrators know when it's really ready |
| debug server | gunicorn | production WSGI server |

## Instruction cheat-sheet
- `RUN` vs `CMD` vs `ENTRYPOINT`: build-time vs default args vs fixed executable.
- `COPY` > `ADD` (ADD auto-extracts tars and fetches URLs — surprising behavior).
- `ARG` is build-time only; `ENV` persists into the container. **Never put secrets in either.**
- `EXPOSE` is documentation; `-p` actually publishes.
- Order instructions from least to most frequently changing.

## Exercise
1. Lint both: `docker run --rm -i hadolint/hadolint < Dockerfile.bad`
2. Change one line in `app.py`, rebuild both, and time them. Explain the difference.
3. Stretch: switch the runtime stage to `gcr.io/distroless/python3-debian12:nonroot` and compare size + `trivy image` CVE count.
