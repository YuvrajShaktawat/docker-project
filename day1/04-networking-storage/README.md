# 04 — Networking & Storage (with Compose)

## Networking in 60 seconds

| Driver | What it is | Use it for |
|--------|-----------|------------|
| `bridge` (default) | a Linux bridge (`docker0`) + veth pair per container + NAT via iptables | single-host apps |
| **user-defined bridge** | same, **plus embedded DNS** (containers resolve each other by name) | always prefer over default bridge |
| `host` | shares host network namespace, no isolation | perf-sensitive, Linux only |
| `none` | loopback only | batch jobs, max isolation |
| `overlay` | VXLAN across hosts | Swarm (K8s uses CNI instead) |

`-p 8080:80` = iptables DNAT rule from host:8080 → container:80. Binding `-p 127.0.0.1:8080:80`
keeps it off your LAN — a common security miss.

## Storage in 60 seconds

| Type | Managed by | Use for |
|------|-----------|---------|
| **Named volume** | Docker (`/var/lib/docker/volumes`) | databases, persistent state |
| **Bind mount** | you (host path) | local dev hot-reload, config files |
| **tmpfs** | RAM | secrets, scratch, read-only root FS companions |

The container's writable layer dies with `docker rm`. **Anything you care about goes in a volume.**

## Lab: 3-tier app

```bash
docker compose up -d --build
docker compose ps                       # watch healthchecks go "healthy"
curl localhost:8080/                    # web -> api -> redis + postgres
docker compose exec api getent hosts db # embedded DNS
docker network inspect 04-networking-storage_backend
```

Things to prove to yourself:
1. `web` can reach `api` but **cannot** reach `db` (it's not on the `backend` network):
   `docker compose exec web wget -qO- -T 2 db:5432 || echo "blocked, good"`
2. `docker compose down` then `up` — Postgres data survives (named volume).
   `docker compose down -v` — it's gone.
3. `depends_on: condition: service_healthy` means api waits for a *healthy* db, not just a started one.

## Check yourself
- Why can't two containers on the default bridge resolve each other by name?
- When would you use `network_mode: host`, and what do you give up?
- Volume vs bind mount for a Postgres data dir in production — which and why?
